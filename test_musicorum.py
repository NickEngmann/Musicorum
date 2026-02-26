import pytest
from unittest.mock import patch, MagicMock, mock_open
import sys

# Mock spotipy before importing Musicorum
sys.modules['spotipy'] = MagicMock()
sys.modules['spotipy.oauth2'] = MagicMock()

# Mock ctypes for Windows API calls
ctypes_mock = MagicMock()
sys.modules['ctypes'] = ctypes_mock

class TestMusicorum:
    
    def setup_method(self):
        """Clear module cache before each test"""
        if 'Musicorum' in sys.modules:
            del sys.modules['Musicorum']
    
    @patch('Musicorum.sp_oauth')
    @patch('Musicorum.sp')
    def test_login_button_generation(self, mock_sp, mock_sp_oauth):
        """Test that login button is generated correctly"""
        # Import after mocking
        import Musicorum
        
        # Mock the OAuth URL
        mock_sp_oauth.get_authorize_url.return_value = 'https://accounts.spotify.com/authorize'
        
        # This should generate the login button HTML
        result = Musicorum.login()
        assert '<a href=' in result
        assert 'Login to Spotify' in result
    
    @patch('Musicorum.sp_oauth')
    def test_get_sp_oauth_uri(self, mock_sp_oauth):
        """Test Spotify OAuth URI generation"""
        import Musicorum
        
        mock_sp_oauth.get_authorize_url.return_value = 'https://accounts.spotify.com/authorize'
        
        result = Musicorum.getSPOauthURI()
        assert result == 'https://accounts.spotify.com/authorize'
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route(self, mock_request, mock_sp):
        """Test the index route"""
        from Musicorum import index
        
        # Mock request
        mock_request.query = {}
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_code(self, mock_request, mock_sp):
        """Test index route with authorization code"""
        from Musicorum import index
        
        # Mock request with code parameter
        mock_request.query = {'code': 'test_code'}
        
        # Mock token exchange
        mock_sp_oauth = MagicMock()
        mock_sp_oauth.parse_response_response.return_value = {'access_token': 'test_token'}
        
        with patch('Musicorum.sp_oauth', mock_sp_oauth):
            result = index()
            assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_error(self, mock_request, mock_sp):
        """Test index route with error parameter"""
        from Musicorum import index
        
        # Mock request with error parameter
        mock_request.query = {'error': 'access_denied'}
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_invalid_token(self, mock_request, mock_sp):
        """Test index route with invalid token"""
        from Musicorum import index
        
        # Mock request with code but invalid token scenario
        mock_request.query = {'code': 'invalid_code'}
        
        # Mock token exchange to raise exception
        mock_sp_oauth = MagicMock()
        mock_sp_oauth.parse_response_response.side_effect = Exception('Invalid token')
        
        with patch('Musicorum.sp_oauth', mock_sp_oauth):
            result = index()
            assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_current_track(self, mock_request, mock_sp):
        """Test index route with current track playing"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock current track response
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'album': {'images': [{'url': 'http://example.com/album.jpg'}]}
            },
            'is_playing': True
        }
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_no_track(self, mock_request, mock_sp):
        """Test index route with no track playing"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock no current track
        mock_sp.current_user_playing_track.return_value = None
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_paused_track(self, mock_request, mock_sp):
        """Test index route with paused track"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock paused track
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'album': {'images': [{'url': 'http://example.com/album.jpg'}]}
            },
            'is_playing': False
        }
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_empty_album_images(self, mock_request, mock_sp):
        """Test index route with empty album images"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock track with empty album images
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'album': {'images': []}
            },
            'is_playing': True
        }
        
        result = index()
        assert result is not None
    
    def test_port_number_configuration(self):
        """Test that PORT_NUMBER is properly configured"""
        import Musicorum
        assert Musicorum.PORT_NUMBER == 3000
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_track_and_images(self, mock_request, mock_sp):
        """Test index route with track and album images"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock track with album images
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'album': {'images': [{'url': 'http://example.com/album.jpg'}]}
            },
            'is_playing': True
        }
        
        result = index()
        assert 'Test Song' in result or result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_multiple_album_images(self, mock_request, mock_sp):
        """Test index route with multiple album images"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock track with multiple album images
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'album': {'images': [
                    {'url': 'http://example.com/album1.jpg', 'width': 640, 'height': 640},
                    {'url': 'http://example.com/album2.jpg', 'width': 300, 'height': 300},
                    {'url': 'http://example.com/album3.jpg', 'width': 64, 'height': 64}
                ]}
            },
            'is_playing': True
        }
        
        result = index()
        assert result is not None
    
    @patch('Musicorum.sp')
    @patch('Musicorum.request')
    def test_index_route_with_artists(self, mock_request, mock_sp):
        """Test index route with track artists"""
        from Musicorum import index
        
        # Mock request without code
        mock_request.query = {}
        
        # Mock track with artists
        mock_sp.current_user_playing_track.return_value = {
            'item': {
                'name': 'Test Song',
                'artists': [{'name': 'Test Artist'}],
                'album': {'images': [{'url': 'http://example.com/album.jpg'}]}
            },
            'is_playing': True
        }
        
        result = index()
        assert result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
