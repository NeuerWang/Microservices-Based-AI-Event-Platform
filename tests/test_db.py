import pytest
from datetime import datetime
from ai_scraper.db_setup import Event

# --- 3. Database Model Tests ---

def test_event_model_creation():
    """
    Test that we can instantiate an Event model with the correct fields.
    This ensures our SQLAlchemy model definition matches our expectations.
    """
    event = Event(
        title="Test Event",
        link="http://example.com",
        source="http://example.com",
        description="A test description",
        event_date=datetime(2023, 12, 1, 18, 0),
        venue="Test Venue",
        venue_address="123 Test St",
        latitude=37.7749,
        longitude=-122.4194,
        categories="Music,Food",
        # We explicitly set this to False to test that the model accepts the field.
        # If we leave it out, it defaults to None in Python (but False in Postgres).
        all_day=False 
    )

    assert event.title == "Test Event"
    assert event.latitude == 37.7749
    assert event.all_day is False
    # Note: event.created_at is None until saved to DB, so we don't test it here.
