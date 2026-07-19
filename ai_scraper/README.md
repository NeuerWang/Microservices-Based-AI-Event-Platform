# AI Event Scraper

A robust, asynchronous Python web scraper that extracts local event information from websites, parses unstructured data using OpenAI's GPT-4o, and stores structured event data into a PostgreSQL database.

## Features

- **Asynchronous Scraping:** Uses Playwright and HTTPX to crawl dynamic websites (e.g., SF Funcheap, Eventbrite) efficiently.

- **AI-Powered Parsing:** Leverages OpenAI GPT-4o to intelligently extract event details like titles, dates, times, descriptions, and categories from raw HTML text.

- **Geocoding:** Integrates with the Google Maps API to convert event addresses into precise latitude and longitude coordinates.

- **Database Storage:** Stores events in PostgreSQL using SQLAlchemy (Async). Includes logic to handle duplicates ("upsert") based on source URLs.

- **Smart Categorization:** Automatically categorizes events into defined buckets (e.g., Music, Arts, Food & Drinks).

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8+
- PostgreSQL (running locally or accessible via URL)

API Keys:

- OpenAI API Key
- Google Maps API Key (Optional, for geocoding)

## Installation

### Clone the repository

```bash
git clone <your-repo-url>
cd ai_scraper
```

### Create and activate a virtual environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Dependencies
The project relies on several Python libraries including `playwright`, `openai`, and `sqlalchemy`.

Note: The requirements file may need additional database drivers.

```bash
pip install -r requirements.txt
pip install sqlalchemy asyncpg
```

### Install Playwright Browsers
Playwright requires browser binaries to function.

```bash
playwright install chromium
```

## Configuration

### Environment Variables
Create a `.env` file in the `ai_scraper` directory based on the provided example.

```bash
cp ai_scraper/.env.example ai_scraper/.env
```

### Edit .env
Open the `.env` file and populate your keys and database credentials:

```ini
# ai_scraper/.env
OPENAI_API_KEY=sk-your-openai-key-here
GOOGLE_MAPS_API_KEY=your-google-maps-key-here

# Update user, password, and db name accordingly
DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/ai_scraper_db"
```

### Database Creation
Ensure the database specified in your `DATABASE_URL` (e.g., `ai_scraper_db`) actually exists in your PostgreSQL server.

```sql
CREATE DATABASE ai_scraper_db;
```

## Usage

To start the scraper, run the `scraper.py` script. This will initialize the database tables (if they don't exist) and begin crawling the configured websites.

```bash
python ai_scraper/scraper.py
```

## Modes of Operation

By default, the script in `main()` is configured to run in Headless Mode (no browser UI visible) and is limited to 30 events per site for testing purposes.

To change this behavior, modify the `main()` function in `scraper.py`:

```py
async def main():
	await init_db()
    
	# For full production run (uncomment this):
	# await scrape_events(headless=True)

	# For visual debugging (browser opens) and testing:
	await scrape_events(headless=False, max_events_per_site=5)
```

## Project Structure

- `scraper.py`: The core application logic. It handles the scraping loop, OpenAI integration, geocoding, and data insertion.
- `db_setup.py`: Defines the database schema (SQLAlchemy ORM) and the Event model. It also handles the database connection setup.
- `.env.example`: Template for required environment variables.
- `requirements.txt`: List of Python project dependencies.

## Customization

### Adding New Websites

To scrape a new website, add a configuration dictionary to the `WEBSITE_CONFIGS` list in `scraper.py`:

```py
{
	"name": "New Website Name",
	"base_url": "https://example.com/events",
	"item_selector": ".event-item-class",   # CSS selector for the event container
	"link_selector": "a.details-link",       # Selector for the link within the container
	"image_selector": "img.poster"           # Selector for the image within the container
}
```

### Modifying Categories

You can adjust the allowed event categories by modifying the `ALLOWED_CATEGORIES` set in `scraper.py`:

```py
ALLOWED_CATEGORIES = set(['Fitness', 'Tech', 'Workshops', 'Concerts'])
```

## Known Issues / Notes

- **Images for events on SFuncheap:** Sometimes some images for some of the events cannot show up. The images are there on the website for sure, but it just cannot get the urls of them. Instead there will be a place holder starts with `data:`. I tried to fixed that by adding waiting time but it still not working.

- **Dependencies:** The code requires `asyncpg` for PostgreSQL async support, which must be installed alongside `sqlalchemy`.

