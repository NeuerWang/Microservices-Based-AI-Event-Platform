from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from datetime import datetime, timedelta, timezone
import pickle
import os


SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_PATH = os.path.join(BASE_DIR, "credentials.json")
print("Looking for credentials at:", CREDENTIALS_PATH)

def get_busy_times():
    # Authenticate with Google
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
    creds = None

    # Save creds for reuse

    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
        creds = flow.run_local_server(port=0)
        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)
    service = build("calendar", "v3", credentials=creds)

    # Define time window (next 30 days)
    now = datetime.now(timezone.utc)
    start_of_today = datetime(now.year, now.month, now.day, tzinfo=timezone.utc)
    time_min = start_of_today.isoformat()
    time_max = (datetime.utcnow() + timedelta(days=3)).isoformat() + "Z"

    body = {
        "timeMin": time_min,
        "timeMax": time_max,
        "timeZone": "America/Los_Angeles",
        "items": [{"id": "primary"}],
    }

    freebusy_result = service.freebusy().query(body=body).execute()
    busy_times = freebusy_result["calendars"]["primary"]["busy"]

    return busy_times
