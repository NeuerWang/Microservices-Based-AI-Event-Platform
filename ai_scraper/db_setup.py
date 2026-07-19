import os
from dotenv import load_dotenv
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, ARRAY, UniqueConstraint, DateTime, Boolean
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# --- Environment Configuration ---
# Load environment variables from the .env file to get the DATABASE_URL.
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Validate that the database URL is present before proceeding.
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set in .env file")

# --- Database Engine Setup ---
# Create an asynchronous engine using the retrieved URL. 
# 'echo=False' disables logging of all generated SQL statements (set to True for debugging).
engine = create_async_engine(DATABASE_URL, echo=False)

# --- Session Factory ---
# Create a factory for generating new AsyncSession objects.
# This factory is used in the main application to create short-lived database sessions.
# expire_on_commit=False: Prevents attributes from being expired after a commit, 
# allowing access to object data outside the transaction scope without a refresh.
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# --- Model Definitions ---
# Define the base class for all ORM models using the new DeclarativeBase style (SQLAlchemy 2.0+).
class Base(DeclarativeBase):
    pass

# Define the Event model which maps to the "events" table in the database.
class Event(Base):
    __tablename__ = "events"

    # Primary Key: Unique ID for each record.
    id = Column(Integer, primary_key=True, index=True)
    
    # Core Event Details
    title = Column(String, nullable=False)  # The name of the event (Required)
    link = Column(String)                   # The URL where the event was found
    pub_date = Column(DateTime)             # When the event was scraped/published
    guid = Column(String)                   # Globally Unique Identifier for internal tracking
    
    # Source URL: Used to uniquely identify an event to prevent duplicates.
    # We index this column for faster lookups during the "upsert" process.
    source = Column(String, index=True) 
    
    description = Column(Text)              # Full text description of the event
    image_url = Column(String)              # URL to the event's promotional image
    
    # Date and Time
    event_date = Column(DateTime, nullable=True) # The specific day of the event
    start_time = Column(DateTime, nullable=True) # When the event starts
    end_time = Column(DateTime, nullable=True)   # When the event ends
    all_day = Column(Boolean, default=False)     # Flag for all-day events
    
    # Details
    cost = Column(String)           # e.g., "Free", "$20"
    cost_details = Column(Text)     # More complex cost info
    external_url = Column(String)   # Link to buy tickets or official site
    
    # Location
    venue = Column(String)          # Name of the place (e.g., "Golden Gate Park")
    venue_address = Column(String)  # Full address string
    latitude = Column(Float)        # Geocoded Latitude
    longitude = Column(Float)       # Geocoded Longitude
    
    # Metadata / Categorization
    categories = Column(String, nullable=True) # Stored as a comma-separated string
    tags = Column(String)
    user_id = Column(Integer)       # ID of the user who "created" this (default system user)
    
    # Timestamps
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow) # Automatically set on creation
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) # Auto-update on change

    # Constraints
    # Ensure that the 'source' column is unique across the table. 
    # This supports our logic to update existing events instead of creating duplicates.
    __table_args__ = (
        UniqueConstraint('source', name='uq_source'),
    )

async def init_db():
    """
    Initializes the database by creating all tables defined in Base metadata.
    This function should be called at the start of the application.
    """
    async with engine.begin() as conn:
        # run_sync is needed because create_all is a synchronous method
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables checked/created.")