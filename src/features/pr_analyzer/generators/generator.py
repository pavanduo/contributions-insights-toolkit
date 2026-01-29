"""PR Analyzer Generator - Main orchestrator"""
from pathlib import Path
from typing import Dict, List, Any
from src.domain.models.pr_analyzer_request import PRAnalyzerRequest
from src.domain.models.html_builder_context import HTMLBuilderContext
from .stats_calculator import StatsCalculator
from .tier_config import get_tier, calculate_acceptability

class PRAnalyzerGenerator:
    """Generates PR Analyzer HTML dashboard."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
        self.stats_calc = StatsCalculator()
    
    def generate_listing(self, request: PRAnalyzerRequest) -> str:
        """Generate PR analysis. Uncle Bob: request object groups 5 params."""
        stats = self._calculate_all_stats(request.raw_comments, request.analyzed_data, request.pr_list)
        html = self._generate_html(request.username, stats, request.analyzed_data, request.pr_list)
        return self._save(html, request.output_path)
    
    def _calculate_all_stats(
        self,
        raw_comments: List[Dict],
        analyzed_data: Dict,
        pr_list: List[Dict] = None
    ) -> Dict[str, Any]:
        """Calculate all statistics."""
        ai_count = self.stats_calc.count_ai_reviews(raw_comments)
        raw_by_pr, valid_by_pr, ignored_by_pr = self.stats_calc.group_by_pr(raw_comments, analyzed_data)
        
        # Use pr_list if provided (includes PRs with 0 comments), otherwise fall back to PRs with comments
        if pr_list:
            all_prs = sorted([pr['number'] for pr in pr_list])
        else:
            all_prs = sorted(set(raw_by_pr.keys()))
        
        tier_dist = self.stats_calc.calculate_tier_distribution(all_prs, valid_by_pr)
        acceptable, unacceptable = calculate_acceptability(tier_dist)
        return {
            'ai_count': ai_count, 'raw_by_pr': raw_by_pr, 'valid_by_pr': valid_by_pr,
            'ignored_by_pr': ignored_by_pr, 'all_prs': all_prs, 'tier_dist': tier_dist,
            'acceptable': acceptable, 'unacceptable': unacceptable
        }
    
    def _generate_html(
        self,
        username: str,
        stats: Dict[str, Any],
        analyzed_data: Dict,
        pr_list: List[Dict] = None
    ) -> str:
        """Generate HTML. Uncle Bob: context object groups 12 params."""
        from .html_builder import HTMLBuilder
        context = HTMLBuilderContext(
            username=username, analyzed_data=analyzed_data, all_prs=stats['all_prs'],
            raw_comments=[], raw_by_pr=stats['raw_by_pr'], valid_by_pr=stats['valid_by_pr'],
            ignored_by_pr=stats['ignored_by_pr'], ai_count=stats['ai_count'],
            tier_dist=stats['tier_dist'], acceptable=stats['acceptable'],
            unacceptable=stats['unacceptable'], pr_list=pr_list
        )
        builder = HTMLBuilder(self.repo)
        return builder.build(context)
    
    def _save(self, html: str, output_path: str) -> str:
        """Save HTML to file."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(html)
        return str(output_file)
