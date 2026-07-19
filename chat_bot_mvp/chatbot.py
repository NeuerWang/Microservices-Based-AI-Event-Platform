from urllib.parse import urlparse
import psycopg2
from openai import OpenAI
import json
import os
from datetime import datetime
from decimal import Decimal
from dotenv import load_dotenv

#OpenAI 
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../backend/.env'))
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#Data base connection
db_url = os.getenv("DATABASE_URL")  # in Railway Variables panel

parsed = urlparse(db_url)

conn = psycopg2.connect(
    host=parsed.hostname,
    port=parsed.port,
    user=parsed.username,
    password=parsed.password,
    dbname=parsed.path.lstrip("/")
)
cursor = conn.cursor()

# Function to recommend events based on user message
def recommend_events(user_message, limit=50):

   
 
    # Fetch all events
    cursor.execute("SELECT * FROM events LIMIT %s", (limit,))
    rows = cursor.fetchall()
 
    # Get column names
    colnames = [desc[0] for desc in cursor.description]

    # Convert rows to dicts
    events = []
    for row in rows:
        event_dict = {}
        for col, val in zip(colnames, row):
            if isinstance(val, datetime):
                event_dict[col] = val.isoformat()  # datetime ->  string
            elif isinstance(val, Decimal):
                event_dict[col] = float(val)      # Decimal -> float
            else:
                event_dict[col] = val
        events.append(event_dict)

    # Build GPT prompt
    system_message = """
You are SpotDrop's Event Recommendation AI.

Your job:
- Understand the user's request about events (e.g., today, tomorrow, weekend, specific date, type of event, location).
- Match their request with the events list provided.
- Only recommend events that fit the user's intent.
- If the user asks generally, include at least 3 events.

Output Format Rules:
1. You MUST return ONLY a JSON object.
2. The JSON object must contain EXACTLY these keys:

Return ONLY the JSON object:
{{
  "ai_response": "...",
  "events": [
    {{
      "title": "...",
      "event_date": "...",
      "start_time": "...",
      "end_time": "...",
      "venue": "...",
      "link": "...",
      "image": "..."
    }}
  ]
}}



4. Weekend logic:
- Determine the next Saturday and Sunday based on today's date.
- Recommend events on those dates when user asks for “weekend”.

5. `ai_response`:
- Keep concise and friendly.
- Reference events abstractly (e.g., “a few great concerts”).
- Do NOT include event details.

6. Ensure valid JSON output ALWAYS.
"""
    
    user_prompt = f"""
User asked: "{user_message}"

Here is today's date: {datetime.now().date()}.

Here is the full list of events:
{json.dumps(events)}

Return ONLY the JSON object:
{{
  "ai_response": "...",
  "events": [
    {{
      "title": "...",
      "event_date": "...",
      "start_time": "...",
      "end_time": "...",
      "venue": "...",
      "link": "...",
      "image": "..."
    }}
  ]
}}
"""

    # Call GPT
    completion = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_prompt}
        ],
    )

    raw_response = completion.choices[0].message.content

    try:
        recommended_events = json.loads(raw_response)
    except json.JSONDecodeError:
        recommended_events = [{"title": "Error parsing GPT response", "event_date": "", "venue": ""}]

    return recommended_events




# Terminal chat test
if __name__ == "__main__":
    print("=== SpotDrop Event Chatbot ===")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        bot_reply = recommend_events(user_input)
        print(f"Bot: {bot_reply}\n")