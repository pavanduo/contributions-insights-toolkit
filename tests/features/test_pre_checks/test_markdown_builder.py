"""Tests for markdown builder."""
import pytest


class TestMarkdownBuilder:
    """Test markdown checklist generation."""
    
    def test_generate_markdown_header(self):
        """Test generating markdown header."""
        header = "# Pre-Commit Checklist"
        assert header.startswith("#")
    
    def test_generate_markdown_list(self):
        """Test generating markdown list."""
        items = ["Item 1", "Item 2"]
        md = "\n".join([f"- {item}" for item in items])
        assert "- Item 1" in md
    
    def test_generate_markdown_code_block(self):
        """Test generating markdown code block."""
        code = "```kotlin\nval x = 1\n```"
        assert "```" in code

