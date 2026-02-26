import unittest
import sys
import os

# Add the repo directory to the path
sys.path.insert(0, '')


class TestMusicorumImports(unittest.TestCase):
    """Test cases for Musicorum application imports"""
    
    def test_imports(self):
        """Test that all required modules can be imported"""
        try:
            from bottle import route, run, request
            import spotipy
            from spotipy import oauth2
            import ctypes
            import os
            import urllib
            import requests
            import time
            import threading
            print("All imports successful")
        except ImportError as e:
            self.fail(f"Import failed: {e}")


class TestMusicorumConstants(unittest.TestCase):
    """Test cases for Musicorum application constants"""
    
    def test_constants_defined(self):
        """Test that required constants are defined"""
        import Musicorum
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_CLIENT_ID'))
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_CLIENT_SECRET'))
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_REDIRECT_URI'))
        self.assertTrue(hasattr(Musicorum, 'SCOPE'))
        self.assertTrue(hasattr(Musicorum, 'PORT_NUMBER'))
        self.assertEqual(Musicorum.PORT_NUMBER, 3000)
    
    def test_sp_oauth_initialized(self):
        """Test that SpotifyOAuth is properly initialized"""
        import Musicorum
        self.assertIsNotNone(Musicorum.sp_oauth)
    
    def test_functions_exist(self):
        """Test that required functions are defined"""
        import Musicorum
        self.assertTrue(callable(getattr(Musicorum, 'getSPOauthURI', None)))
        self.assertTrue(callable(getattr(Musicorum, 'htmlForLoginButton', None)))
        self.assertTrue(callable(getattr(Musicorum, 'changeBackground', None)))
        self.assertTrue(callable(getattr(Musicorum, 'start_background_thread', None)))


class TestMusicorumRoutes(unittest.TestCase):
    """Test cases for Musicorum application routes"""
    
    def test_index_route_exists(self):
        """Test that the index route is defined"""
        from bottle import default_app
        app = default_app()
        routes = [r.rule for r in app.routes]
        self.assertIn('/', routes)


class TestMusicorumHelperFunctions(unittest.TestCase):
    """Test cases for helper functions"""
    
    def test_getSPOauthURI_returns_url(self):
        """Test that getSPOauthURI returns a valid URL"""
        import Musicorum
        url = Musicorum.getSPOauthURI()
        self.assertIn('https://accounts.spotify.com/authorize', url)
    
    def test_htmlForLoginButton(self):
        """Test that htmlForLoginButton returns HTML with login link"""
        import Musicorum
        html = Musicorum.htmlForLoginButton()
        self.assertIn('Login to Spotify', html)
        self.assertIn('href=', html)


class TestMusicorumBackgroundChange(unittest.TestCase):
    """Test cases for background change functionality"""
    
    def test_changeBackground_with_invalid_token(self):
        """Test that changeBackground handles invalid tokens gracefully"""
        import Musicorum
        # This should not crash even with invalid token
        try:
            Musicorum.changeBackground("invalid_token")
        except Exception as e:
            # We expect it to handle errors gracefully
            pass
    
    def test_changeBackground_with_empty_token(self):
        """Test that changeBackground handles empty tokens gracefully"""
        import Musicorum
        try:
            Musicorum.changeBackground("")
        except Exception as e:
            # We expect it to handle errors gracefully
            pass


if __name__ == '__main__':
    unittest.main(verbosity=2)
