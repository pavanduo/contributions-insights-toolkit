"""PR Breakdown Generator - Main orchestrator"""
from pathlib import Path
from typing import Dict, List
from .stats_calculator import StatsCalculator
from .tier_config import get_tier, calculate_acceptability

class PRBreakdownGenerator:
    """Generates PR breakdown HTML dashboard."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
        self.stats_calc = StatsCalculator()
    
    def generate_breakdown(self, username: str, raw_comments: List[Dict], analyzed_data: Dict, output_path: str) -> str:
        """Generate PR breakdown HTML."""
        ai_count = self.stats_calc.count_ai_reviews(raw_comments)
        raw_by_pr, valid_by_pr, ignored_by_pr = self.stats_calc.group_by_pr(raw_comments, analyzed_data)
        all_prs = sorted(set(raw_by_pr.keys()))
        tier_dist = self.stats_calc.calculate_tier_distribution(all_prs, valid_by_pr)
        acceptable, unacceptable = calculate_acceptability(tier_dist)
        
        html = self._generate_html(username, all_prs, raw_comments, analyzed_data, raw_by_pr, valid_by_pr, ignored_by_pr, ai_count, tier_dist, acceptable, unacceptable)
        return self._save(html, output_path)
    
    def _save(self, html: str, output_path: str) -> str:
        """Save HTML to file."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(html)
        return str(output_file)
    
    def _generate_html(self, username, all_prs, raw_comments, analyzed_data, raw_by_pr, valid_by_pr, ignored_by_pr, ai_count, tier_dist, acceptable, unacceptable):
        """Generate HTML - delegates to html_builder."""
        from .html_builder import HTMLBuilder
        builder = HTMLBuilder(self.repo)
        return builder.build(username, all_prs, raw_comments, analyzed_data, raw_by_pr, valid_by_pr, ignored_by_pr, ai_count, tier_dist, acceptable, unacceptable)
