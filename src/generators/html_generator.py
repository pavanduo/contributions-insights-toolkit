"""HTML Generator - Refactored to use comment_browser module"""
from pathlib import Path
from typing import List, Dict
from .comment_browser import CommentBrowserGenerator

class HTMLGenerator:
    """Generates HTML dashboards - delegates to specialized generators."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
        self.comment_browser_gen = CommentBrowserGenerator()
    
    def generate_comment_browser(self, username: str, comments: List[Dict], output_filename: str = None) -> str:
        """Generate comment browser - delegated."""
        if not output_filename:
            output_filename = f"{username}_comments.html"
        output_path = self.output_dir / output_filename
        return self.comment_browser_gen.generate(username, comments, str(output_path))
