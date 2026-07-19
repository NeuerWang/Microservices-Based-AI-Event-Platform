import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict
import sys
import os


# Add the ai_scraper directory to the Python path
ai_scraper_path = Path(__file__).parent.parent.parent.parent / "ai_scraper"
sys.path.insert(0, str(ai_scraper_path))

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, project_root)
from calendar_event_rec.send_events import fit_schedule_events

from scraper import scrape_events



router = APIRouter(prefix="/scrape", tags=["Scraper"])

@router.get("/test")
def test_scrape():
    """
    Test endpoint with mock data
    """
    data = {
        "events": [
           {
            "title": "Wolfman Jeff Trivia Night",
            "date": "Thursday, October 23, 2025",
            "time": "7:30 pm to 9:30 pm",
            "location": "Willkommen, 2198 Market Street, San Francisco, California 94114",
            "description": "Join 'Wolfman Jeff Trivia' Night at SF's Willkommen Beer Garden every Wednesday. Enjoy a night of trivia questions about Earth culture and more with your human host who will entertain you with jokes. Participants can enjoy food and drinks from the kitchen menu and the Black Hammer beer selection and have the opportunity to win prizes. The event is free and welcomes individuals and groups.",
            "source": "https://sf.funcheap.com/wolfman-jeff-trivia-night-at-sfs-willkommen-beer-garden-every-wednesday-94/",
            "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNzUgMTMwIiB3aWR0aD0iMTc1IiBoZWlnaHQ9IjEzMCIgZGF0YS11PSJodHRwcyUzQSUyRiUyRnNmLmZ1bmNoZWFwLmNvbSUyRndwLWNvbnRlbnQlMkZ1cGxvYWRzJTJGMjAyMyUyRjEyJTJGSkNjdWJlLTE3NXgxMzAuanBnIiBkYXRhLXc9IjE3NSIgZGF0YS1oPSIxMzAiIGRhdGEtYmlwPSIiPjwvc3ZnPg=="
        },
        {
            "title": "Free Art Workshop: Mixed Media Collage",
            "date": "Thursday, October 23, 2025",
            "time": "2:00 pm to 4:00 pm",
            "location": "Yerba Buena Center for the Arts, 701 Mission St, San Francisco, CA",
            "description": "Create art inspired by our programming at this drop-in art workshop! All ages welcome, all materials provided. Assemble a collage featuring your neighborhood and community, while highlighting the essence of \u201ckapwa\u201d (shared identity).",
            "source": "https://sf.funcheap.com/free-art-workshop-mixed-media-collage/",
            "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNzUgMTMwIiB3aWR0aD0iMTc1IiBoZWlnaHQ9IjEzMCIgZGF0YS11PSJodHRwcyUzQSUyRiUyRnNmLmZ1bmNoZWFwLmNvbSUyRndwLWNvbnRlbnQlMkZ1cGxvYWRzJTJGMjAyNSUyRjA5JTJGbWl4ZWQtbWVkaWEtY29sbGFnZV8xMjAwLXgtNjc1LXB4LTE3NXgxMzAucG5nIiBkYXRhLXc9IjE3NSIgZGF0YS1oPSIxMzAiIGRhdGEtYmlwPSIiPjwvc3ZnPg=="
        },
        {
            "title": "Free Admission Day at Yerba Buena Center for the Arts (YBCA)",
            "date": "Thursday, October 23, 2025",
            "time": "11:00 am to 5:00 pm",
            "location": "Yerba Buena Center for the Arts, 701 Mission St, San Francisco, CA",
            "description": "Free Admission Day at Yerba Buena Center for the Arts (YBCA). YBCA was founded as the cultural anchor of San Francisco\u2019s Yerba Buena Gardens neighborhood, focusing on contemporary art, performance, film, civic engagement, and public life. Entry to YBCA Galleries is free on Wednesdays and second Sundays.",
            "source": "https://sf.funcheap.com/free-admission-day-at-yerba-buena-center-for-the-arts-ybca-92/",
            "image_url": "https://cdn.shortpixel.ai/spai/w_102+q_lossy+ret_img+to_webp/sf.funcheap.com/wp-content/uploads/2013/07/SFO-yerbabuena-175x130.jpg"
        },
            
        ]
    }
    return data


@router.get("/events")
async def scrape_all_events(



    max_per_site: Optional[int] = Query(None, description="Maximum number of events to scrape per site")
):
    """
    Scrape events from all configured websites and return JSON results.
    
    Args:
        max_per_site: Optional limit on events scraped per site (useful for testing)
    
    Returns:
        JSON with events array containing all scraped and deduplicated events
    """
    try:
        result = await scrape_events(headless=True, max_events_per_site=max_per_site)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping events: {str(e)}")
    



@router.get("/fit_schedule")
async def fit_schedule():
    """
    Fit schedule events
    
    Returns:
        Response from fit_schedule_events function
    """
    response = fit_schedule_events()
 
    return response


@router.post("/chatbot")
async def chatbot_endpoint(user_message: str = Body(..., embed=True)):
    """
    Chatbot endpoint to get event recommendations based on user message.
    
    Args:
        user_message: The message from the user to base recommendations on.
    
    Returns:
        GPT-generated event recommendations as a string.
    """
    try:
        from chat_bot_mvp.chatbot import recommend_events
        recommendations = recommend_events(user_message)
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")
