"""Tests for HTML escaping."""
import pytest
from html import escape, unescape


class TestHTMLEscaping:
    """Test HTML escaping and unescaping."""
    
    def test_escape_special_characters(self):
        """Test escaping HTML special characters."""
        text = "<script>alert('xss')</script>"
        escaped = escape(text)
        assert "<" not in escaped
        assert "&lt;" in escaped
    
    def test_unescape_entities(self):
        """Test unescaping HTML entities."""
        text = "&lt;div&gt;"
        unescaped = unescape(text)
        assert "<div>" == unescaped
    
    def test_escape_quotes(self):
        """Test escaping quotes."""
        text = 'He said "hello"'
        escaped = escape(text, quote=True)
        assert '"' not in escaped or '&quot;' in escaped

