from datetime import datetime, timedelta, timezone
from calendar_event_rec.database import SessionLocal
from calendar_event_rec import models
from calendar_event_rec.get_rec_events import recommend_events
from calendar_event_rec.calendar_reader import get_busy_times

# PDT offset is -7 hours
PST_TZ = timezone(timedelta(hours=-7))

def to_pst(dt):
    """Convert naive or aware datetime to PST/PDT-aware."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=PST_TZ)
    return dt.astimezone(PST_TZ)

# Check if event fits into user's free time
def is_event_free(event, busy_slots):
    
    event_start = to_pst(event["start"])
    event_end = to_pst(event["end"])

    # Handle events that end after midnight
    if event_end <= event_start:
        event_end += timedelta(days=1)

    for busy in busy_slots:
        busy_start = datetime.fromisoformat(busy["start"].replace("Z", "+00:00")).astimezone(PST_TZ)
        busy_end = datetime.fromisoformat(busy["end"].replace("Z", "+00:00")).astimezone(PST_TZ)

        # Add 15 min buffer before/after
        if not (event_end <= busy_start - timedelta(minutes=15) or
                event_start >= busy_end + timedelta(minutes=15)):
            return False

    return True

# Fit schedule events from DB
def fit_schedule_events():
    """Fetch events from DB and return those that fit user's schedule (today in PST)."""
    db = SessionLocal()
    try:
        db_events = db.query(models.Event).all()

        # Convert SQLAlchemy objects -> dicts
        events = []
        for e in db_events:
            if not e.start_time or not e.end_time:
                continue  # skip incomplete events

            events.append({
                "id": e.id,
                "title": e.title,
                "location": e.venue or e.venue_address,
                "start": e.start_time,
                "end": e.end_time,
                "discount": e.cost or e.cost_details,
            })

        # Filter for today only (PST)
        today = datetime.now(PST_TZ).date()
        events = [e for e in events if to_pst(e["start"]).date() == today]

        # Get busy schedule (next 3 days)
        busy_slots = get_busy_times()
        print("BUSY SLOTS:", busy_slots)
        print("EVENTS: ", events)

        # Find compatible events
        recommended = [e for e in events if is_event_free(e, busy_slots)]
        recommended_ids = [e["id"] for e in recommended]

        return {"event_ids": recommended_ids}

    finally:
        db.close()


if __name__ == "__main__":
    result = fit_schedule_events()
    print("Recommended Event IDs:", result)
