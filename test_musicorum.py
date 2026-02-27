import pytest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the repo directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestSpotifyOAuth:
    """Test Spotify OAuth functionality"""
    
    def test_get_sp_oauth_uri(self):
        """Test that get_sp_oauth_uri returns a valid URL"""
        from Musicorum import get_sp_oauth_uri, sp_oauth
        
        with patch.object(sp_oauth, 'get_authorize_url', return_value='https://accounts.spotify.com/authorize'):
            result = get_sp_oauth_uri()
            assert result == 'https://accounts.spotify.com/authorize'


class TestHtmlForLoginButton:
    """Test HTML generation for login button"""
    
    def test_html_for_login_button_returns_string(self):
        """Test that html_for_login_button returns a string with login link"""
        from Musicorum import html_for_login_button
        
        result = html_for_login_button()
        assert isinstance(result, str)
        assert 'Login to Spotify' in result
        assert 'href=' in result


class TestChangeBackground:
    """Test changeBackground function"""
    
    @patch('Musicorum.requests.get')
    @patch('Musicorum.urllib.request.urlretrieve')
    @patch('Musicorum.os.getcwd')
    @patch('Musicorum.sys.platform', 'linux')
    @patch('Musicorum.os.system')
    def test_change_background_success(self, mock_system, mock_getcwd, mock_urlretrieve, mock_requests_get):
        """Test successful background change"""
        from Musicorum import change_background
        
        # Setup mocks
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'item': {
                'album': {
                    'images': [
                        {'url': 'https://example.com/image.jpg'}
                    ]
                }
            }
        }
        mock_response.raise_for_status = MagicMock()
        mock_requests_get.return_value = mock_response
        mock_getcwd.return_value = '/test/path'
        
        # Test
        result = change_background('test_token')
        
        # Verify
        mock_requests_get.assert_called_once()
        mock_urlretrieve.assert_called_once()
        assert result['status'] == 'success'
        assert 'image' in result


class TestIndexRoute:
    """Test the index route"""
    
    @patch('Musicorum.request')
    @patch('Musicorum.sp_oauth')
    def test_index_with_cached_token(self, mock_sp_oauth, mock_request):
        """Test index route with cached token"""
        from Musicorum import index
        
        mock_sp_oauth.get_cached_token.return_value = {
            'access_token': 'test_access_token',
            'refresh_token': 'test_refresh_token'
        }
        
        # Mock the change_background function to avoid infinite loop
        with patch('Musicorum.change_background') as mock_change_bg:
            mock_change_bg.return_value = {'status': 'success'}
            
            # Mock request.url to avoid parsing issues
            mock_request.url = 'http://localhost:3000'
            
            # This will return the result without infinite loop
            result = index()
            assert 'Background Updated' in result


class TestConfiguration:
    """Test application configuration"""
    
    def test_port_number_defined(self):
        """Test that PORT_NUMBER is defined"""
        import Musicorum
        assert hasattr(Musicorum, 'PORT_NUMBER')
        assert isinstance(Musicorum.PORT_NUMBER, int)


class TestPython3Compatibility:
    """Test Python 3 compatibility"""
    
    def test_imports_work(self):
        """Test that all imports work correctly in Python 3"""
        import Musicorum
        
        # Verify that urllib.request is used (Python 3 style)
        assert hasattr(Musicorum, 'urllib')


class TestErrorHandling:
    """Test error handling"""
    
    @patch('Musicorum.requests.get')
    @patch('Musicorum.sys.platform', 'linux')
    def test_change_background_with_invalid_response(self, mock_requests_get):
        """Test change_background handles invalid responses gracefully"""
        from Musicorum import change_background
        
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status = MagicMock()
        mock_requests_get.return_value = mock_response
        
        # This should raise an exception due to missing keys
        # The code raises ValueError for missing 'item' key
        with pytest.raises(ValueError):
            change_background('test_token')


class TestGetSpotifyImage:
    """Test get_current_track_image function"""
    
    @patch('Musicorum.requests.get')
    def test_get_current_track_image_success(self, mock_requests_get):
        """Test successful image URL retrieval"""
        from Musicorum import get_current_track_image
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'item': {
                'album': {
                    'images': [
                        {'url': 'https://example.com/image.jpg'}
                    ]
                }
            }
        }
        mock_response.raise_for_status = MagicMock()
        mock_requests_get.return_value = mock_response
        
        result = get_current_track_image('test_token')
        assert result == 'https://example.com/image.jpg'


class TestRefreshAccessToken:
    """Test refresh_access_token function"""
    
    @patch('Musicorum.requests.post')
    def test_refresh_access_token_success(self, mock_requests_post):
        """Test successful token refresh"""
        from Musicorum import refresh_access_token
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'access_token': 'new_access_token',
            'token_type': 'Bearer',
            'expires_in': 3600
        }
        mock_response.raise_for_status = MagicMock()
        mock_requests_post.return_value = mock_response
        
        result = refresh_access_token('test_refresh_token')
        assert result['access_token'] == 'new_access_token'


class TestIndexRouteNoToken:
    """Test index route when no token is available"""
    
    @patch('Musicorum.request')
    @patch('Musicorum.sp_oauth')
    def test_index_no_token_shows_login(self, mock_sp_oauth, mock_request):
        """Test that index shows login button when no token available"""
        from Musicorum import index
        
        mock_sp_oauth.get_cached_token.return_value = None
        mock_sp_oauth.parse_response_code.return_value = None
        
        # Mock request.url
        mock_request.url = 'http://localhost:3000'
        
        result = index()
        assert 'Login to Spotify' in result
