"""HTML Generator - Refactored to use comment_browser module"""
from pathlib import Path
from typing import List, Dict
from .comment_browser import CommentBrowserGenerator

class HTMLGenerator:
    """Generates HTML dashboards. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
        self.comment_browser_gen = CommentBrowserGenerator()
    
    def generate_comment_browser(self, username: str, comments: List[Dict], output_filename: str = None) -> str:
        """Generate comment browser. SLAP: determine path, generate."""
        output_path = self._determine_output_path(username, output_filename)
        return self.comment_browser_gen.generate(username, comments, str(output_path))
    
    # Private helper
    
    def _determine_output_path(self, username: str, output_filename: str = None) -> Path:
        """Determine output file path."""
        filename = output_filename or f"{username}_comments.html"
        return self.output_dir / filename
