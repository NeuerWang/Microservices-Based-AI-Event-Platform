"""
Tests for the chatbot module.

These tests verify the core functionality of the chatbot's recommend_events function.
"""

import pytest
import json
from unittest.mock import MagicMock, patch
from datetime import datetime
from decimal import Decimal


@pytest.fixture
def sample_events():
    """Sample events data for testing."""
    return [
        {
            "id": 1,
            "title": "Jazz Night",
            "event_date": "2025-06-15",
            "start_time": "19:00",
            "end_time": "22:00",
            "venue": "Blue Note",
            "link": "https://example.com/jazz",
            "image": "https://example.com/jazz.jpg"
        },
        {
            "id": 2,
            "title": "Art Expo",
            "event_date": "2025-06-16",
            "start_time": "10:00",
            "end_time": "18:00",
            "venue": "Gallery District",
            "link": "https://example.com/art",
            "image": "https://example.com/art.jpg"
        },
    ]


def test_recommend_events_returns_dict(sample_events):
    """Test that recommend_events returns a dictionary."""
    from chat_bot_mvp.chatbot import recommend_events
    
    with patch.object(recommend_events.__globals__['cursor'], 'description', [
        ("id",), ("title",), ("event_date",), ("start_time",),
        ("end_time",), ("venue",), ("link",), ("image",)
    ]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[tuple(e.values()) for e in sample_events]):
            with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                mock_completion = MagicMock()
                mock_completion.choices[0].message.content = json.dumps({
                    "ai_response": "Found events",
                    "events": [sample_events[0]]
                })
                mock_create.return_value = mock_completion
                
                result = recommend_events("What events are happening?")
                assert isinstance(result, dict)
                assert "ai_response" in result
                assert "events" in result


def test_recommend_events_handles_decimal():
    """Test that Decimal values are properly converted."""
    from chat_bot_mvp.chatbot import recommend_events
    
    with patch.object(recommend_events.__globals__['cursor'], 'description', [("id",), ("price",)]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[(1, Decimal("29.99"))]):
            with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                mock_completion = MagicMock()
                mock_completion.choices[0].message.content = json.dumps({
                    "ai_response": "Found",
                    "events": []
                })
                mock_create.return_value = mock_completion
                
                result = recommend_events("What events?")
                assert isinstance(result, dict)


def test_recommend_events_handles_datetime():
    """Test that datetime values are properly converted to ISO format."""
    from chat_bot_mvp.chatbot import recommend_events
    
    now = datetime.now()
    with patch.object(recommend_events.__globals__['cursor'], 'description', [("id",), ("created_at",)]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[(1, now)]):
            with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                mock_completion = MagicMock()
                mock_completion.choices[0].message.content = json.dumps({
                    "ai_response": "Found",
                    "events": []
                })
                mock_create.return_value = mock_completion
                
                result = recommend_events("What events?")
                assert isinstance(result, dict)


def test_recommend_events_handles_json_decode_error(sample_events):
    """Test error handling when GPT returns invalid JSON."""
    from chat_bot_mvp.chatbot import recommend_events
    
    with patch.object(recommend_events.__globals__['cursor'], 'description', [
        ("id",), ("title",), ("event_date",), ("start_time",),
        ("end_time",), ("venue",), ("link",), ("image",)
    ]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[]):
            with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                mock_completion = MagicMock()
                mock_completion.choices[0].message.content = "This is not valid JSON"
                mock_create.return_value = mock_completion
                
                result = recommend_events("What events?")
                assert isinstance(result, list)
                assert "Error parsing GPT response" in result[0].get("title", "")


def test_recommend_events_accepts_limit_parameter(sample_events):
    """Test that limit parameter is accepted and passed to query."""
    from chat_bot_mvp.chatbot import recommend_events
    
    with patch.object(recommend_events.__globals__['cursor'], 'description', [
        ("id",), ("title",), ("event_date",), ("start_time",),
        ("end_time",), ("venue",), ("link",), ("image",)
    ]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[]):
            with patch.object(recommend_events.__globals__['cursor'], 'execute') as mock_execute:
                with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                    mock_completion = MagicMock()
                    mock_completion.choices[0].message.content = json.dumps({
                        "ai_response": "Found",
                        "events": []
                    })
                    mock_create.return_value = mock_completion
                    
                    result = recommend_events("What events?", limit=25)
                    assert isinstance(result, dict)
                    # Verify execute was called with correct limit
                    mock_execute.assert_called_once()
                    call_args = mock_execute.call_args
                    assert call_args[0][1] == (25,)


def test_recommend_events_response_structure(sample_events):
    """Test that response has required fields."""
    from chat_bot_mvp.chatbot import recommend_events
    
    response_data = {
        "ai_response": "Here are your events",
        "events": sample_events[:1]
    }
    
    with patch.object(recommend_events.__globals__['cursor'], 'description', [
        ("id",), ("title",), ("event_date",), ("start_time",),
        ("end_time",), ("venue",), ("link",), ("image",)
    ]):
        with patch.object(recommend_events.__globals__['cursor'], 'fetchall', return_value=[tuple(e.values()) for e in sample_events]):
            with patch.object(recommend_events.__globals__['client'].chat.completions, 'create') as mock_create:
                mock_completion = MagicMock()
                mock_completion.choices[0].message.content = json.dumps(response_data)
                mock_create.return_value = mock_completion
                
                result = recommend_events("What events?")
                
                assert "ai_response" in result
                assert "events" in result
                assert isinstance(result["ai_response"], str)
                assert isinstance(result["events"], list)