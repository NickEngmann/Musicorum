import unittest
import sys
import os
from unittest.mock import patch, MagicMock, mock_open
import json

# Add the repo directory to the path
sys.path.insert(0, '')

class TestMusicorum(unittest.TestCase):
    
    def setUp(self):
        # Clear any cached imports
        if 'Musicorum' in sys.modules:
            del sys.modules['Musicorum']
    
    @patch('Musicorum.sp_oauth')
    @patch('Musicorum.request')
    def test_index_with_cached_token(self, mock_request, mock_sp_oauth):
        """Test index route with cached token"""
        mock_token_info = {
            'access_token': 'test_access_token',
            'refresh_token': 'test_refresh_token'
        }
        mock_sp_oauth.get_cached_token.return_value = mock_token_info
        
        # Mock the time.sleep to avoid blocking
        with patch('Musicorum.time.sleep'):
            with patch('Musicorum.changeBackground'):
                with patch('Musicorum.requests.post') as mock_post:
                    mock_response = MagicMock()
                    mock_response.json.return_value = {'access_token': 'new_token'}
                    mock_post.return_value = mock_response
                    
                    # Import after mocking
                    import Musicorum
                    
                    # Test that the function returns without error
                    result = Musicorum.index()
                    self.assertIn('WORKING', result)
    
    @patch('Musicorum.sp_oauth')
    @patch('Musicorum.request')
    def test_index_without_token(self, mock_request, mock_sp_oauth):
        """Test index route without token - should show login button"""
        mock_sp_oauth.get_cached_token.return_value = None
        mock_sp_oauth.get_authorize_url.return_value = 'https://spotify.com/auth'
        
        import Musicorum
        result = Musicorum.index()
        self.assertIn('Login to Spotify', result)
    
    @patch('Musicorum.requests.get')
    def test_change_background_success(self, mock_get):
        """Test changeBackground with successful Spotify API response"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'item': {
                'album': {
                    'images': [{'url': 'http://example.com/image.jpg'}]
                }
            }
        }
        mock_get.return_value = mock_response
        
        with patch('Musicorum.urllib') as mock_urllib:
            with patch('Musicorum.os') as mock_os:
                mock_os.getcwd.return_value = '/test/dir'
                mock_os.path.join.return_value = '/test/dir/current.jpg'
                
                with patch('Musicorum.ctypes') as mock_ctypes:
                    import Musicorum
                    Musicorum.changeBackground('test_token')
                    
                    mock_get.assert_called_once()
                    mock_urllib.urlretrieve.assert_called_once()
                    mock_ctypes.windll.user32.SystemParametersInfoA.assert_called_once()
    
    @patch('Musicorum.requests.get')
    def test_change_background_api_error(self, mock_get):
        """Test changeBackground with API error"""
        mock_get.side_effect = Exception('API Error')
        
        import Musicorum
        # Should not raise exception
        Musicorum.changeBackground('test_token')
    
    def test_html_for_login_button(self):
        """Test that login button HTML is generated correctly"""
        with patch('Musicorum.sp_oauth') as mock_sp_oauth:
            mock_sp_oauth.get_authorize_url.return_value = 'https://spotify.com/auth'
            
            import Musicorum
            result = Musicorum.htmlForLoginButton()
            self.assertIn('Login to Spotify', result)
    
    def test_get_sp_oauth_uri(self):
        """Test Spotify OAuth URI generation"""
        with patch('Musicorum.sp_oauth') as mock_sp_oauth:
            mock_sp_oauth.get_authorize_url.return_value = 'https://spotify.com/auth'
            
            import Musicorum
            result = Musicorum.getSPOauthURI()
            self.assertEqual(result, 'https://spotify.com/auth')

if __name__ == '__main__':
    unittest.main()
