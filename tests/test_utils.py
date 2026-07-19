import pytest
from datetime import datetime
from ai_scraper.scraper import parse_flexible_date, parse_start_end_times

# --- 1. Date/Time Parsing Tests ---

def test_parse_flexible_date_valid():
    """Test parsing a standard date string."""
    date_str = "2023-12-25"
    expected = datetime(2023, 12, 25)
    assert parse_flexible_date(date_str) == expected

def test_parse_flexible_date_invalid():
    """Test that invalid dates return None gracefully."""
    assert parse_flexible_date("Not a date") is None
    assert parse_flexible_date(None) is None

def test_parse_start_end_times_simple():
    """Test parsing a simple start time."""
    base_date = datetime(2023, 1, 1)
    time_str = "7:00 PM"
    
    start, end = parse_start_end_times(base_date, time_str)
    
    assert start.year == 2023
    assert start.hour == 19  # 7 PM is 19:00
    assert start.minute == 0
    assert end is None

def test_parse_start_end_times_range():
    """Test parsing a time range (Start - End)."""
    base_date = datetime(2023, 1, 1)
    time_str = "8:00 PM - 10:30 PM"
    
    start, end = parse_start_end_times(base_date, time_str)
    
    assert start.hour == 20
    assert start.minute == 0
    assert end.hour == 22
    assert end.minute == 30

def test_parse_start_end_times_invalid():
    """Test that garbage input returns None."""
    base_date = datetime(2023, 1, 1)
    start, end = parse_start_end_times(base_date, "invalid time")
    assert start is None
    assert end is None