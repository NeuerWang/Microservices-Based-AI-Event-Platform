# Testing Documentation for the AI Scraper

This document outlines the testing strategy, setup, and execution instructions for the **AI Event Scraper** project. The test suite ensures the reliability of the web scraper, AI parsing logic, database models, and utility functions.

## 1. Overview

The project uses [pytest](https://docs.pytest.org/) as the primary testing framework. Because the application is heavily asynchronous (using `asyncio`, `playwright`, and `sqlalchemy[asyncio]`), we rely on `pytest-asyncio` to handle async test execution.

**Key Testing Areas:**
* **AI Extraction Logic:** Mocks OpenAI API responses to verify JSON parsing.
* **Database Models:** Verifies SQLAlchemy ORM model definitions and field constraints.
* **Utility Functions:** Tests date parsing and time range extraction logic.
* **CI/CD:** Automated testing via GitHub Actions.

## 2. Prerequisites

Before running tests locally, ensure you have the necessary development dependencies installed. These are listed in workflows/test.yml and 
equirements.txt.

```bash
# Install standard project dependencies
pip install -r ai_scraper/requirements.txt

# Install testing-specific dependencies
pip install pytest pytest-asyncio pytest-mock sqlalchemy asyncpg
```

## 3. Running Tests

To run the full test suite, execute the following command from the root directory of the project:

```bash
python -m pytest tests/
```

### Common Flags

- `-v`: Verbose output (shows each test name).
- `-s`: Show stdout (useful for debugging print statements).
- `--disable-warnings`: Suppress warning summaries.

## 4. Test Structure

The tests are located in the `tests/` directory. Below is a breakdown of each file and its purpose.

### 4.1. tests/conftest.py

**Purpose:** Global test configuration and fixtures.

- `event_loop`: Defines a session-scoped event loop to support asynchronous tests across the suite.

### 4.2. tests/test_scraper.py

**Purpose:** Tests the core AI parsing logic without making actual API calls.

- **Mocking:** Uses `unittest.mock.patch` to mock `openai.chat.completions.create`. This prevents real API costs and ensures deterministic tests.
- **test_get_structured_events_success:** Verifies that valid JSON returned by the "AI" is correctly parsed into a Python dictionary. It also checks that the input text meets the minimum length requirement (100 characters).
- **test_get_structured_events_empty_input:** Ensures the function handles empty or short strings gracefully (returning None).

### 4.3. tests/test_utils.py

**Purpose:** Tests helper functions in `ai_scraper/scraper.py` responsible for data cleaning.

- **parse_flexible_date:** Verifies that date strings (e.g., "2023-12-25") are converted to datetime objects, and invalid inputs return None.
- **parse_start_end_times:** Tests the logic for splitting time ranges (e.g., "8 PM - 10:30 PM") into start and end datetime objects.

### 4.4. tests/test_db.py

**Purpose:** Tests the SQLAlchemy ORM definitions.

- **test_event_model_creation:** Instantiates an Event object to verify that fields like title, latitude, and all_day are mapped correctly and accept the expected data types.

## 5. Continuous Integration (CI)

Automated testing is configured in `.github/workflows/test.yml`.

**Workflow Steps:**

1. **Service Setup:** Spins up a PostgreSQL 15 service container.
2. **Environment Setup:** Installs Python 3.9 and dependencies.
3. **Playwright:** Installs Chromium binaries (`playwright install chromium`).
4. **Execution:** Runs pytest with dummy environment variables (`OPENAI_API_KEY`, `Maps_API_KEY`, `DATABASE_URL`) to ensure the code runs securely without needing production keys.

## 6. Writing New Tests

When adding new features, follow these guidelines:

- **Async Tests:** If calling an async function, mark the test with pytest-asyncio logic (usually handled automatically by the plugin, but be aware of await).
- **Mock External APIs:** Never call OpenAI or Google Maps in tests. Use patch or pytest-mock to simulate responses.
- **Database Isolation:** For integration tests involving DB queries, consider using a transaction rollback strategy (though current tests focus primarily on Model instantiation).
