import unittest
import sys
import os

# Test that the module can be imported
class TestMusicorumImport(unittest.TestCase):
    def test_import_module(self):
        """Test that Musicorum module can be imported"""
        try:
            import Musicorum
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import Musicorum module: {e}")

class TestMusicorumFunctions(unittest.TestCase):
    def test_get_sp_oauth_uri_exists(self):
        """Test that getSPOauthURI function exists"""
        import Musicorum
        self.assertTrue(hasattr(Musicorum, 'getSPOauthURI'))
        self.assertTrue(callable(getattr(Musicorum, 'getSPOauthURI')))
    
    def test_html_for_login_button_exists(self):
        """Test that htmlForLoginButton function exists"""
        import Musicorum
        self.assertTrue(hasattr(Musicorum, 'htmlForLoginButton'))
        self.assertTrue(callable(getattr(Musicorum, 'htmlForLoginButton')))
    
    def test_constants_defined(self):
        """Test that required constants are defined"""
        import Musicorum
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_CLIENT_ID'))
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_CLIENT_SECRET'))
        self.assertTrue(hasattr(Musicorum, 'SPOTIPY_REDIRECT_URI'))
        self.assertTrue(hasattr(Musicorum, 'SCOPE'))
        self.assertTrue(hasattr(Musicorum, 'PORT_NUMBER'))

class TestMusicorumCodeQuality(unittest.TestCase):
    def test_no_undefined_variables_in_changebackground(self):
        """Test that changeBackground doesn't reference undefined variables"""
        with open('Musicorum.py', 'r') as f:
            content = f.read()
            # Check for undefined client_id and client_secret usage
            self.assertNotIn('client_id', content, "Found undefined 'client_id' variable")
            self.assertNotIn('client_secret', content, "Found undefined 'client_secret' variable")
    
    def test_no_print_statements(self):
        """Test that code uses print function (Python 3 compatible)"""
        with open('Musicorum.py', 'r') as f:
            content = f.read()
            # Check for print statements without parentheses (Python 2 style)
            lines = content.split('\n')
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('print ') and not stripped.startswith('print('):
                    self.fail(f"Found Python 2 print statement: {line}")

class TestMusicorumSyntax(unittest.TestCase):
    def test_python_syntax_valid(self):
        """Test that Musicorum.py has valid Python syntax"""
        try:
            with open('Musicorum.py', 'r') as f:
                code = f.read()
            compile(code, 'Musicorum.py', 'exec')
        except SyntaxError as e:
            self.fail(f"Musicorum.py has syntax errors: {e}")

if __name__ == '__main__':
    unittest.main()
