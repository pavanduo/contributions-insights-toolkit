"""Template renderer using Jinja2."""
from pathlib import Path
from typing import Any, Dict
from jinja2 import Environment, FileSystemLoader, select_autoescape


class TemplateRenderer:
    """Renders Jinja2 templates for HTML generation."""

    def __init__(self, template_dir: str = None) -> None:
        """Initialize with template directory."""
        self.template_dir = template_dir or self._default_template_dir()
        self.env = self._create_environment()

    def _default_template_dir(self) -> str:
        """Get default template directory path."""
        return str(Path(__file__).parent.parent.parent / 'infrastructure' / 'templates')

    def _create_environment(self) -> Environment:
        """Create Jinja2 environment."""
        return Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )

    def render(self, template_name: str, data: Dict[str, Any]) -> str:
        """Render template with data."""
        template = self.env.get_template(template_name)
        return template.render(**data)

    def render_string(self, template_str: str, data: Dict[str, Any]) -> str:
        """Render template string with data."""
        template = self.env.from_string(template_str)
        return template.render(**data)
