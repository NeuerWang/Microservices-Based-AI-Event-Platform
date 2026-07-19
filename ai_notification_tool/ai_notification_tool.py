import openai
import os
import json
from dotenv import load_dotenv

# Load environment variables (OPENAI_API_KEY)
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_notification_copy(event_data, user_interest):
    """
    Generates compelling push notification copy for an event
    based on a user's interest.
    """
    
    # Convert the event data dict to a clean JSON string for the prompt
    prompt_data = {
        "title": event_data.get('title'),
        "date": event_data.get('date'),
        "location": event_data.get('location'),
        "description": event_data.get('description', 'No description available.')[:200] # Truncate description
    }
    event_json_string = json.dumps(prompt_data)

    SYSTEM_PROMPT = """
    You are an expert push notification copywriter. Your tone is enthusiastic, 
    friendly, and compelling, like a friend hyping up an event. 
    You MUST use emojis. Your goal is to make the event sound unmissable.
    
    CRITICAL: Keep the entire response under 160 characters to fit on a lock screen.
    """
    
    USER_PROMPT = f"""
    Rewrite this event for a user who is interested in: **{user_interest}**
    
    Event Data:
    {event_json_string}
    """
    
    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_PROMPT}
            ],
            temperature=0.7,  # Add some creativity
            max_tokens=50   # Hard limit on response length
        )
        
        copy = response.choices[0].message.content.strip()
        
        # Final check to remove any quotes the AI might add
        if copy.startswith('"') and copy.endswith('"'):
            copy = copy[1:-1]
            
        return copy
        
    except Exception as e:
        print(f"Error generating notification copy: {e}")
        return None