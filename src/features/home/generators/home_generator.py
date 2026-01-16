"""
Home Generator - Refactored to use Jinja2 templates
"""

from pathlib import Path
from src.services.core.template_renderer import TemplateRenderer


class HomeGenerator:
    """Generate main dashboard home page. All methods < 15 lines (SLAP)."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
        self.renderer = TemplateRenderer()
    
    def generate_home(self, username: str, pr_count: int = 0, jira_count: int = 0) -> None:
        """Generate home page dashboard."""
        context = {'username': username, 'pr_count': pr_count, 'jira_count': jira_count}
        html = self.renderer.render('home/index.html', context)
        return self._save_html(html)
    
    def _save_html(self, html: str) -> str:
        """Save HTML to file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_file = self.output_dir / 'index.html'
        output_file.write_text(html)
        return str(output_file)
