"""
Multi-Engineer Comparison Generator - Refactored to use Jinja2 templates
"""

from pathlib import Path
from src.services.core.template_renderer import TemplateRenderer


class MultiEngineerComparisonGenerator:
    """Generate multi-engineer comparison and ranking. All methods < 15 lines (SLAP)."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
        self.renderer = TemplateRenderer()
    
    def generate_comparison(self, engineers_data: list) -> None:
        """Generate multi-engineer comparison HTML."""
        context = self._prepare_context(engineers_data)
        html = self.renderer.render('engineers/comparison.html', context)
        return self._save_html(html)
    
    def _prepare_context(self, engineers_data: list) -> dict:
        """Prepare template context."""
        return {
            **self._group_by_role(engineers_data),
            **self._calculate_totals(engineers_data)
        }
    
    def _group_by_role(self, engineers: list) -> dict:
        """Group engineers by role."""
        # Get unique roles
        roles = set(e['role'] for e in engineers)
        # Create dynamic grouping
        engineer_groups = {}
        role_titles = {}
        for role in roles:
            key = role.lower().replace(' ', '_').replace('-', '_')
            engineer_groups[key] = [e for e in engineers if e['role'] == role]
            role_titles[key] = role
        return {'engineer_groups': engineer_groups, 'role_titles': role_titles}
    
    def _calculate_totals(self, engineers: list) -> dict:
        """Calculate summary totals. SLAP: filter, sum, build dict."""
        ranked = self._filter_ranked(engineers)
        totals = self._sum_pr_and_comment_counts(ranked)
        return self._build_totals_dict(len(ranked), totals)
    
    def _filter_ranked(self, engineers: list) -> list:
        """Filter engineers with rank."""
        return [e for e in engineers if e['rank'] is not None]
    
    def _sum_pr_and_comment_counts(self, engineers: list) -> tuple:
        """Sum PRs and comments."""
        total_prs = sum(e['prs'] for e in engineers)
        total_valid = sum(e['valid_comments'] for e in engineers)
        return total_prs, total_valid
    
    def _build_totals_dict(self, count: int, totals: tuple) -> dict:
        """Build totals dictionary."""
        total_prs, total_valid = totals
        avg = round(total_valid / total_prs, 2) if total_prs > 0 else 0
        return {
            'total_ranked': count,
            'total_prs': total_prs,
            'total_valid': total_valid,
            'overall_avg': avg
        }
    
    def _save_html(self, html: str) -> str:
        """Save HTML to file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_file = self.output_dir / 'engineer_comparison.html'
        output_file.write_text(html)
        return str(output_file)
