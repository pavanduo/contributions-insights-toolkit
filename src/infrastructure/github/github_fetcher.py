"""GitHub Fetcher - Refactored for <15 lines per method"""
import json
import os
import subprocess
from datetime import datetime, timezone
from typing import Any, List, Dict, Optional
from src.domain.models.fetch_options import FetchOptions
from src.infrastructure.github.pr_parser import parse_reviews, parse_inline_comments, parse_general_comments
from src.infrastructure.github.pr_filters import filter_prs, build_pr_count_message

# TLS fix for corporate networks / VPNs
_GH_ENV = {**os.environ, 'GIT_SSL_NO_VERIFY': '1'}

class GitHubFetcher:
    """Fetches GitHub data. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, repo: str):
        """Initialize with repository (required)."""
        if not repo or '/' not in repo:
            raise ValueError("Repository must be in format 'owner/repo'")
        self.repo = repo
    
    def fetch_user_prs(self, github_username: str, options: FetchOptions = None) -> List[Dict]:
        """Fetch user's PRs. Uncle Bob: options object groups 4 params → 1."""
        opts = options or FetchOptions()
        print(f"🔍 Fetching PRs for @{github_username}...")
        all_prs = self._fetch_all_prs_raw(github_username, opts.limit)
        return self._filter_and_log(all_prs, opts)
    
    def fetch_pr_comments(self, pr_number: int) -> Dict:
        """Fetch all comment types. SLAP: fetch, parse, return."""
        pr_data = self._fetch_pr_data(pr_number)
        return self._parse_all_comments(pr_data)
    
    def _run_pr_diff_command(self, pr_number) -> Any:
        """Run gh pr diff command."""
        return subprocess.run(['gh', 'pr', 'diff', str(pr_number), '--repo', self.repo], capture_output=True, text=True, env=_GH_ENV)

    def fetch_pr_files(self, pr_number) -> Any:
        """Fetch PR file diffs. Returns dict of {file_path: diff_content}."""
        from .diff_parser_utils import parse_unified_diff
        result = self._run_pr_diff_command(pr_number)
        return parse_unified_diff(result.stdout) if result.stdout else {}
    
    def _filter_and_log(self, all_prs: List[Dict], options) -> List[Dict]:
        """Filter PRs and log results. Uncle Bob: options object."""
        filtered = filter_prs(all_prs, options)
        print(build_pr_count_message(len(filtered), options))
        return filtered
    
    def _parse_all_comments(self, pr_data: Dict) -> Dict:
        """Parse all comment types from PR data."""
        return {
            'reviews': parse_reviews(pr_data.get('reviews', {}).get('nodes', [])),
            'inline': parse_inline_comments(pr_data.get('reviewThreads', {}).get('nodes', [])),
            'general': parse_general_comments(pr_data.get('comments', {}).get('nodes', []))
        }
    
    def _fetch_all_prs_raw(self, github_username: str, limit: int) -> List[Dict]:
        """Fetch PRs using gh CLI."""
        command = self._build_gh_command(github_username, limit)
        result = subprocess.run(command, shell=True, capture_output=True, text=True, env=_GH_ENV)
        return json.loads(result.stdout) if result.stdout else []
    
    def _build_gh_command(self, github_username: str, limit: int) -> str:
        """Build gh CLI command."""
        fields = 'number,title,author,createdAt,mergedAt,url'
        return (
            f'gh pr list --repo {self.repo} '
            f'--author {github_username} --limit {limit} '
            f'--state all --json {fields}'
        )
    
    def _fetch_pr_data(self, pr_number: int) -> Dict:
        """Fetch PR data including comments."""
        from .graphql_builder import build_pr_graphql_query
        query = build_pr_graphql_query(self.repo, pr_number)
        result = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={query}'], capture_output=True, text=True, env=_GH_ENV)
        data = json.loads(result.stdout)
        return data['data']['repository']['pullRequest']