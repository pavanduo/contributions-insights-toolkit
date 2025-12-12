"""
Orchestrator Service

Coordinates workflows between fetchers, analyzers, and generators.
Implements the business logic for data pipeline operations.
"""

from pathlib import Path
from typing import Dict, List, Optional
import json

from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.jira_fetcher import JiraFetcher
from src.analyzers.comment_analyzer import CommentAnalyzer
from src.generators.pr_breakdown_generator import PRBreakdownGenerator
from src.generators.code_review_analysis_generator import CodeReviewAnalysisGenerator
from src.storage.user_data_manager import UserDataManager


class Orchestrator:
    """
    Orchestrates end-to-end workflows for PR analysis.
    
    Separates business logic from CLI concerns (SRP).
    """
    
    def __init__(self, config: Dict):
        """Initialize with configuration."""
        self._config = config
    
    def fetch_pr_comments(
        self,
        username: str,
        repo: str,
        since_date: str,
        output_dir: str = "data"
    ) -> Dict:
        """
        Fetch PR comments for a user.
        
        Returns:
            Dict with 'comments', 'output_file', 'metadata'
        """
        fetcher = GitHubFetcher(repo=repo)
        comments = fetcher.fetch_all_comments_for_user(username, since_date)
        
        manager = UserDataManager(base_dir=output_dir)
        
        metadata = {
            'since_date': since_date,
            'repo': repo,
            'pr_count': len(set(c['pr_number'] for c in comments)),
            'total_comments': len(comments)
        }
        
        output_file = manager.save_raw_comments(
            username=username,
            comments=comments,
            metadata=metadata
        )
        
        return {
            'comments': comments,
            'output_file': output_file,
            'metadata': metadata
        }
    
    def analyze_comments(
        self,
        username: str,
        data_dir: str = "data",
        filter_ai: bool = False
    ) -> Dict:
        """
        Analyze PR comments with filtering.
        
        Returns:
            Dict with 'analyzed', 'output_file', 'stats'
        """
        manager = UserDataManager(base_dir=data_dir)
        comments = manager.load_raw_comments(username)
        
        analyzer = CommentAnalyzer()
        analyzed = analyzer.analyze_comments(comments, filter_ai=filter_ai)
        
        output_file = manager.save_analyzed_comments(username, analyzed)
        
        return {
            'analyzed': analyzed,
            'output_file': output_file,
            'stats': analyzed.get('stats', {})
        }
    
    def generate_pr_breakdown(
        self,
        username: str,
        data_dir: str = "data",
        output_dir: str = "output"
    ) -> str:
        """Generate PR breakdown HTML."""
        manager = UserDataManager(base_dir=data_dir)
        
        raw_comments = manager.load_raw_comments(username)
        analyzed_data = manager.load_analyzed_comments(username)
        
        generator = PRBreakdownGenerator()
        output_path = Path(output_dir) / f"pr_breakdown_{username}.html"
        
        return generator.generate_breakdown(
            username=username,
            raw_comments=raw_comments,
            analyzed_data=analyzed_data,
            output_path=str(output_path)
        )
    
    def generate_code_review_analysis(
        self,
        username: str,
        data_dir: str = "data",
        output_dir: str = "output"
    ) -> str:
        """Generate code review analysis HTML."""
        manager = UserDataManager(base_dir=data_dir)
        
        analyzed_comments = manager.load_analyzed_comments(username)
        
        generator = CodeReviewAnalysisGenerator()
        output_path = Path(output_dir) / "analysis" / f"{username}_code_review_analysis.html"
        
        return generator.generate(
            username=username,
            comments=analyzed_comments['valid'],
            output_path=str(output_path)
        )
    
    def fetch_jira_tickets(
        self,
        email: str,
        api_token: str,
        user: str,
        output_dir: str = "data"
    ) -> Dict:
        """
        Fetch Jira tickets for a user.
        
        Returns:
            Dict with 'tickets', 'output_file', 'count'
        """
        jira_domain = self._config['jira']['domain']
        jira_email = self._config['jira']['email']
        
        fetcher = JiraFetcher(
            jira_domain=jira_domain,
            jira_email=jira_email,
            jira_token=api_token
        )
        
        tickets = fetcher.fetch_user_tickets(email)
        
        manager = UserDataManager(base_dir=output_dir)
        output_file = manager.save_jira_tickets(user, tickets)
        
        return {
            'tickets': tickets,
            'output_file': output_file,
            'count': len(tickets)
        }

