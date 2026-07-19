from calendar_event_rec.get_rec_events import recommend_events


def test_basic_recommendation():
    sf_events = [
        {"id": "e1", "start": "2025-06-01T12:00:00Z", "end": "2025-06-01T13:00:00Z"},
    ]
    busy = [
        {"start": "2025-06-01T08:00:00Z", "end": "2025-06-01T09:00:00Z"},
    ]
    result = recommend_events(busy, sf_events)
    assert any(e["id"] == "e1" for e in result)


def test_reject_overlapping_event():
    sf_events = [
        {"id": "e2", "start": "2025-06-01T08:30:00Z", "end": "2025-06-01T09:30:00Z"},
    ]
    busy = [
        {"start": "2025-06-01T09:00:00Z", "end": "2025-06-01T10:00:00Z"},
    ]
    # This event overlaps the busy slot (and within 15-minute buffer), so should be excluded
    result = recommend_events(busy, sf_events)
    assert not any(e["id"] == "e2" for e in result)


def test_timezone_aware_handling():
    # Event and busy times in different offsets should be compared correctly
    sf_events = [
        {"id": "e3", "start": "2025-06-01T12:00:00-07:00", "end": "2025-06-01T13:00:00-07:00"},
    ]
    busy = [
        {"start": "2025-06-01T10:00:00Z", "end": "2025-06-01T11:00:00Z"},
    ]
    result = recommend_events(busy, sf_events)
    # e3 is 12:00 PDT which is 19:00Z, so it should not overlap
    assert any(e["id"] == "e3" for e in result)
