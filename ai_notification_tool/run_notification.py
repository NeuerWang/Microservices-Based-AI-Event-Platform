import json
from ai_notification_tool import generate_notification_copy

def process_event_from_file(filename="events.json"):
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find the file {filename}")
        print("Please create this file with the 'user_interest' and 'event_data' keys.")
        return
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {filename}.")
        return

    # Extract the two required pieces of data
    user_interest = data.get("user_interest")
    event_data = data.get("event_data")

    if not user_interest or not event_data:
        print("Error: The JSON file must contain 'user_interest' and 'event_data' keys.")
        return

    print(f"Processing event for user interest: '{user_interest}'")
    print(f"Event: {event_data.get('title')}\n")


    notification_text = generate_notification_copy(event_data, user_interest)

    # Print the result
    if notification_text:
        print("--- Generated Notification ---")
        print(notification_text)
        print("----------------------------")
    else:
        print("Could not generate notification copy.")

if __name__ == "__main__":
    process_event_from_file()