"""GitHub Fetcher - Refactored for <15 lines per method"""
import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Optional
from src.fetchers.pr_parser import parse_reviews, parse_inline_comments, parse_general_comments

class GitHubFetcher:
    """Fetches GitHub data. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, repo: str):
        """Initialize with repository (required)."""
        if not repo or '/' not in repo:
            raise ValueError("Repository must be in format 'owner/repo'")
        self.repo = repo
    
    def fetch_user_prs(self, github_username: str, since_date: Optional[str] = None, from_pr: Optional[int] = None, to_pr: Optional[int] = None, limit: int = 200) -> List[Dict]:
        """Fetch user's PRs. SLAP: log, fetch, filter, return."""
        self._log_fetch_start(github_username)
        all_prs = self._fetch_all_prs_raw(github_username, limit)
        return self._filter_and_log(all_prs, since_date, from_pr, to_pr)
    
    def fetch_pr_comments(self, pr_number: int) -> Dict:
        """Fetch all comment types. SLAP: fetch, parse, return."""
        pr_data = self._fetch_pr_data(pr_number)
        return self._parse_all_comments(pr_data)
    
    def _log_fetch_start(self, github_username: str) -> None:
        """Log fetch start."""
        print(f"🔍 Fetching PRs for @{github_username}...")
    
    def _filter_and_log(self, all_prs, since_date, from_pr, to_pr):
        """Filter PRs and log results."""
        filtered = self._apply_pr_filters(all_prs, since_date, from_pr, to_pr)
        self._log_pr_count(filtered, since_date, from_pr, to_pr)
        return filtered
    
    def _parse_all_comments(self, pr_data: Dict) -> Dict:
        """Parse all comment types from PR data."""
        return {
            'reviews': parse_reviews(pr_data.get('reviews', [])),
            'inline': parse_inline_comments(pr_data.get('reviewThreads', {}).get('nodes', [])),
            'general': parse_general_comments(pr_data.get('comments', {}).get('nodes', []))
        }
    
    def _fetch_all_prs_raw(self, github_username: str, limit: int) -> List[Dict]:
        """Fetch PRs using gh CLI."""
        command = self._build_gh_command(github_username, limit)
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return json.loads(result.stdout) if result.stdout else []
    
    def _build_gh_command(self, github_username: str, limit: int) -> str:
        """Build gh CLI command."""
        return f'gh pr list --repo {self.repo} --author {github_username} --limit {limit} --state all --json number,title,author,createdAt,mergedAt,url'
    
    def _apply_pr_filters(self, prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> List[Dict]:
        """Apply PR filters."""
        if since_date:
            prs = [pr for pr in prs if pr['createdAt'] >= since_date]
        if from_pr:
            prs = [pr for pr in prs if pr['number'] >= from_pr]
        if to_pr:
            prs = [pr for pr in prs if pr['number'] <= to_pr]
        return sorted(prs, key=lambda pr: pr['number'])
    
    def _log_pr_count(self, prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> None:
        """Log PR count with filters."""
        print(f"📊 Found {len(prs)} PRs", end="")
        if since_date:
            print(f" since {since_date}", end="")
        if from_pr or to_pr:
            print(f" (PR range: {from_pr or 'start'}-{to_pr or 'end'})", end="")
        print()
    
    def _fetch_pr_data(self, pr_number: int) -> Dict:
        """Fetch PR data including comments."""
        query = self._build_graphql_query(pr_number)
        result = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={query}'], capture_output=True, text=True)
        data = json.loads(result.stdout)
        return data['data']['repository']['pullRequest']
    
    def _build_graphql_query(self, pr_number: int) -> str:
        """Build GraphQL query for PR. SLAP: split repo, build query."""
        owner, repo_name = self.repo.split('/')
        return self._create_query_string(owner, repo_name, pr_number)
    
    def _create_query_string(self, owner: str, repo_name: str, pr_number: int) -> str:
        """Create GraphQL query string."""
        return f'''query {{
  repository(owner: "{owner}", name: "{repo_name}") {{
    pullRequest(number: {pr_number}) {{
      reviews(first: 100) {{ nodes {{ author {{ login }} body createdAt commit {{ oid }} }} }}
      reviewThreads(first: 100) {{ nodes {{ comments(first: 100) {{ nodes {{ author {{ login }} body createdAt path line originalCommit {{ oid }} }} }} }} }}
      comments(first: 100) {{ nodes {{ author {{ login }} body createdAt }} }}
    }}
  }}
}}'''
