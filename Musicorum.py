from bottle import route, run, request
import spotipy
from spotipy import oauth2
import ctypes
import os
import urllib
import requests
import time
import threading

PORT_NUMBER = 3000
#Spotify Credentials
SPOTIPY_CLIENT_ID='0aba7752b92a456dbd489873b3d80dea'
SPOTIPY_CLIENT_SECRET='0742e0abc2864e56ad8d39871beb72d3'
SPOTIPY_REDIRECT_URI = 'http://localhost:3000'
SCOPE = 'user-library-read user-read-currently-playing user-read-playback-state'
CACHE = '.spotipyoauthcache'

sp_oauth = oauth2.SpotifyOAuth( SPOTIPY_CLIENT_ID, SPOTIPY_CLIENT_SECRET,SPOTIPY_REDIRECT_URI,scope=SCOPE,cache_path=CACHE )
#timeout for refreshing
timeout = 4 # Four seconds
access_token = ""
refresh_token = ""

# Global variable to control the background change thread
background_thread_running = False

def changeBackground(token):
    """Change desktop background to currently playing song's album art"""
    try:
        # Get request with Spotify API, get the currently playing song
        results = requests.get('https://api.spotify.com/v1/me/player/currently-playing', 
                              headers={'Authorization': 'Bearer ' + token}, timeout=5)
        results.raise_for_status()
        r = results.json()
        
        if 'item' not in r or not r['item']:
            print("No song currently playing")
            return
            
        image = r['item']['album']['images'][0]['url']
        # Use urllib.request for Python 3 compatibility
        import urllib.request
        urllib.request.urlretrieve(image, "current.jpg")
        
        # Get the current directory
        cwd = os.getcwd()
        # Add the image to the current directory
        image_path = os.path.join(cwd, "current.jpg")
        
        # Change desktop background based on OS
        if os.name == 'nt':  # Windows
            SPI_SETDESKWALLPAPER = 20
            ctypes.windll.user32.SystemParametersInfoA(SPI_SETDESKWALLPAPER, 0, image_path, 3)
        elif os.name == 'posix':  # macOS or Linux
            # Try macOS first
            try:
                os.system('osascript -e "set desktop picture to POSIX file \"' + image_path + '\""')
            except:
                # Try Linux (GNOME)
                try:
                    os.system('gsettings set org.gnome.desktop.background picture-uri file://' + image_path)
                except:
                    print("Could not set wallpaper on this OS")
        else:
            print("Unsupported operating system")
            
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
    except Exception as e:
        print(f"Error changing background: {e}")

def start_background_thread():
    """Start a background thread to periodically change the wallpaper"""
    global background_thread_running
    background_thread_running = True
    
    def background_task():
        while background_thread_running and access_token:
            try:
                changeBackground(access_token)
            except Exception as e:
                print(f"Background task error: {e}")
            time.sleep(timeout)
    
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    return thread

@route('/')
def index():
    global access_token, refresh_token
    
    # Get the cached tokens if they exist
    token_info = sp_oauth.get_cached_token()
    if token_info:
        print("Found cached token!")
        access_token = token_info['access_token']
        refresh_token = token_info['refresh_token']
        start_background_thread()
    else:
        url = request.url
        code = sp_oauth.parse_response_code(url)
        if code:
            print("Found Spotify auth code in Request URL! Trying to get valid access token...")
            token_info = sp_oauth.get_access_token(code)
            access_token = token_info['access_token']
            refresh_token = token_info['refresh_token']
            start_background_thread()
    
    if access_token:
        return "<html><body>WORKING<br>Currently changing background every {} seconds</body></html>".format(timeout)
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
    run(host='', port=PORT_NUMBER)
