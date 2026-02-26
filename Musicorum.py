from bottle import route, run, request
import spotipy
from spotipy import oauth2
import os
import urllib
import requests
import time
import sys

PORT_NUMBER = 3000

# Spotify Credentials
SPOTIPY_CLIENT_ID = '0aba7752b92a456dbd489873b3d80dea'
SPOTIPY_CLIENT_SECRET = '0742e0abc2864e56ad8d39871beb72d3'
SPOTIPY_REDIRECT_URI = 'http://localhost:3000'
SCOPE = 'user-library-read user-read-currently-playing user-read-playback-state'
CACHE = '.spotipyoauthcache'

sp_oauth = oauth2.SpotifyOAuth(
    SPOTIPY_CLIENT_ID,
    SPOTIPY_CLIENT_SECRET,
    SPOTIPY_REDIRECT_URI,
    scope=SCOPE,
    cache_path=CACHE
)

# Global variables for token management
access_token = ""
refresh_token = ""

# Track last image to avoid redundant changes
last_image_url = None


def change_background_linux(image_path):
    """Change desktop background for Linux systems"""
    try:
        import subprocess
        subprocess.run([
            'gsettings',
            'set',
            'org.gnome.desktop.background',
            'picture-uri',
            f'file://{image_path}'
        ], check=False)  # Don't fail if gsettings not available
    except Exception:
        pass


def change_background_windows(image_path):
    """Change desktop background for Windows systems"""
    try:
        import ctypes
        SPI_SETDESKWALLPAPER = 20
        ctypes.windll.user32.SystemParametersInfoA(SPI_SETDESKWALLPAPER, 0, image_path, 3)
    except Exception:
        pass


def change_background_macos(image_path):
    """Change desktop background for macOS systems"""
    try:
        import subprocess
        script = f'''tell application "System Events"
            set picture of every desktop to "{image_path}"
        end tell'''
        subprocess.run(['osascript', '-e', script], check=False)
    except Exception:
        pass


def changeBackground(token):
    """Change desktop background based on currently playing Spotify song"""
    global last_image_url
    
    try:
        # Get request with Spotify API, get the currently playing song
        results = requests.get(
            'https://api.spotify.com/v1/me/player/currently-playing',
            headers={'Authorization': 'Bearer ' + token},
            timeout=10
        )
        results.raise_for_status()
        r = results.json()
        
        # Check if there's actually a song playing
        if r.get('item') is None:
            return False
        
        image = r['item']['album']['images'][0]['url']
        
        # Only change background if image has changed
        if image == last_image_url:
            return False
        
        # Download the image
        urllib.request.urlretrieve(image, "current.jpg")
        
        # Get the current directory
        cwd = os.getcwd()
        image_path = os.path.join(cwd, "current.jpg")
        
        # Change background based on OS
        if sys.platform.startswith('win'):
            change_background_windows(image_path)
        elif sys.platform == 'darwin':
            change_background_macos(image_path)
        else:
            change_background_linux(image_path)
        
        last_image_url = image
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"Spotify API request failed: {e}")
        return False
    except Exception as e:
        print(f"Error changing background: {e}")
        return False


@route('/')
def index():
    global access_token, refresh_token
    
    # Get the cached tokens if they exist
    token_info = sp_oauth.get_cached_token()
    if token_info:
        print("Found cached token!")
        access_token = token_info['access_token']
        refresh_token = token_info['refresh_token']
    else:
        url = request.url
        code = sp_oauth.parse_response_code(url)
        if code:
            print("Found Spotify auth code in Request URL! Trying to get valid access token...")
            token_info = sp_oauth.get_access_token(code)
            access_token = token_info['access_token']
            refresh_token = token_info['refresh_token']
    
    if access_token:
        # Try to change background
        changed = changeBackground(access_token)
        if changed:
            return "<html><body><h1>Background changed!</h1></body></html>"
        else:
            return "<html><body><h1>Musicorum is running...</h1></body></html>"
    else:
        return htmlForLoginButton()


def htmlForLoginButton():
    auth_url = getSPOauthURI()
    htmlLoginButton = "<a href='" + auth_url + "'>Login to Spotify</a>"
    return htmlLoginButton


def getSPOauthURI():
    auth_url = sp_oauth.get_authorize_url()
    return auth_url


if __name__ == '__main__':
    print("Starting Musicorum server on port {}...".format(PORT_NUMBER))
    run(host='0.0.0.0', port=PORT_NUMBER, server='paste')
