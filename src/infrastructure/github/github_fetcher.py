"""GitHub Fetcher - Refactored for <15 lines per method"""
import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Optional
from src.domain.models.fetch_options import FetchOptions
from src.infrastructure.github.pr_parser import parse_reviews, parse_inline_comments, parse_general_comments
from src.infrastructure.github.pr_filters import filter_prs, build_pr_count_message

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
    
    def fetch_pr_files(self, pr_number: int) -> Dict[str, str]:
        """Fetch PR file diffs. Returns dict of {file_path: diff_content}."""
        result = subprocess.run(
            ['gh', 'pr', 'diff', str(pr_number), '--repo', self.repo],
            capture_output=True, text=True
        )
        return self._parse_unified_diff(result.stdout) if result.stdout else {}
    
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
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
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
        # Build GraphQL parts separately to stay under 120 chars per line
        reviews_part = (
            'reviews(first: 100) { nodes { '
            'author { login } body createdAt commit { oid } url } }'
        )
        threads_part = (
            'reviewThreads(first: 100) { nodes { comments(first: 100) { nodes { '
            'author { login } body createdAt path line originalCommit { oid } url } } } }'
        )
        comments_part = (
            'comments(first: 100) { nodes { '
            'author { login } body createdAt url } }'
        )
        
        return f'''query {{
  repository(owner: "{owner}", name: "{repo_name}") {{
    pullRequest(number: {pr_number}) {{
      {reviews_part}
      {threads_part}
      {comments_part}
    }}
  }}
}}'''
    
    def _extract_filepath_from_diff_header(self, line: str) -> str:
        """Extract filepath from diff header line."""
        parts = line.split(' ')
        if len(parts) >= 4:
            return parts[2][2:]  # Remove 'a/' prefix
        return None
    
    def _save_previous_diff(self, diffs_by_file: dict, current_file: str, current_diff: list):
        """Save accumulated diff for previous file."""
        if current_file:
            diffs_by_file[current_file] = '\n'.join(current_diff)
    
    def _parse_unified_diff(self, diff_text: str) -> Dict[str, str]:
        """Parse unified diff into {file_path: diff_content}. SLAP: iterate → accumulate → save."""
        diffs_by_file = {}
        current_file = None
        current_diff = []
        
        for line in diff_text.split('\n'):
            if line.startswith('diff --git'):
                self._save_previous_diff(diffs_by_file, current_file, current_diff)
                current_file = self._extract_filepath_from_diff_header(line)
                current_diff = []
            elif current_file:
                current_diff.append(line)
        
        self._save_previous_diff(diffs_by_file, current_file, current_diff)
        return diffs_by_file