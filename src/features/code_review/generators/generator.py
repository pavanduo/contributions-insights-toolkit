"""Code Review Analysis Generator (≤100 lines)."""
from pathlib import Path
from typing import Any, List, Dict
from src.domain.models.review_generation_request import ReviewGenerationRequest
from .comment_categorizer import CommentCategorizer
from .data_preparer import prepare_categories_for_template

class CodeReviewAnalysisGenerator:
    """Generates code review analysis from comments."""
    
    def __init__(self):
        self.categorizer = CommentCategorizer()
    
    def generate_analysis(self, username, cleaned_comments, output_dir) -> Any:
        """Generate comprehensive code review analysis."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        categorized, stats = self.categorizer.categorize_all(cleaned_comments)
        request = ReviewGenerationRequest(username, categorized, stats, len(cleaned_comments), str(output_path))
        return self._generate_and_save_html(request)
    
    def _generate_and_save_html(self, request) -> Any:
        """Generate and save HTML."""
        html = self._generate_html(request)
        index_file = Path(request.output_path) / 'code_review_analysis.html'
        index_file.write_text(html, encoding='utf-8')
        return str(index_file)
    
    def _build_template_data(self, request, categories) -> Any:
        """Build template data dictionary."""
        import json
        return {'username': request.username, 'total_comments': request.total_comments, 'categories': categories, 'categories_json': json.dumps(categories)}

    def _generate_html(self, request) -> Any:
        """Generate HTML using Jinja2 template."""
        from src.services.core.template_renderer import TemplateRenderer
        categories = prepare_categories_for_template(request.categorized, request.category_stats)
        template_data = self._build_template_data(request, categories)
        return TemplateRenderer().render('code_review/analysis.html', template_data)
