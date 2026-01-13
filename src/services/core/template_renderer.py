"""
Template Renderer - Refactored for <15 lines per method
"""

from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from typing import Dict, Any


class TemplateRenderer:
    """Renders HTML using Jinja2. All methods < 15 lines (SLAP)."""
    
    def __init__(self, template_dir: str = "src/templates"):
        """Initialize renderer."""
        self._template_dir = self._resolve_template_dir(template_dir)
        self.env = self._create_environment()
        self._register_filters()
    
    def render(self, template_name: str, data: Dict[str, Any]) -> str:
        """Render template with data."""
        template = self.env.get_template(template_name)
        return template.render(data)
    
    # Helper methods (each < 15 lines)
    
    def _resolve_template_dir(self, template_dir: str) -> Path:
        """Resolve template directory to absolute path."""
        path = Path(template_dir)
        return path if path.is_absolute() else Path.cwd() / template_dir
    
    def _create_environment(self) -> Environment:
        """Create Jinja2 environment with settings."""
        return Environment(
            loader=FileSystemLoader(str(self._template_dir)),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True
        )
    
    def _register_filters(self) -> None:
        """Register custom Jinja2 filters."""
        self.env.filters['format_number'] = lambda num: f"{num:,}" if isinstance(num, (int, float)) else num
        self.env.filters['format_percent'] = lambda num: f"{num:.1f}%" if isinstance(num, (int, float)) else num
