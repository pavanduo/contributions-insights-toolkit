"""
Template Renderer Service

Provides HTML template rendering using Jinja2.
Separates presentation (HTML templates) from business logic (Python code).
"""

from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from typing import Dict, Any


class TemplateRenderer:
    """
    Renders HTML using Jinja2 templates.
    
    This service enables clean separation of concerns by:
    - Keeping HTML in template files (presentation layer)
    - Keeping data preparation in Python (business logic)
    - Enabling template reuse through inheritance and includes
    
    Example:
        renderer = TemplateRenderer()
        html = renderer.render('pr/breakdown.html', {'stats': stats_data})
    """
    
    def __init__(self, template_dir: str = "src/templates"):
        """
        Initialize the template renderer.
        
        Args:
            template_dir: Path to directory containing templates
        """
        # Convert to absolute path for reliability
        self._template_dir = Path(template_dir)
        if not self._template_dir.is_absolute():
            self._template_dir = Path.cwd() / template_dir
        
        # Initialize Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(self._template_dir)),
            autoescape=True,  # Prevent XSS by escaping HTML
            trim_blocks=True,  # Remove first newline after template tag
            lstrip_blocks=True,  # Remove leading spaces/tabs before blocks
        )
        
        # Add custom filters if needed
        self._register_filters()
    
    def render(self, template_name: str, data: Dict[str, Any]) -> str:
        """
        Render a template with the provided data.
        
        Args:
            template_name: Name of template file (e.g., 'pr/breakdown.html')
            data: Dictionary of variables to pass to template
            
        Returns:
            Rendered HTML string
            
        Raises:
            jinja2.TemplateNotFound: If template file doesn't exist
            jinja2.TemplateSyntaxError: If template has syntax errors
        """
        template = self.env.get_template(template_name)
        return template.render(data)
    
    def _register_filters(self):
        """Register custom Jinja2 filters for common transformations."""
        # Example: Format numbers with commas
        self.env.filters['format_number'] = lambda x: f"{x:,}" if isinstance(x, (int, float)) else x
        
        # Example: Format percentage
        self.env.filters['format_percent'] = lambda x: f"{x:.1f}%" if isinstance(x, (int, float)) else x
        
        # Add more filters as needed

