import pytest
from unittest.mock import MagicMock, patch
import json
from ai_scraper.scraper import get_structured_events

# --- 2. AI Data Extraction Tests (Mocked) ---

@pytest.fixture
def mock_openai_response():
    """
    Creates a fake response object that matches the OpenAI v1.x library structure.
    Structure: response.choices[0].message.content
    """
    # 1. Create the content string (the JSON the AI would return)
    ai_content = json.dumps({
        "title": "Mock Concert",
        "date": "2023-11-15",
        "time": "8 PM",
        "location": "The Fillmore",
        "full_address": "1805 Geary Blvd, San Francisco, CA",
        "description": "A great rock show.",
        "categories": ["Music", "Nightlife"]
    })

    # 2. Mock the 'message' object
    mock_message = MagicMock()
    mock_message.content = ai_content

    # 3. Mock the 'choice' object
    mock_choice = MagicMock()
    mock_choice.message = mock_message

    # 4. Mock the top-level response object
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    return mock_response

def test_get_structured_events_success(mock_openai_response):
    """Test that valid JSON from OpenAI is returned correctly."""
    
    # We patch the specific path where 'client.chat.completions.create' is called
    with patch("ai_scraper.scraper.openai.chat.completions.create") as mock_create:
        # Set the return value to our properly structured mock object
        mock_create.return_value = mock_openai_response
        
        # The text must be > 100 characters to pass the length check in scraper.py
        raw_text = (
            "Come see the Mock Concert at The Fillmore on Nov 15th at 8 PM. "
            "This is a really long description to ensure that we pass the 100 character limit "
            "set inside the get_structured_events function. It needs to be long enough to be processed."
        )
        
        result_str = get_structured_events(raw_text)
        
        # Verify we got a result before trying to parse
        assert result_str is not None, "Scraper returned None (input text might be too short)"
        
        result_json = json.loads(result_str)
        
        assert result_json["title"] == "Mock Concert"
        assert "Music" in result_json["categories"]
        assert result_json["location"] == "The Fillmore"

def test_get_structured_events_empty_input():
    """Test that empty or short text returns None immediately."""
    assert get_structured_events("") is None
    assert get_structured_events("Too short") is None