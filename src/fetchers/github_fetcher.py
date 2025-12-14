"""GitHub Fetcher - Refactored for <15 lines per method"""
import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Optional
from src.domain.models.fetch_options import FetchOptions
from src.fetchers.pr_parser import parse_reviews, parse_inline_comments, parse_general_comments
from src.fetchers.pr_filters import filter_prs, build_pr_count_message

class GitHubFetcher:
    """Fetches GitHub data. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, repo: str):
        """Initialize with repository (required)."""
        if not repo or '/' not in repo:
            raise ValueError("Repository must be in format 'owner/repo'")
        self.repo = repo
    
    def fetch_user_prs(self, github_username: str, options: FetchOptions = None) -> List[Dict]:
        """Fetch user's PRs. Uncle Bob: options object groups related params."""
        opts = options or FetchOptions()
        print(f"🔍 Fetching PRs for @{github_username}...")
        all_prs = self._fetch_all_prs_raw(github_username, opts.limit)
        return self._filter_and_log(all_prs, opts.since_date, opts.from_pr, opts.to_pr)
    
    def fetch_pr_comments(self, pr_number: int) -> Dict:
        """Fetch all comment types. SLAP: fetch, parse, return."""
        pr_data = self._fetch_pr_data(pr_number)
        return self._parse_all_comments(pr_data)
    
    def _filter_and_log(self, all_prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> List[Dict]:
        """Filter PRs and log results."""
        filtered = filter_prs(all_prs, since_date, from_pr, to_pr)
        print(build_pr_count_message(len(filtered), since_date, from_pr, to_pr))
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
