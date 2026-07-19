from __future__ import annotations
import os
import uuid
from bs4 import BeautifulSoup
import openai
from dotenv import load_dotenv
import json
import asyncio
from playwright.async_api import async_playwright
from urllib.parse import urljoin
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert

try:
    from db_setup import AsyncSessionLocal, init_db, Event
except ModuleNotFoundError:
    from ai_scraper.db_setup import AsyncSessionLocal, init_db, Event

from datetime import datetime
from dateutil.parser import parse as parse_date

# --- Configuration & Setup ---
# Load environment variables (API keys, DB URL)
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# Configuration for the websites we want to scrape.
# This makes it easy to add new sources by simply adding a dictionary to this list.
WEBSITE_CONFIGS = [
    {
        "name": "SF Funcheap",
        "base_url": "https://sf.funcheap.com/free-events/",
        "item_selector": ".post",               # CSS selector for the main event container
        "link_selector": ".entry-title a",      # CSS selector for the detail link inside the item
        "image_selector": ".thumbnail-wrapper img", # CSS selector for the image inside the item
    },
    {
        "name": "Eventbrite SF",
        "base_url": "https://www.eventbrite.com/d/ca--san-francisco/events/",
        "item_selector": "a.event-card-link",   # The container itself is the link here
        "link_selector": "self",                # Special flag indicating the item is the link
        "image_selector": "img.event-card-image",
    },
]

# Whitelist of categories for the AI to choose from.
ALLOWED_CATEGORIES = set(['Fitness', 'Food & Drinks', 'Music', 'Arts', 'Outdoors', 'Nightlife', 'Family', 'Learning'])

async def find_links(page, config):
    """
    Navigates to the listing page and extracts URLs and Images for individual events.
    Returns a list of dictionaries: [{'url': ..., 'image_url': ...}]
    """
    base_url = config['base_url']
    print(f"Crawling {base_url} for event links and images...")
    
    try:
        # Load the page and wait for the DOM to be ready
        await page.goto(base_url, wait_until="domcontentloaded", timeout=60000)
        
        # Explicit wait ensures the content is actually rendered (useful for dynamic JS sites)
        await page.wait_for_selector(config['item_selector'], timeout=30000)
        
        # Select all event containers
        items = await page.query_selector_all(config['item_selector'])
        
        links_data = set()
        for item in items:
            try:
                # Logic to handle cases where the container itself is the link vs containing a link
                if config['link_selector'] == "self":
                    link_element = item
                else:
                    link_element = await item.query_selector(config['link_selector'])

                image_element = await item.query_selector(config['image_selector'])

                if link_element and image_element:
                    href = await link_element.get_attribute("href")
                    src = await image_element.get_attribute("src")

                    if href and src:
                        # Ensure absolute URLs
                        full_url = urljoin(base_url, href)
                        full_image_url = urljoin(base_url, src)
                        # Use a tuple for the set to automatically handle duplicates
                        links_data.add((full_url, full_image_url))
                        
            except Exception as e:
                print(f"Error processing an item: {e}")

        print(f"Found {len(links_data)} unique event/image pairs.")
        return [{"url": url, "image_url": img} for url, img in links_data]
        
    except Exception as e:
        print(f"Error finding links on {base_url}: {e}")
        return []

async def scrape_page(page, url):
    """
    Visits a specific event URL and extracts the raw text content.
    Returns the cleaned text of the page body.
    """
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        content = await page.content()
        soup = BeautifulSoup(content, 'html.parser')
        return soup.get_text() # Returns text stripped of HTML tags
    except Exception as e:
        print(f"Error scraping the URL {url}: {e}")
        return None

