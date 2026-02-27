import pytest
import sys
import unittest.mock as mock

# Mock spotipy.oauth2.SpotifyOAuth before any imports
class MockSpotifyOAuth:
    def __init__(self, client_id, client_secret, redirect_uri, scope=None, cache_path=None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.scope = scope
        self.cache_path = cache_path
        self.auth_url = 'https://accounts.spotify.com/authorize'
    
    def get_cached_token(self):
        return None
    
    def parse_response_code(self, url):
        return None
    
    def get_access_token(self, code):
        return {'access_token': 'test_token', 'refresh_token': 'test_refresh'}
    
    def get_authorize_url(self):
        return self.auth_url

# Mock spotipy module
mock_spotipy = mock.MagicMock()
mock_spotipy.oauth2.SpotifyOAuth = MockSpotifyOAuth
mock_spotipy.Spotify = mock.MagicMock()

# Mock spotipy.oauth2 module
mock_spotipy_oauth2 = mock.MagicMock()
mock_spotipy_oauth2.SpotifyOAuth = MockSpotifyOAuth

# Set up sys.modules for mocking
sys.modules['spotipy'] = mock_spotipy
sys.modules['spotipy.oauth2'] = mock_spotipy_oauth2

# Mock other external dependencies
with mock.patch('spotipy.oauth2.SpotifyOAuth', MockSpotifyOAuth):
    with mock.patch('Musicorum.run') as mock_run:
        # Import Musicorum - this will trigger the run() call at module level
        import Musicorum
        
        # Reset the mock since it was called during import
        mock_run.reset_mock()


class TestMusicorum:
    
    def test_getSPOauthURI(self):
        """Test that Spotify OAuth URL is generated correctly"""
        auth_url = Musicorum.getSPOauthURI()
        assert auth_url is not None
        assert 'spotify.com' in auth_url.lower()
    
    def test_htmlForLoginButton(self):
        """Test that login button HTML is generated correctly"""
        html = Musicorum.htmlForLoginButton()
        assert '<a' in html
        assert 'Login to Spotify' in html
        assert 'href=' in html
    
    def test_index_route_exists(self):
        """Test that the index route is defined"""
        # Check that the index function exists and is callable
        assert callable(Musicorum.index)
    
    def test_changeBackground_function_exists(self):
        """Test that changeBackground function exists"""
        assert callable(Musicorum.changeBackground)
    
    def test_sp_oauth_instance(self):
        """Test that sp_oauth is properly initialized"""
        assert hasattr(Musicorum, 'sp_oauth')
        assert Musicorum.sp_oauth is not None
    
    def test_port_number(self):
        """Test that PORT_NUMBER is set correctly"""
        assert Musicorum.PORT_NUMBER == 3000
    
    def test_spotify_credentials_exist(self):
        """Test that Spotify credentials are defined"""
        assert hasattr(Musicorum, 'SPOTIPY_CLIENT_ID')
        assert hasattr(Musicorum, 'SPOTIPY_CLIENT_SECRET')
        assert hasattr(Musicorum, 'SPOTIPY_REDIRECT_URI')
        assert Musicorum.SPOTIPY_CLIENT_ID == '0aba7752b92a456dbd489873b3d80dea'
        assert Musicorum.SPOTIPY_CLIENT_SECRET == '0742e0abc2864e56ad8d39871beb72d3'
        assert Musicorum.SPOTIPY_REDIRECT_URI == 'http://localhost:3000'
    
    def test_index_function_signature(self):
        """Test that index function has correct signature"""
        import inspect
        sig = inspect.signature(Musicorum.index)
        params = list(sig.parameters.keys())
        assert 'token' in params
    
    def test_changeBackground_function_signature(self):
        """Test that changeBackground function has correct signature"""
        import inspect
        sig = inspect.signature(Musicorum.changeBackground)
        params = list(sig.parameters.keys())
        assert 'token' in params


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
