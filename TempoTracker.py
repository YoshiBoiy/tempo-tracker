import requests
import spotipy.util as util
import re

# Key mapping for musical keys (0-11 for C through B, -1 for no key detected)
keys = {0: "C", 1: "C#", 2: "D", 3: "D#", 4: "E", 5: "F",
        6: "F#", 7: "G", 8: "G#", 9: "A", 10: "A#", 11: "B", -1: "No key detected"}

# Mode mapping (0 = minor, 1 = major)
modes = {0: "minor", 1: "major"}

# Spotify API credentials
username = 'aditya2265'
client_id = '7b06ba074a434a7fa65f409c899e43f0'
client_secret = '44261d3ad34b4999aeba2ed5eb8bbacd'
redirect_uri = 'http://localhost:8888/callback'

scope = "playlist-modify-public"


def parse_track_id(user_input):
    """
    Parse and clean track ID from user input.
    Supports:
    - Track IDs: '6Ec5LeRzkisa5KJtwLfOoW'
    - Track URIs: 'spotify:track:6Ec5LeRzkisa5KJtwLfOoW'
    - URLs: 'https://open.spotify.com/track/6Ec5LeRzkisa5KJtwLfOoW?si=...'
    - Removes query parameters and extracts just the track ID
    """
    # Remove query parameters if present
    user_input = user_input.split('?')[0]
    
    # Extract track ID from Spotify URI (spotify:track:ID)
    if user_input.startswith('spotify:track:'):
        return user_input.replace('spotify:track:', '')
    
    # Extract track ID from Spotify URL
    url_match = re.search(r'track/([a-zA-Z0-9]+)', user_input)
    if url_match:
        return url_match.group(1)
    
    # Assume it's already a track ID (22 characters, alphanumeric)
    track_id = user_input.strip()
    if len(track_id) == 22 and track_id.isalnum():
        return track_id
    
    return None


def get_audio_analysis(track_id, access_token):
    """
    Fetch audio analysis data from Spotify API for a given track ID.
    Returns the analysis data dictionary or None if error occurs.
    """
    analysis_api_endpoint = f"https://api.spotify.com/v1/audio-analysis/{track_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(analysis_api_endpoint, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            print("Error: Authentication failed. Please check your credentials and try again.")
            return None
        elif response.status_code == 404:
            print(f"Error: Track ID '{track_id}' not found. Please check the track ID and try again.")
            return None
        elif response.status_code == 429:
            print("Error: Rate limit exceeded. Please wait a moment and try again.")
            return None
        else:
            print(f"Error: Failed to fetch audio analysis. Status code: {response.status_code}")
            if response.text:
                print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error: Network error occurred - {e}")
        return None


def display_analysis(track_id, analysis_data):
    """
    Display the audio analysis results in a formatted way.
    """
    track_info = analysis_data.get("track", {})
    
    tempo = track_info.get("tempo")
    tempo_confidence = track_info.get("tempo_confidence")
    key = track_info.get("key")
    key_confidence = track_info.get("key_confidence")
    mode = track_info.get("mode")
    
    print("\n" + "="*50)
    print(f"Audio Analysis for Track ID: {track_id}")
    print("="*50)
    
    if tempo is not None:
        print(f"\nTempo: {tempo:.2f} BPM")
        if tempo_confidence is not None:
            print(f"Tempo Confidence: {tempo_confidence:.2%}")
    else:
        print("\nTempo: Not available")
    
    if key is not None and key != -1:
        key_name = keys.get(key, f"Unknown key ({key})")
        mode_name = modes.get(mode, "unknown") if mode is not None else "unknown"
        print(f"Key: {key_name} {mode_name}")
        if key_confidence is not None:
            print(f"Key Confidence: {key_confidence:.2%}")
    elif key == -1:
        print("Key: No key detected")
    else:
        print("Key: Not available")
    
    print("="*50 + "\n")


def main():
    """
    Main function to run the TempoTracker application.
    """
    print("TempoTracker - Spotify Track Key and Tempo Analyzer")
    print("-" * 50)
    
    # Authenticate with Spotify
    print("\nAuthenticating with Spotify...")
    try:
        token = util.prompt_for_user_token(
            username, scope, client_id, client_secret, redirect_uri
        )
        
        if not token:
            print("Error: Failed to obtain access token. Please check your credentials.")
            return
            
        print("Authentication successful!\n")
        
    except Exception as e:
        print(f"Error during authentication: {e}")
        return
    
    # Get track ID from user
    while True:
        user_input = input("Enter a Spotify track ID, URI, or URL: ").strip()
        
        if not user_input:
            print("Please enter a valid track ID, URI, or URL.")
            continue
        
        track_id = parse_track_id(user_input)
        
        if not track_id:
            print("Error: Invalid track ID format. Please enter a valid Spotify track ID, URI, or URL.")
            continue
        
        # Fetch and display analysis
        analysis_data = get_audio_analysis(track_id, token)
        
        if analysis_data:
            display_analysis(track_id, analysis_data)
        
        # Ask if user wants to analyze another track
        another = input("Analyze another track? (y/n): ").strip().lower()
        if another != 'y':
            break
    
    print("\nThank you for using TempoTracker!")


if __name__ == "__main__":
    main()
