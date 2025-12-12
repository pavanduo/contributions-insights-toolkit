"""
GitHub Fetcher - Refactored for <15 lines per method
"""

import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Optional


class GitHubFetcher:
    """Fetches GitHub data. All methods < 15 lines (SLAP)."""
    
    def __init__(self, repo: str = "duolingo/duolingo-android"):
        self.repo = repo
    
    def fetch_user_prs(self, github_username: str, since_date: Optional[str] = None, from_pr: Optional[int] = None, to_pr: Optional[int] = None, limit: int = 200) -> List[Dict]:
        """Fetch user's PRs."""
        print(f"🔍 Fetching PRs for @{github_username}...")
        all_prs = self._fetch_all_prs_raw(github_username, limit)
        filtered = self._apply_pr_filters(all_prs, since_date, from_pr, to_pr)
        self._log_pr_count(filtered, since_date, from_pr, to_pr)
        return filtered
    
    def fetch_pr_comments(self, pr_number: int) -> Dict:
        """Fetch all comment types for PR."""
        pr_data = self._fetch_pr_data(pr_number)
        comments = {'reviews': [], 'inline': [], 'general': []}
        
        comments['reviews'] = self._parse_reviews(pr_data.get('reviews', []))
        comments['general'] = self._parse_general_comments(pr_data.get('comments', []))
        comments['inline'] = self._fetch_inline_comments(pr_number)
        
        return comments
    
    def fetch_all_comments_for_user(self, username: str, since_date: str) -> List[Dict]:
        """Fetch all comments for user's PRs."""
        prs = self.fetch_user_prs(username, since_date=since_date)
        all_comments = []
        
        for i, pr in enumerate(prs, 1):
            print(f"  [{i}/{len(prs)}] Fetching comments for PR #{pr['number']}")
            comments = self.fetch_pr_comments(pr['number'])
            all_comments.extend(self._flatten_comments(comments, pr, username))
        
        print(f"✅ Total: {len(all_comments)} comments across {len(prs)} PRs")
        return all_comments
    
    def fetch_pr_commits(self, pr_number: int) -> List[str]:
        """Fetch commit SHAs for a PR."""
        result = subprocess.run(['gh', 'api', f'repos/{self.repo}/pulls/{pr_number}/commits', '--jq', '.[].sha'], capture_output=True, text=True, check=True, timeout=15)
        return [sha.strip() for sha in result.stdout.strip().split('\n') if sha.strip()]
    
    # Helper methods (each < 15 lines)
    
    def _fetch_all_prs_raw(self, username: str, limit: int) -> List[Dict]:
        """Fetch all PRs via gh CLI."""
        result = subprocess.run(['gh', 'pr', 'list', '--author', username, '--state', 'all', '--limit', str(limit), '--json', 'number,title,createdAt,url,state', '--repo', self.repo], capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
    
    def _apply_pr_filters(self, prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> List[Dict]:
        """Filter PRs by date or number range."""
        if from_pr or to_pr:
            return self._filter_by_pr_range(prs, from_pr or 0, to_pr or float('inf'))
        elif since_date:
            return self._filter_by_date(prs, since_date)
        return prs
    
    def _filter_by_pr_range(self, prs: List[Dict], start: int, end: float) -> List[Dict]:
        """Filter PRs by number range."""
        return [pr for pr in prs if start <= pr['number'] <= end]
    
    def _filter_by_date(self, prs: List[Dict], since_date: str) -> List[Dict]:
        """Filter PRs by date."""
        cutoff = datetime.fromisoformat(since_date).replace(tzinfo=timezone.utc)
        return [pr for pr in prs if datetime.fromisoformat(pr['createdAt'].replace('Z', '+00:00')) >= cutoff]
    
    def _log_pr_count(self, prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]):
        """Log PR fetch results."""
        if from_pr or to_pr:
            print(f"✅ Found {len(prs)} PRs in range #{from_pr or 0} to #{to_pr or '∞'}")
        elif since_date:
            print(f"✅ Found {len(prs)} PRs since {since_date}")
        else:
            print(f"✅ Found {len(prs)} PRs (all)")
    
    def _fetch_pr_data(self, pr_number: int) -> Dict:
        """Fetch PR data via gh CLI."""
        result = subprocess.run(['gh', 'pr', 'view', str(pr_number), '--json', 'comments,reviews,author,title,url', '--repo', self.repo], capture_output=True, text=True, check=True, timeout=15)
        return json.loads(result.stdout)
    
    def _parse_reviews(self, reviews: List[Dict]) -> List[Dict]:
        """Parse review comments."""
        return [{'author': r.get('author', {}).get('login', ''), 'body': r.get('body', ''), 'created_at': r.get('submittedAt', ''), 'url': r.get('url', ''), 'type': 'review', 'state': r.get('state', ''), 'is_empty': not r.get('body', '').strip()} for r in reviews]
    
    def _parse_general_comments(self, comments: List[Dict]) -> List[Dict]:
        """Parse general comments."""
        return [{'author': c.get('author', {}).get('login', ''), 'body': c.get('body', ''), 'created_at': c.get('createdAt', ''), 'url': c.get('url', ''), 'type': 'general', 'is_empty': not c.get('body', '').strip()} for c in comments]
    
    def _fetch_inline_comments(self, pr_number: int) -> List[Dict]:
        """Fetch inline comments via API."""
        try:
            result = subprocess.run(['gh', 'api', f'repos/{self.repo}/pulls/{pr_number}/comments'], capture_output=True, text=True, check=True, timeout=15)
            inline_data = json.loads(result.stdout)
            return [self._parse_inline_comment(c) for c in inline_data]
        except:
            return []
    
    def _parse_inline_comment(self, comment: Dict) -> Dict:
        """Parse single inline comment."""
        return {'author': comment.get('user', {}).get('login', ''), 'body': comment.get('body', ''), 'created_at': comment.get('created_at', ''), 'url': comment.get('html_url', ''), 'type': 'inline', 'path': comment.get('path', ''), 'commit_id': comment.get('commit_id', ''), 'original_commit_id': comment.get('original_commit_id', ''), 'is_empty': not comment.get('body', '').strip()}
    
    def _flatten_comments(self, comments: Dict, pr: Dict, author_username: str) -> List[Dict]:
        """Flatten comment dict to list."""
        flattened = []
        for comment_type in ['reviews', 'inline', 'general']:
            for c in comments.get(comment_type, []):
                c_copy = c.copy()
                c_copy.update({'pr_number': pr['number'], 'pr_author': author_username, 'pr_title': pr.get('title', ''), 'pr_url': pr.get('url', '')})
                flattened.append(c_copy)
        return flattened
