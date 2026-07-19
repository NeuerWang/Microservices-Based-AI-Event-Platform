
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from get_rec_events import recommend_events

#Event is in middle of busy times and should be recommmended
def test_free_times_basic():
    sf_events = [
        {"id": "event1", "start": "2025-01-01T12:00:00Z", "end": "2025-01-01T13:00:00Z"}, #Event time 12pm to 1pm 
    ]

    busy_times = [
        {"start": "2025-01-01T10:00:00Z", "end": "2025-01-01T11:00:00Z"}, #Busy time 10am to 11am
        {"start": "2025-01-01T14:00:00Z", "end": "2025-01-01T15:00:00Z"}, #Busy time 2pm to 3pm
    ]

    free = recommend_events(busy_times,sf_events)
    #excpeting event 1 in response 
    assert any(e["id"] == "event1" for e in free)

#Overlapping times should not be allowed
def test_event_overlap():
    sf_events = [
        {"id": "event2", "start": "2025-01-01T10:30:00Z", "end": "2025-01-01T11:30:00Z"},  # Overlaps 10-11 busy
    ]
    busy_times = [
        {"start": "2025-01-01T10:00:00Z", "end": "2025-01-01T11:00:00Z"},
    ]
    free = recommend_events(busy_times, sf_events)
    assert "event2" not in free



#Starts right when busy ends should not be allowed
def test_event_starts_after_busy():
    sf_events = [
        {"id": "event3", "start": "2025-01-01T11:00:00Z", "end": "2025-01-01T12:00:00Z"},  # Starts at 11:00
    ]
    busy_times = [
        {"start": "2025-01-01T10:00:00Z", "end": "2025-01-01T11:00:00Z"},
    ]
    free = recommend_events(busy_times, sf_events)
    assert "event3" not in free

def test_free_times_real_data():
    sf_events = [
        {
        "id": "2",
        "title": "Break Dancing with Bruno Mars",
        "category": "Dance",
        "start": "2025-10-17T12:00:00-07:00", #12pm - 1pm 
        "end": "2025-10-17T13:00:00-07:00",
        "location": "SoMa Dance Hall",
        "discount": "40% off"
        }
    ]

    busy_times = [
        {"start": "2025-10-16T18:32:49-07:00", "end": "2025-10-16T19:30:00-07:00"},
        {"start": "2025-10-16T22:00:00-07:00", "end": "2025-10-16T23:00:00-07:00"},
        {"start": "2025-10-17T09:15:00-07:00", "end": "2025-10-17T12:45:00-07:00"},
        {"start": "2025-10-17T13:45:00-07:00", "end": "2025-10-17T17:00:00-07:00"}
    ]

    free = recommend_events(busy_times, sf_events)
    # Expecting NO events because it overlaps with 9:15–12:45 busy time
    assert len(free) == 0