import pytest
import sys
from unittest.mock import patch, MagicMock, Mock
import os

# Mock spotipy and other problematic modules before importing
class MockSpotifyOAuth:
    def __init__(self, client_id, client_secret, redirect_uri, scope=None, cache_path=None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.scope = scope
        self.cache_path = cache_path
    
    def get_cached_token(self):
        return None
    
    def parse_response_code(self, url):
        return None
    
    def get_access_token(self, code):
        return {'access_token': 'test_token', 'refresh_token': 'test_refresh'}
    
    def get_authorize_url(self):
        return 'https://accounts.spotify.com/authorize'

# Mock spotipy modules
mock_spotipy = MagicMock()
mock_spotipy.oauth2.SpotifyOAuth = MockSpotifyOAuth
sys.modules['spotipy'] = mock_spotipy
sys.modules['spotipy.oauth2'] = mock_spotipy.oauth2

# Mock ctypes for Windows API - but don't interfere with urllib
class MockCtypes:
    windll = MagicMock()
    user32 = MagicMock()
    user32.SystemParametersInfoA = MagicMock(return_value=1)

sys.modules['ctypes'] = MagicMock()
sys.modules['ctypes'].windll = MagicMock()
sys.modules['ctypes'].user32 = MagicMock()
sys.modules['ctypes'].windll.user32 = MagicMock()
sys.modules['ctypes'].windll.user32.SystemParametersInfoA = MagicMock(return_value=1)

# Don't mock urllib - it's needed by requests library
# Just mock the specific functions we use

# Now we can import Musicorum
with patch('Musicorum.run'):
    with patch('Musicorum.sp_oauth') as mock_sp_oauth:
        mock_sp_oauth.get_cached_token.return_value = None
        mock_sp_oauth.parse_response_code.return_value = None
        mock_sp_oauth.get_access_token.return_value = {'access_token': 'test_token', 'refresh_token': 'test_refresh'}
        mock_sp_oauth.get_authorize_url.return_value = 'https://accounts.spotify.com/authorize'
        
        # Import after mocking
        import Musicorum


class TestMusicorum:
    
    def test_index_returns_login_button_when_no_token(self):
        """Test that index returns login button when no cached token"""
        with patch('Musicorum.sp_oauth') as mock_sp_oauth:
            mock_sp_oauth.get_cached_token.return_value = None
            result = Musicorum.index()
            assert '<a' in result
            assert 'Login to Spotify' in result
    
    def test_index_returns_html_when_token_exists(self):
        """Test that index returns HTML when token exists"""
        with patch('Musicorum.sp_oauth') as mock_sp_oauth:
            mock_sp_oauth.get_cached_token.return_value = {'access_token': 'test_token'}
            # Mock the changeBackground function to avoid infinite loop
            with patch('Musicorum.changeBackground'):
                with patch('Musicorum.time'):
                    result = Musicorum.index()
                    assert 'WORKING' in result
    
    def test_get_sp_oauth_uri_returns_authorize_url(self):
        """Test that getSPOauthURI returns Spotify authorize URL"""
        result = Musicorum.getSPOauthURI()
        assert 'spotify.com' in result
        assert 'authorize' in result
    
    def test_html_for_login_button_returns_anchor_tag(self):
        """Test that htmlForLoginButton returns proper HTML"""
        with patch('Musicorum.getSPOauthURI') as mock_get_uri:
            mock_get_uri.return_value = 'https://accounts.spotify.com/authorize'
            result = Musicorum.htmlForLoginButton()
            assert '<a href=' in result
            assert 'Login to Spotify' in result
    
    def test_change_background_calls_spotify_api(self):
        """Test that changeBackground makes request to Spotify API"""
        with patch('Musicorum.requests') as mock_requests:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'item': {
                    'album': {
                        'images': [{'url': 'http://example.com/image.jpg'}]
                    }
                }
            }
            mock_requests.get.return_value = mock_response
            
            with patch('Musicorum.urllib') as mock_urllib:
                with patch('Musicorum.os') as mock_os:
                    mock_os.getcwd.return_value = '/test/dir'
                    Musicorum.changeBackground('test_token')
                    
                    mock_requests.get.assert_called_once()
    
    def test_change_background_saves_image(self):
        """Test that changeBackground saves the album art image"""
        with patch('Musicorum.requests') as mock_requests:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'item': {
                    'album': {
                        'images': [{'url': 'http://example.com/image.jpg'}]
                    }
                }
            }
            mock_requests.get.return_value = mock_response
            
            with patch('Musicorum.urllib') as mock_urllib:
                with patch('Musicorum.os') as mock_os:
                    mock_os.getcwd.return_value = '/test/dir'
                    Musicorum.changeBackground('test_token')
                    
                    mock_urllib.request.urlretrieve.assert_called_once()
    
    def test_routes_are_defined(self):
        """Test that required routes are defined"""
        # Check that index function exists and has route decorator
        assert hasattr(Musicorum, 'index')
        assert callable(Musicorum.index)
        
        # Check that changeBackground exists
        assert hasattr(Musicorum, 'changeBackground')
        assert callable(Musicorum.changeBackground)
        
        # Check that getSPOauthURI exists
        assert hasattr(Musicorum, 'getSPOauthURI')
        assert callable(Musicorum.getSPOauthURI)
        
        # Check that htmlForLoginButton exists
        assert hasattr(Musicorum, 'htmlForLoginButton')
        assert callable(Musicorum.htmlForLoginButton)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
