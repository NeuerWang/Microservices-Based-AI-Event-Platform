# models.py
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text
from calendar_event_rec.database import Base
from datetime import datetime

# Define the Event model
class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    link = Column(String)
    pub_date = Column(DateTime)
    guid = Column(String)
    source = Column(String)
    description = Column(Text)
    image_url = Column(String)
    event_date = Column(String)          # If stored as text (e.g. "2025-10-29"), else Date
    start_time = Column(String)
    end_time = Column(String)
    cost = Column(String)
    cost_details = Column(Text)
    external_url = Column(String)
    all_day = Column(Boolean, default=False)
    venue = Column(String)
    venue_address = Column(String)
    categories = Column(String)          # could be comma-separated, or use JSON if stored that way
    tags = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    user_id = Column(Integer)
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
