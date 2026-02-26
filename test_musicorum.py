import unittest
import sys
import os
from unittest.mock import patch, MagicMock

# Add the repo directory to the path
sys.path.insert(0, '')

# Import requests for exception handling
import requests

class TestMusicorum(unittest.TestCase):
    
    def test_imports(self):
        """Test that all required modules can be imported"""
        try:
            from Musicorum import (
                route, run, request,
                spotipy, oauth2,
                os, urllib,
                requests, time, sys
            )
        except ImportError as e:
            self.fail(f"Failed to import required modules: {e}")
    
    def test_port_number_defined(self):
        """Test that PORT_NUMBER is defined"""
        from Musicorum import PORT_NUMBER
        self.assertIsInstance(PORT_NUMBER, int)
        self.assertGreater(PORT_NUMBER, 0)
    
    def test_sp_oauth_exists(self):
        """Test that sp_oauth object exists"""
        from Musicorum import sp_oauth
        self.assertIsNotNone(sp_oauth)
    
    @patch('Musicorum.sp_oauth')
    def test_getspoauthuri(self, mock_sp_oauth):
        """Test getSPOauthURI function"""
        mock_sp_oauth.get_authorize_url.return_value = 'https://example.com/auth'
        from Musicorum import getSPOauthURI
        result = getSPOauthURI()
        self.assertEqual(result, 'https://example.com/auth')
    
    @patch('Musicorum.sp_oauth')
    def test_getspoauthuri_returns_url(self, mock_sp_oauth):
        """Test getSPOauthURI returns a valid URL string"""
        mock_sp_oauth.get_authorize_url.return_value = 'https://accounts.spotify.com/authorize'
        from Musicorum import getSPOauthURI
        result = getSPOauthURI()
        self.assertTrue(result.startswith('https://'))

class TestMusicorumIntegration(unittest.TestCase):
    
    @patch('Musicorum.sp_oauth')
    def test_login_button_generation(self, mock_sp_oauth):
        """Test that login button HTML is generated correctly"""
        mock_sp_oauth.get_authorize_url.return_value = 'https://accounts.spotify.com/authorize'
        
        # Import after patching
        from Musicorum import getSPOauthURI
        
        auth_url = getSPOauthURI()
        htmlLoginButton = f"<a href='{auth_url}'>Login to Spotify</a>"
        
        self.assertIn('Login to Spotify', htmlLoginButton)
        self.assertIn(auth_url, htmlLoginButton)


class TestMusicorumFunctions(unittest.TestCase):
    
    @patch('Musicorum.requests.get')
    @patch('Musicorum.urllib.request.urlretrieve')
    @patch('Musicorum.os.getcwd')
    def test_change_background_success(self, mock_getcwd, mock_urlretrieve, mock_get):
        """Test changeBackground function with successful response"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'item': {
                'album': {
                    'images': [{'url': 'http://example.com/image.jpg'}]
                }
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        mock_getcwd.return_value = ''
        
        from Musicorum import changeBackground
        result = changeBackground('fake_token')
        
        self.assertTrue(result)
    
    @patch('Musicorum.requests.get')
    def test_change_background_no_song(self, mock_get):
        """Test changeBackground function when no song is playing"""
        mock_response = MagicMock()
        mock_response.json.return_value = {'item': None}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        from Musicorum import changeBackground
        result = changeBackground('fake_token')
        
        self.assertFalse(result)
    
    @patch('Musicorum.requests.get')
    def test_change_background_api_error(self, mock_get):
        """Test changeBackground function with API error"""
        mock_get.side_effect = requests.exceptions.HTTPError("401 Client Error")
        
        from Musicorum import changeBackground
        result = changeBackground('fake_token')
        
        self.assertFalse(result)
    
    def test_port_number_is_valid(self):
        """Test that PORT_NUMBER is a valid port"""
        from Musicorum import PORT_NUMBER
        self.assertGreaterEqual(PORT_NUMBER, 1)
        self.assertLessEqual(PORT_NUMBER, 65535)
    
    def test_spotify_credentials_defined(self):
        """Test that Spotify credentials are properly defined"""
        from Musicorum import SPOTIPY_CLIENT_ID, SPOTIPY_CLIENT_SECRET, SPOTIPY_REDIRECT_URI
        
        self.assertIsInstance(SPOTIPY_CLIENT_ID, str)
        self.assertIsInstance(SPOTIPY_CLIENT_SECRET, str)
        self.assertIsInstance(SPOTIPY_REDIRECT_URI, str)
        self.assertIn('localhost', SPOTIPY_REDIRECT_URI)
    
    def test_route_decorator_exists(self):
        """Test that the index route is defined"""
        from Musicorum import index
        self.assertTrue(callable(index))

if __name__ == '__main__':
    unittest.main()
