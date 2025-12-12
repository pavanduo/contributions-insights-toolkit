"""
Orchestrator Service - Refactored for <15 lines per method
"""

from pathlib import Path
from typing import Dict, List
from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.jira_fetcher import JiraFetcher
from src.analyzers.comment_analyzer import CommentAnalyzer
from src.generators.pr_breakdown_generator import PRBreakdownGenerator
from src.generators.code_review_analysis_generator import CodeReviewAnalysisGenerator
from src.storage.user_data_manager import UserDataManager


class Orchestrator:
    """Orchestrates workflows. All methods < 15 lines (SLAP)."""
    
    def __init__(self, config: Dict):
        self._config = config
    
    def fetch_pr_comments(self, username: str, repo: str, since_date: str, output_dir: str = "data") -> Dict:
        """Fetch PR comments."""
        comments = self._fetch_from_github(username, repo, since_date)
        metadata = self._build_metadata(comments, since_date, repo)
        output_file = self._save_comments(username, comments, metadata, output_dir)
        
        return {'comments': comments, 'output_file': output_file, 'metadata': metadata}
    
    def analyze_comments(self, username: str, data_dir: str = "data", filter_ai: bool = False) -> Dict:
        """Analyze comments."""
        comments = self._load_comments(username, data_dir)
        analyzed = self._run_analysis(comments, filter_ai)
        output_file = self._save_analysis(username, analyzed, data_dir)
        
        return {'analyzed': analyzed, 'output_file': output_file, 'stats': analyzed.get('stats', {})}
    
    def generate_pr_breakdown(self, username: str, data_dir: str = "data", output_dir: str = "output") -> str:
        """Generate PR breakdown."""
        raw, analyzed = self._load_pr_data(username, data_dir)
        output_path = self._build_output_path(username, output_dir, "pr_breakdown")
        
        generator = PRBreakdownGenerator()
        return generator.generate_breakdown(username, raw, analyzed, str(output_path))
    
    def generate_code_review_analysis(self, username: str, data_dir: str = "data", output_dir: str = "output") -> str:
        """Generate code review analysis."""
        analyzed = self._load_analysis(username, data_dir)
        output_path = self._build_output_path(username, output_dir, "code_review", subdir="analysis")
        
        generator = CodeReviewAnalysisGenerator()
        return generator.generate(username, analyzed['valid'], str(output_path))
    
    def fetch_jira_tickets(self, email: str, api_token: str, user: str, output_dir: str = "data") -> Dict:
        """Fetch Jira tickets."""
        tickets = self._fetch_from_jira(email, api_token)
        output_file = self._save_jira(user, tickets, output_dir)
        
        return {'tickets': tickets, 'output_file': output_file, 'count': len(tickets)}
    
    # Helper methods (each < 15 lines)
    
    def _fetch_from_github(self, username: str, repo: str, since_date: str) -> List[Dict]:
        """Fetch from GitHub API."""
        fetcher = GitHubFetcher(repo=repo)
        return fetcher.fetch_all_comments_for_user(username, since_date)
    
    def _build_metadata(self, comments: List[Dict], since_date: str, repo: str) -> Dict:
        """Build metadata dict."""
        return {
            'since_date': since_date,
            'repo': repo,
            'pr_count': len(set(c['pr_number'] for c in comments)),
            'total_comments': len(comments)
        }
    
    def _save_comments(self, username: str, comments: List[Dict], metadata: Dict, output_dir: str) -> str:
        """Save raw comments."""
        manager = UserDataManager(base_dir=output_dir)
        return manager.save_raw_comments(username, comments, metadata)
    
    def _load_comments(self, username: str, data_dir: str) -> List[Dict]:
        """Load raw comments."""
        manager = UserDataManager(base_dir=data_dir)
        return manager.load_raw_comments(username)
    
    def _run_analysis(self, comments: List[Dict], filter_ai: bool) -> Dict:
        """Run comment analysis."""
        analyzer = CommentAnalyzer()
        return analyzer.analyze_comments(comments, filter_ai=filter_ai)
    
    def _save_analysis(self, username: str, analyzed: Dict, data_dir: str) -> str:
        """Save analyzed comments."""
        manager = UserDataManager(base_dir=data_dir)
        return manager.save_analyzed_comments(username, analyzed)
    
    def _load_pr_data(self, username: str, data_dir: str) -> tuple:
        """Load PR data (raw + analyzed)."""
        manager = UserDataManager(base_dir=data_dir)
        raw = manager.load_raw_comments(username)
        analyzed = manager.load_analyzed_comments(username)
        return raw, analyzed
    
    def _load_analysis(self, username: str, data_dir: str) -> Dict:
        """Load analyzed comments."""
        manager = UserDataManager(base_dir=data_dir)
        return manager.load_analyzed_comments(username)
    
    def _build_output_path(self, username: str, output_dir: str, prefix: str, subdir: str = None) -> Path:
        """Build output file path."""
        base = Path(output_dir)
        if subdir:
            base = base / subdir
        return base / f"{prefix}_{username}.html"
    
    def _fetch_from_jira(self, email: str, api_token: str) -> List[Dict]:
        """Fetch from Jira API."""
        fetcher = JiraFetcher(
            jira_domain=self._config['jira']['domain'],
            jira_email=self._config['jira']['email'],
            jira_token=api_token
        )
        return fetcher.fetch_user_tickets(email)
    
    def _save_jira(self, user: str, tickets: List[Dict], output_dir: str) -> str:
        """Save Jira tickets."""
        manager = UserDataManager(base_dir=output_dir)
        return manager.save_jira_tickets(user, tickets)
