from bottle import route, run, request
import spotipy
from spotipy import oauth2
import ctypes
import os
import urllib.request
import requests
import time
import sys

PORT_NUMBER = 3000
# Spotify Credentials
# NOTE: In production, use environment variables instead of hardcoded values
SPOTIPY_CLIENT_ID = os.environ.get('SPOTIPY_CLIENT_ID', '0aba7752b92a456dbd489873b3d80dea')
SPOTIPY_CLIENT_SECRET = os.environ.get('SPOTIPY_CLIENT_SECRET', '0742e0abc2864e56ad8d39871beb72d3')
SPOTIPY_REDIRECT_URI = os.environ.get('SPOTIPY_REDIRECT_URI', 'http://localhost:3000')
SCOPE = 'user-library-read user-read-currently-playing user-read-playback-state'
CACHE = '.spotipyoauthcache'

sp_oauth = oauth2.SpotifyOAuth(
    SPOTIPY_CLIENT_ID,
    SPOTIPY_CLIENT_SECRET,
    SPOTIPY_REDIRECT_URI,
    scope=SCOPE,
    cache_path=CACHE
)

# Token storage (global for simplicity, but should be session-based in production)
token_info_cache = {}


def get_current_track_image(token):
    """Fetch the currently playing track's album image URL.
    
    Args:
        token: Spotify access token
        
    Returns:
        str: URL of the album image
        
    Raises:
        requests.exceptions.RequestException: If API request fails
        KeyError: If expected data is missing from response
    """
    response = requests.get(
        'https://api.spotify.com/v1/me/player/currently-playing',
        headers={'Authorization': 'Bearer ' + token}
    )
    response.raise_for_status()
    
    data = response.json()
    
    if 'item' not in data or not data['item']:
        raise ValueError("No currently playing track")
        
    if 'album' not in data['item'] or 'images' not in data['item']['album']:
        raise KeyError("Missing album image data")
        
    images = data['item']['album']['images']
    if not images:
        raise ValueError("No images available for current track")
        
    return images[0]['url']


def change_background(token):
    """Change desktop background to the currently playing track's album art.
    
    Args:
        token: Spotify access token
        
    Returns:
        dict: Status information
        
    Raises:
        Exception: If background change fails
    """
    try:
        image_url = get_current_track_image(token)
        
        # Download the image
        image_path = os.path.join(os.getcwd(), 'current.jpg')
        urllib.request.urlretrieve(image_url, image_path)
        
        # Change background (platform-specific)
        if sys.platform == 'win32':
            # Windows
            SPI_SETDESKWALLPAPER = 20
            ctypes.windll.user32.SystemParametersInfoA(
                SPI_SETDESKWALLPAPER, 0, image_path, 3
            )
        elif sys.platform == 'darwin':
            # macOS
            os.system(
                f"osascript -e 'tell application \"Finder\" to "
                f"set desktop picture to POSIX file \"{image_path}\"'")
        else:
            # Linux (GNOME)
            os.system(
                f"gsettings set org.gnome.desktop.background "
                f"picture-uri 'file://{image_path}'")
        
        return {'status': 'success', 'image': image_path}
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 204:
            return {'status': 'no_content', 'message': 'No track playing'}
        raise
    except (ValueError, KeyError) as e:
        raise e
    except Exception as e:
        raise Exception(f"Failed to change background: {str(e)}")


def refresh_access_token(refresh_token):
    """Refresh the Spotify access token.
    
    Args:
        refresh_token: Spotify refresh token
        
    Returns:
        dict: New token information
        
    Raises:
        requests.exceptions.RequestException: If refresh fails
    """
    response = requests.post(
        'https://accounts.spotify.com/api/token',
        data={
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token
        },
        auth=(SPOTIPY_CLIENT_ID, SPOTIPY_CLIENT_SECRET)
    )
    response.raise_for_status()
    
    return response.json()


@route('/')
def index():
    """Main route that handles Spotify authentication and background changes."""
    # Get cached token if exists
    token_info = sp_oauth.get_cached_token()
    
    if token_info:
        print("Found cached token!")
        access_token = token_info.get('access_token')
        refresh_token = token_info.get('refresh_token')
        
        if access_token:
            try:
                result = change_background(access_token)
                return f"<html><body><h1>Background Updated</h1><p>Status: {result.get('status', 'unknown')}</p></body></html>"
            except Exception as e:
                print(f"Error changing background: {e}")
                
                # Try to refresh token if access token expired
                if refresh_token:
                    try:
                        new_tokens = refresh_access_token(refresh_token)
                        access_token = new_tokens.get('access_token')
                        refresh_token = new_tokens.get('refresh_token')
                        
                        if access_token:
                            # Update cache with new tokens
                            token_info['access_token'] = access_token
                            token_info['refresh_token'] = refresh_token
                            sp_oauth._save_token_info(token_info)
                            
                            result = change_background(access_token)
                            return f"<html><body><h1>Token Refreshed & Background Updated</h1><p>Status: {result.get('status', 'unknown')}</p></body></html>"
                    except Exception as refresh_error:
                        print(f"Token refresh failed: {refresh_error}")
                        
                return f"<html><body><h1>Error</h1><p>{str(e)}</p><a href='{get_sp_oauth_uri()}'>Login to Spotify</a></body></html>"
    else:
        # Check for authorization code in URL
        url = request.url
        code = sp_oauth.parse_response_code(url)
        
        if code:
            print("Found Spotify auth code in Request URL! Trying to get valid access token...")
            token_info = sp_oauth.get_access_token(code)
            access_token = token_info.get('access_token')
            refresh_token = token_info.get('refresh_token')
            
            if access_token:
                try:
                    result = change_background(access_token)
                    return f"<html><body><h1>Authentication Successful & Background Updated</h1><p>Status: {result.get('status', 'unknown')}</p></body></html>"
                except Exception as e:
                    return f"<html><body><h1>Authentication Success but Background Update Failed</h1><p>{str(e)}</p></body></html>"
    
    # No valid token, show login button
    return html_for_login_button()


def html_for_login_button():
    """Generate HTML login button for Spotify authentication."""
    auth_url = get_sp_oauth_uri()
    return f"<a href='{auth_url}'>Login to Spotify</a>"


def get_sp_oauth_uri():
    """Get the Spotify OAuth authorization URL."""
    return sp_oauth.get_authorize_url()


if __name__ == '__main__':
    print(f"Starting Musicorum server on port {PORT_NUMBER}...")
    print("Open http://localhost:3000 in your browser to authenticate with Spotify.")
    run(host='0.0.0.0', port=PORT_NUMBER)
