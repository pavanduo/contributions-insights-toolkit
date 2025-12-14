"""PR Breakdown Generator - Main orchestrator"""
from pathlib import Path
from typing import Dict, List, Any
from .stats_calculator import StatsCalculator
from .tier_config import get_tier, calculate_acceptability

class PRBreakdownGenerator:
    """Generates PR breakdown HTML dashboard."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
        self.stats_calc = StatsCalculator()
    
    def generate_breakdown(self, username: str, raw_comments: List[Dict], analyzed_data: Dict, output_path: str) -> str:
        """Generate PR breakdown HTML. SLAP: calc stats, generate, save."""
        stats = self._calculate_all_stats(raw_comments, analyzed_data)
        html = self._generate_html(username, stats, analyzed_data)
        return self._save(html, output_path)
    
    def _calculate_all_stats(self, raw_comments: List[Dict], analyzed_data: Dict) -> Dict[str, Any]:
        """Calculate all statistics."""
        ai_count = self.stats_calc.count_ai_reviews(raw_comments)
        raw_by_pr, valid_by_pr, ignored_by_pr = self.stats_calc.group_by_pr(raw_comments, analyzed_data)
        all_prs = sorted(set(raw_by_pr.keys()))
        tier_dist = self.stats_calc.calculate_tier_distribution(all_prs, valid_by_pr)
        acceptable, unacceptable = calculate_acceptability(tier_dist)
        return {
            'ai_count': ai_count, 'raw_by_pr': raw_by_pr, 'valid_by_pr': valid_by_pr,
            'ignored_by_pr': ignored_by_pr, 'all_prs': all_prs, 'tier_dist': tier_dist,
            'acceptable': acceptable, 'unacceptable': unacceptable
        }
    
    def _generate_html(self, username: str, stats: Dict[str, Any], analyzed_data: Dict) -> str:
        """Generate HTML using HTMLBuilder."""
        from .html_builder import HTMLBuilder
        builder = HTMLBuilder(self.repo)
        return builder.build(
            username, stats['all_prs'], [], analyzed_data, stats['raw_by_pr'],
            stats['valid_by_pr'], stats['ignored_by_pr'], stats['ai_count'],
            stats['tier_dist'], stats['acceptable'], stats['unacceptable']
        )
    
    def _save(self, html: str, output_path: str) -> str:
        """Save HTML to file."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(html)
        return str(output_file)