def get_structured_events(text_content):
    """
    Send the raw HTML text to OpenAI GPT-4o to parse it into structured JSON.
    This replaces writing complex RegEx parsers for every website.
    """
    if not text_content or len(text_content) < 100:
        return None
    
    category_list_str = str(list(ALLOWED_CATEGORIES))

    try:
        # Prompt Engineering: We instruct the AI to return a strict JSON object
        # matching our schema, and to categorize based on our whitelist.
        response = openai.chat.completions.create(
            model="gpt-4o",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": f"""
You are an assistant that extracts event info from text and returns a single JSON object.
The JSON object must have these keys: 'title', 'date', 'time', 'location' (a friendly name), 'full_address' (the best street address for geocoding), 'description', and 'categories'.

- For 'categories', provide a JSON array containing one or more strings from this exact list: {category_list_str}.
- Only include categories that are clearly and strongly implied by the event text.
- If no categories from the list apply, return an empty array [].
- For all other keys, if a value is missing, set it to null.
"""},
                {"role": "user", "content": f"Please extract the event details from the text below. Provide a single JSON object for the main event on the page.\n\nText:\n{text_content}"}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error with OpenAI API call: {e}")
        return None

async def get_coordinates(client, address_string, api_key):
    """
    Calls Google Maps Geocoding API to convert an address string into (lat, lng).
    """
    if not address_string or not api_key:
        return None, None
    
    base_url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address_string, "key": api_key}
    
    try:
        response = await client.get(base_url, params=params, timeout=10.0)
        response.raise_for_status() 
        
        data = response.json()
        
        if data.get("status") == "OK" and data.get("results"):
            location = data["results"][0]["geometry"]["location"]
            return location.get("lat"), location.get("lng")
        else:
            print(f"Geocoding error for '{address_string}': {data.get('status')}")
            return None, None
            
    except Exception as e:
        print(f"Error calling Geocoding API for '{address_string}': {e}")
        return None, None
    
def parse_flexible_date(date_str: str | None) -> datetime | None:
    """
    Helper to parse raw date strings (e.g., 'October 5th, 2023') into datetime objects.
    """
    if not date_str:
        return None
    try:
        return parse_date(date_str)
    except (ValueError, TypeError):
        print(f"Warning: Could not parse date string '{date_str}'")
        return None
    
def parse_start_end_times(base_date: datetime | None, time_str: str | None) -> tuple[datetime | None, datetime | None]:
    """
    Complex logic to parse time ranges (e.g., '7-9 PM') and combine them with the event date.
    Returns a tuple: (start_datetime, end_datetime)
    """
    if not base_date or not time_str:
        return None, None

    # Normalize separators
    time_str_cleaned = time_str.replace("–", "-").replace(" to ", "-").replace(" & ", "-").strip()
    parts = [t.strip() for t in time_str_cleaned.split('-')]
    
    start_time_obj = None
    end_time_obj = None

    try:
        # Parse Start Time
        start_time_str = parts[0]
        if not start_time_str:
            return None, None

        # combine the time string with the already parsed date
        start_time_obj = parse_date(start_time_str, default=base_date)

    except (ValueError, TypeError):
        print(f"Warning: Could not parse start time from '{time_str}'")
        return None, None

    # Parse End Time (if exists)
    if len(parts) > 1:
        try:
            end_time_str = parts[1]
            if not end_time_str:
                return start_time_obj, None

            end_time_obj = parse_date(end_time_str, default=base_date)

            # Handle case where end time is the next day (e.g., 10 PM - 2 AM)
            # (Note: Current logic just passes, but could be enhanced to add +1 day)
            if end_time_obj < start_time_obj:
                pass 

        except (ValueError, TypeError):
            print(f"Warning: Could not parse end time from '{time_str}'")
            end_time_obj = None

    return start_time_obj, end_time_obj


async def scrape_events(headless=True, max_events_per_site=None):
    """
    The Main Controller:
    1. Initializes Browser (Playwright)
    2. Iterates over website configs
    3. Finds links -> Scrapes Pages -> Calls AI -> Geocodes -> Saves to DB
    """
    
    gmaps_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not gmaps_api_key:
        print("Warning: GOOGLE_MAPS_API_KEY not set. Geocoding will be skipped.")

    events_processed = 0

    # Initialize shared resources (HTTP client, DB session, Browser)
    async with httpx.AsyncClient() as gmaps_client:
        async with AsyncSessionLocal() as session:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=headless) 
                context = await browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
                )

                for config in WEBSITE_CONFIGS:
                    print(f"\n--- Starting scrape for: {config['name']} ---")
                    
                    # Step 1: Find all event links on the main listing page
                    page = await context.new_page()
                    links_to_scrape = await find_links(page, config)
                    await page.close()
                    
                    if not links_to_scrape:
                        print(f"No links found for {config['name']}. Moving to next site.")
                        continue

                    if max_events_per_site:
                        links_to_scrape = links_to_scrape[:max_events_per_site]

                    print(f"Scraping {len(links_to_scrape)} pages from {config['name']} concurrently...")
                    
                    # Step 2: Scrape all detail pages concurrently (in parallel)
                    tasks = []
                    for link_data in links_to_scrape:
                        task = asyncio.create_task(scrape_page(await context.new_page(), link_data['url']))
                        tasks.append(task)
                    
                    # Wait for all pages to be scraped
                    pages_content = await asyncio.gather(*tasks)
                    
                    print(f"Extracting data with AI and saving to DB for {config['name']}...")
                    
                    site_events_added_or_updated = 0
                    
                    # Step 3: Process content, Parse with AI, and Save
                    for i, content in enumerate(pages_content):
                        if not content:
                            continue
                        
                        try:
                            # 3a. AI Parsing
                            structured_data_str = get_structured_events(content)
                            if not structured_data_str:
                                continue

                            ai_data = json.loads(structured_data_str)

                            # 3b. Data Cleaning & Parsing
                            parsed_event_date = parse_flexible_date(ai_data.get('date'))
                            parsed_start_time, parsed_end_time = parse_start_end_times(
                                parsed_event_date, 
                                ai_data.get('time')
                            )

                            # Filter categories against whitelist
                            ai_categories = ai_data.get('categories')
                            if isinstance(ai_categories, list):
                                validated_categories = [cat for cat in ai_categories if cat in ALLOWED_CATEGORIES]
                            else:
                                validated_categories = []
                            
                            # Validate Image URL
                            raw_image = links_to_scrape[i]["image_url"]
                            image_url = None if not raw_image or raw_image.startswith("data:") else raw_image

                            # 3c. Geocoding
                            lat, lng = None, None
                            address_to_geocode = ai_data.get('full_address') or ai_data.get('location')
                            
                            if address_to_geocode and gmaps_api_key:
                                lat, lng = await get_coordinates(gmaps_client, address_to_geocode, gmaps_api_key)
                            
                            guid = str(uuid.uuid4())
                            DEFAULT_SYSTEM_USER_ID = 1
                            
                            # 3d. Database Upsert Preparation
                            model_data = {
                                "title": ai_data.get('title'),
                                "link": links_to_scrape[i]['url'],
                                "source": links_to_scrape[i]['url'], # Key for unique constraint
                                "description": ai_data.get('description'),
                                "image_url": image_url,
                                "event_date": parsed_event_date,
                                "start_time": parsed_start_time,
                                "venue": ai_data.get('location'),
                                "venue_address": ai_data.get('full_address'),
                                "categories": ",".join(validated_categories),
                                "latitude": lat,
                                "longitude": lng,
                                "pub_date": datetime.utcnow(),
                                "guid": guid,
                                "end_time": parsed_end_time,
                                "cost": None,
                                "cost_details": None,
                                "external_url": None,
                                "all_day": False,
                                "tags": None,
                                "user_id": DEFAULT_SYSTEM_USER_ID,
                                "published_at": None,
                            }
                            
                            # Define which fields to update if the event already exists (Upsert)
                            # We exclude 'source', 'id', 'created_at' from updates.
                            update_values = {k: v for k, v in model_data.items() if k not in ['source', 'id', 'created_at']}

                            # Construct the Postgres UPSERT statement (Insert on Conflict Update)
                            stmt = pg_insert(Event).values(**model_data)
                            stmt = stmt.on_conflict_do_update(
                                index_elements=['source'], # The column causing the conflict
                                set_=update_values         # The values to update if conflict occurs
                            )
                            
                            await session.execute(stmt)
                            site_events_added_or_updated += 1

                        except json.JSONDecodeError:
                            print(f"AI did not return valid JSON for {links_to_scrape[i]['url']}, skipping.")
                        except Exception as e:
                            print(f"Error processing/saving event {links_to_scrape[i]['url']}: {e}")
                            print("Rolling back transaction and continuing...")
                            await session.rollback()

                    # Commit all changes for this website
                    try:
                        await session.commit()
                        print(f"Committed {site_events_added_or_updated} events for {config['name']}.")
                        events_processed += site_events_added_or_updated
                    except Exception as e:
                        print(f"Error during final commit for {config['name']}: {e}")
                        await session.rollback()
                
                await browser.close()

    print(f"\n--- Scraping complete ---")
    print(f"Total events processed (added or updated): {events_processed}")

async def main():
    """
    Entry point for the script.
    """
    await init_db()
    
    # Running in Headless mode (no UI) with a limit of 30 events per site for testing.
    # To run a full scrape, remove `max_events_per_site`.
    await scrape_events(headless=True, max_events_per_site=30)

    print("Scraping finished. Data is in your PostgreSQL database.")

if __name__ == "__main__":
    asyncio.run(main())