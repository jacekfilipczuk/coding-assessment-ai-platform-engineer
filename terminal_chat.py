# terminal_chat.py

import requests
from typing import Optional, Dict, Any
from config import API_URL


# --- State Management ---
# The client needs to track the URL suggestions from the last assistant response
last_response_sources: Dict[str, Any] = {}
last_follow_up_url: Optional[str] = None

def format_assistant_response(response_data: Dict[str, Any]):
    """Formats the JSON response into a readable terminal output."""
    
    # Update global state for follow-ups
    global last_response_sources
    
    # Store sources for easy lookup by the user
    last_response_sources = {}
    
    print("\n" + "="*80)
    print(f"🤖 **Assistant Response (Context: {response_data['context_used']})**")
    print("="*80)
    print(response_data['answer'])
    print("\n" + "-"*80)
    
    # Print Sources
    print("📚 **Sources Used:**")
    if response_data['sources']:
        for i, source in enumerate(response_data['sources']):
            # Store source for internal lookup by number (1, 2, 3...)
            source_key = str(i + 1)
            last_response_sources[source_key] = source['url']
            
            # Print the source information
            print(f"  [{source_key}] **{source['title']}**")
            print(f"      URL: {source['url']}")
            print(f"      Snippet: {source['snippet']}")
    else:
        print("  None.")

    print("-" * 80)
    print(f"💡 **Next Step Suggestion:** {response_data['next_action_suggestion']}")
    print("="*80 + "\n")


def get_user_input() -> str:
    """Prompts the user for input and handles special commands."""
    return input("👤 User: ")

def determine_follow_up_url(message: str) -> Optional[str]:
    """
    Checks if the user's message is a follow-up request and attempts to
    parse the source number or URL.
    """
    global last_response_sources
    
    msg_lower = message.lower()
    
    # 1. Check for a direct request on a source number (e.g., "Tell me more about 1")
    if any(keyword in msg_lower for keyword in ["more about", "details on", "source"]):
        
        # Look for a number (1, 2, 3...)
        for key, url in last_response_sources.items():
            if key in message.split(): # Check if the source number is in the command
                print(f"-> Detected follow-up request for Source [{key}]...")
                return url
        
        # 2. Check for a direct request containing a URL
        for url in last_response_sources.values():
            if url in message:
                print(f"-> Detected follow-up request for URL: {url}...")
                return url
                
    return None

def main_chat_loop():
    """Main loop for the terminal chat interface."""
    global last_follow_up_url

    print("--- AI Platform Engineering Assistant ---")
    print("Ask about industry trends (e.g., 'What's new in AI regulations?').")
    print("Type 'quit' or 'exit' to end the session.\n")

    while True:
        try:
            user_input = get_user_input()
            
            if user_input.lower() in ['quit', 'exit']:
                print("\nGoodbye!")
                break
            
            # 1. Determine if this is an initial query or a follow-up
            detected_url = determine_follow_up_url(user_input)
            
            if detected_url:
                # If a URL is detected, set the follow_up_url flag for the API
                last_follow_up_url = detected_url
            else:
                # Clear the follow-up URL for a new, initial query
                last_follow_up_url = None

            # 2. Build the request payload
            payload = {
                "user_message": user_input,
                "follow_up_url": last_follow_up_url
            }

            # 3. Call the API
            response = requests.post(API_URL, json=payload)
            response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
            
            # 4. Format and print the result
            response_data = response.json()
            format_assistant_response(response_data)
            
        except requests.exceptions.ConnectionError:
            print(f"\n[ERROR] Could not connect to the API at {API_URL}.")
            print("Please ensure your FastAPI server is running in a separate terminal via 'python api.py'.")
            break
        except requests.exceptions.HTTPError as e:
            print(f"\n[ERROR] API returned an error: {e}")
            print(f"Response body: {response.text}")
            break
        except Exception as e:
            print(f"\n[ERROR] An unexpected error occurred: {e}")
            break

if __name__ == "__main__":
    main_chat_loop()