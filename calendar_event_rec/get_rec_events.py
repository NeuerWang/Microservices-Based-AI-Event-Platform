from datetime import datetime, timedelta, timezone

def is_event_free(event, busy_slots):
    """
    Check if an event fits into the user's free time,
    leaving at least 15 minutes gap before/after busy slots.
    """
    
    def to_dt(iso_str):
        # convert ISO string to aware datetime (UTC)
        if iso_str.endswith("Z"):
            iso_str = iso_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso_str)
        # it's offset-aware
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt

    if isinstance(event["start"], str):
        event_start = to_dt(event["start"])
    else:
        event_start = event["start"] # It might already be a datetime object
        if event_start.tzinfo is None:
            event_start = event_start.replace(tzinfo=timezone.utc)

    if isinstance(event["end"], str):
        event_end = to_dt(event["end"])
    else:
        event_end = event["end"]
        if event_end.tzinfo is None:
            event_end = event_end.replace(tzinfo=timezone.utc)
    # Check against all busy slots
    for busy in busy_slots:
        busy_start = to_dt(busy["start"])
        busy_end = to_dt(busy["end"])

        # Check for overlap (including 15 min buffer)
        if not (event_end <= busy_start - timedelta(minutes=15) or
                event_start >= busy_end + timedelta(minutes=15)):
            return False
    
    return True


def recommend_events(busy_slots, sf_events):
    """
    Filter events to only those that fit into user's free times.
    """
    # Return events that do not overlap with busy slots
    return [e for e in sf_events if is_event_free(e, busy_slots)]
