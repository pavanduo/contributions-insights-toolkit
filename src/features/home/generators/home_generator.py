"""Home Generator - Simple HTML generation."""
from pathlib import Path


class HomeGenerator:
    """Generate main dashboard home page. All methods < 15 lines (SLAP)."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
    
    def generate_home(self, username: str, pr_count: int = 0, jira_count: int = 0) -> str:
        """Generate home page dashboard."""
        html = self._build_html(username, pr_count, jira_count)
        return self._save_html(html)
    
    def _build_html(self, username: str, pr_count: int, jira_count: int) -> str:
        """Build simple HTML."""
        return f"""<!DOCTYPE html>
<html><head><title>{username} Dashboard</title></head>
<body><h1>{username}</h1><p>PRs: {pr_count}, Jira: {jira_count}</p></body>
</html>"""
    
    def _save_html(self, html: str) -> str:
        """Save HTML to file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_file = self.output_dir / 'index.html'
        output_file.write_text(html)
        return str(output_file)
