import pytest
import asyncio
import sys
from unittest.mock import MagicMock

# Mock external dependencies for chatbot tests before any imports
sys.modules['psycopg2'] = MagicMock()
sys.modules['openai'] = MagicMock()
sys.modules['dotenv'] = MagicMock()

# This allows us to use 'async' in our tests
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()