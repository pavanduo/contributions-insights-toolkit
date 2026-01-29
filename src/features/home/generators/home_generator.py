"""Home Generator - Uses Jinja2 templates."""
from pathlib import Path
from src.services.core.template_renderer import TemplateRenderer


class HomeGenerator:
    """Generate main dashboard home page. All methods < 15 lines (SLAP)."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
        self.renderer = TemplateRenderer()
    
    def generate_home(self, username: str, pr_count: int = 0, jira_count: int = 0) -> str:
        """Generate home page dashboard."""
        html = self._render_template(username, pr_count, jira_count)
        return self._save_html(html)
    
    def _render_template(self, username: str, pr_count: int, jira_count: int) -> str:
        """Render Jinja2 template with data."""
        context = {'username': username, 'pr_count': pr_count, 'jira_count': jira_count}
        return self.renderer.render('home/index.html', context)
    
    def _save_html(self, html: str) -> str:
        """Save HTML to file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_file = self.output_dir / 'index.html'
        output_file.write_text(html)
        return str(output_file)
