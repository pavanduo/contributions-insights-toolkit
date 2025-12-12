"""Orchestrator - All methods ≤ 15 lines"""
from pathlib import Path
from typing import Optional
from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.jira_fetcher import JiraFetcher
from src.analyzers.comment_analyzer import CommentAnalyzer
from src.generators.pr_breakdown import PRBreakdownGenerator
from src.generators.code_review import CodeReviewAnalysisGenerator
from src.generators.comparison import ComparisonGenerator
from src.generators.home_generator import HomeGenerator
from src.storage.user_data_manager import UserDataManager

class Orchestrator:
    """Orchestrates workflow."""
    
    def __init__(self, repo: str, data_dir: str = 'data', output_dir: str = 'output'):
        """Initialize with repository (required)."""
        self.repo = repo
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.data_manager = UserDataManager(data_dir)
        self.fetcher = GitHubFetcher(repo)
        self.analyzer = CommentAnalyzer()
        self.pr_gen = PRBreakdownGenerator(repo)
        self.review_gen = CodeReviewAnalysisGenerator()
        self.comparison_gen = ComparisonGenerator(data_dir)
        self.home_gen = HomeGenerator(output_dir)
    
    def run_pr_analysis(self, username: str, start_date: Optional[str] = None, end_date: Optional[str] = None):
        """Run PR analysis workflow - refactored."""
        prs = self.fetcher.fetch_prs(username, start_date, end_date)
        raw_comments = self._fetch_all_comments(prs)
        self._save_and_analyze(username, raw_comments, len(prs))
        self._generate_reports(username, raw_comments)
        return {"success": True, "prs": len(prs), "comments": len(raw_comments)}
    
    def _fetch_all_comments(self, prs):
        """Fetch comments for all PRs."""
        raw_comments = []
        for pr in prs:
            comments = self.fetcher.fetch_comments(pr.number)
            raw_comments.extend([{'pr_number': pr.number, **c} for c in comments])
        return raw_comments
    
    def _save_and_analyze(self, username, raw_comments, pr_count):
        """Save raw data and analyze."""
        self.data_manager.save_raw_comments(username, raw_comments)
        analyzed = self.analyzer.analyze_comments(raw_comments, pr_count)
        self.data_manager.save_analyzed_comments(username, analyzed)
        return analyzed
    
    def _generate_reports(self, username, raw_comments):
        """Generate all reports."""
        analyzed = self.data_manager.load_analyzed_comments(username)
        pr_breakdown_path = f"{self.output_dir}/dashboards/pr_breakdown_{username}.html"
        self.pr_gen.generate_breakdown(username, raw_comments, analyzed, pr_breakdown_path)
