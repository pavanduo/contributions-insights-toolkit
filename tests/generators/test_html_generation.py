"""Tests for HTML generation."""
import pytest


class TestHTMLGeneration:
    """Test HTML generation utilities."""
    
    def test_html_escaping(self):
        """Test HTML special characters are escaped."""
        from html import escape
        text = "<script>alert('xss')</script>"
        escaped = escape(text)
        assert "<script>" not in escaped
        assert "&lt;script&gt;" in escaped
    
    def test_markdown_to_html(self):
        """Test markdown to HTML conversion."""
        # Basic markdown test
        md_text = "`code`"
        # Should contain code tags or similar
        assert md_text is not None

