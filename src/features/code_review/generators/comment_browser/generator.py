"""Comment Browser Generator - All methods ≤ 15 lines"""
from pathlib import Path
from typing import List, Dict

class CommentBrowserGenerator:
    """Generates comment browser HTML."""
    
    def generate(self, username: str, comments: List[Dict], output_path: str) -> str:
        """Generate comment browser."""
        html = self._build_html(username, comments)
        return self._save_html(html, output_path)
    
    def _build_html(self, username: str, comments: List[Dict]) -> str:
        """Build complete HTML."""
        from .html_builder import build_comment_browser_html
        return build_comment_browser_html(username, comments)
    
    def _save_html(self, html: str, output_path: str) -> str:
        """Save HTML to file."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html)
        return str(path)
