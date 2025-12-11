"""
GitHub data fetcher for PR analysis toolkit.
Fetches PRs and comments from GitHub repository.
"""

import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Optional


class GitHubFetcher:
    """Fetches PR and comment data from GitHub using gh CLI."""
    
    def __init__(self, repo: str = "duolingo/duolingo-android"):
        self.repo = repo
        
    def fetch_user_prs(
        self, 
        github_username: str, 
        since_date: Optional[str] = None,
        from_pr: Optional[int] = None,
        to_pr: Optional[int] = None,
        limit: int = 200
    ) -> List[Dict]:
        """
        Fetch PRs authored by a specific user.
        
        Supports three modes:
        1. By date: since_date='2025-06-09'
        2. By PR range: from_pr=32191, to_pr=36452
        3. All PRs: no filters (fetches all up to limit)
        
        Args:
            github_username: GitHub username (e.g., 'pavanduo')
            since_date: Optional ISO date string (e.g., '2025-06-09')
            from_pr: Optional starting PR number
            to_pr: Optional ending PR number
            limit: Maximum number of PRs to fetch
            
        Returns:
            List of PR dictionaries with number, title, createdAt, url, state
        """
        print(f"🔍 Fetching PRs for @{github_username}...")
        
        result = subprocess.run(
            [
                'gh', 'pr', 'list',
                '--author', github_username,
                '--state', 'all',
                '--limit', str(limit),
                '--json', 'number,title,createdAt,url,state',
                '--repo', self.repo
            ],
            capture_output=True,
            text=True,
            check=True
        )
        
        all_prs = json.loads(result.stdout)
        filtered_prs = []
        
        # Apply filters based on mode
        if from_pr or to_pr:
            # Filter by PR number range
            start = from_pr or 0
            end = to_pr or float('inf')
            
            for pr in all_prs:
                if start <= pr['number'] <= end:
                    filtered_prs.append(pr)
            
            print(f"✅ Found {len(filtered_prs)} PRs in range #{start} to #{end}")
            
        elif since_date:
            # Filter by date
            cutoff_date = datetime.fromisoformat(since_date).replace(tzinfo=timezone.utc)
            
            for pr in all_prs:
                created_at = datetime.fromisoformat(pr['createdAt'].replace('Z', '+00:00'))
                if created_at >= cutoff_date:
                    filtered_prs.append(pr)
            
            print(f"✅ Found {len(filtered_prs)} PRs since {since_date}")
            
        else:
            # No filter - return all
            filtered_prs = all_prs
            print(f"✅ Found {len(filtered_prs)} PRs (all)")
        
        return filtered_prs
    
    def fetch_pr_comments(self, pr_number: int) -> Dict:
        """
        Fetch all comment types for a PR: reviews, inline comments, and general comments.
        
        Args:
            pr_number: PR number
            
        Returns:
            Dictionary with 'reviews', 'inline', 'general' comment lists
        """
        comments = {
            'reviews': [],
            'inline': [],
            'general': []
        }
        
        try:
            # Fetch PR data (reviews + general comments)
            result = subprocess.run(
                ['gh', 'pr', 'view', str(pr_number),
                 '--json', 'comments,reviews,author,title,url',
                 '--repo', self.repo],
                capture_output=True,
                text=True,
                check=True,
                timeout=15
            )
            
            pr_data = json.loads(result.stdout)
            
            # Store reviews (include ALL reviews, even empty-body ones)
            for review in pr_data.get('reviews', []):
                comments['reviews'].append({
                    'author': review.get('author', {}).get('login', ''),
                    'body': review.get('body', ''),
                    'created_at': review.get('submittedAt', ''),
                    'url': review.get('url', ''),
                    'type': 'review',
                    'state': review.get('state', ''),  # APPROVED, CHANGES_REQUESTED, COMMENTED
                    'is_empty': not review.get('body', '').strip()  # Flag for filtering later
                })
            
            # Store general comments (include ALL, flag empty ones)
            for comment in pr_data.get('comments', []):
                comments['general'].append({
                    'author': comment.get('author', {}).get('login', ''),
                    'body': comment.get('body', ''),
                    'created_at': comment.get('createdAt', ''),
                    'url': comment.get('url', ''),
                    'type': 'general',
                    'is_empty': not comment.get('body', '').strip()  # Flag for filtering later
                })
            
            # Fetch inline code review comments
            try:
                inline_result = subprocess.run(
                    ['gh', 'api', f'repos/{self.repo}/pulls/{pr_number}/comments'],
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=15
                )
                
                inline_comments = json.loads(inline_result.stdout)
                
                for comment in inline_comments:
                    comments['inline'].append({
                        'author': comment.get('user', {}).get('login', ''),
                        'body': comment.get('body', ''),
                        'created_at': comment.get('created_at', ''),
                        'url': comment.get('html_url', ''),
                        'type': 'inline',
                        'is_empty': not comment.get('body', '').strip(),  # Flag for filtering later
                        'commit_id': comment.get('commit_id', ''),  # Current commit
                        'original_commit_id': comment.get('original_commit_id', '')  # Original commit (for outdated detection)
                    })
            except Exception as e:
                print(f"⚠️  Could not fetch inline comments for PR #{pr_number}: {e}")
                
        except Exception as e:
            print(f"❌ Error fetching PR #{pr_number}: {e}")
            
        return comments
    
    def fetch_pr_commits(self, pr_number: int) -> List[str]:
        """
        Fetch all commit SHAs currently in a PR.
        
        Args:
            pr_number: PR number
            
        Returns:
            List of commit SHAs
        """
        try:
            result = subprocess.run(
                ['gh', 'api', f'repos/{self.repo}/pulls/{pr_number}/commits'],
                capture_output=True,
                text=True,
                check=True,
                timeout=15
            )
            
            commits_data = json.loads(result.stdout)
            return [c['sha'] for c in commits_data]
            
        except Exception as e:
            print(f"⚠️  Could not fetch commits for PR #{pr_number}: {e}")
            return []
    
    def fetch_all_comments_for_user(
        self,
        github_username: str,
        since_date: str,
        progress_callback: Optional[callable] = None
    ) -> List[Dict]:
        """
        Fetch all comments received by a user on their PRs.
        
        Args:
            github_username: GitHub username
            since_date: ISO date string
            progress_callback: Optional function(current, total, comment_count) for progress updates
            
        Returns:
            List of all comments with metadata
        """
        # Fetch user's PRs
        prs = self.fetch_user_prs(github_username, since_date)
        
        if not prs:
            print("❌ No PRs found")
            return []
        
        print(f"\n📝 Fetching comments from {len(prs)} PRs...")
        print("   This may take 5-10 minutes...\n")
        
        all_comments = []
        errors = 0
        
        for i, pr in enumerate(prs, 1):
            pr_number = pr['number']
            
            # Fetch comments for this PR
            pr_comments = self.fetch_pr_comments(pr_number)
            
            # Combine all comment types
            for comment_type in ['reviews', 'inline', 'general']:
                for comment in pr_comments[comment_type]:
                    all_comments.append({
                        **comment,
                        'pr_number': pr_number,
                        'pr_title': pr['title'],
                        'pr_url': pr['url'],
                        'pr_author': github_username
                    })
            
            # Progress update
            if progress_callback:
                progress_callback(i, len(prs), len(all_comments))
            elif i % 10 == 0:
                print(f"   Progress: {i}/{len(prs)} PRs | {len(all_comments)} comments | {errors} errors")
        
        print(f"\n✅ Fetch Complete!")
        print(f"   Total PRs analyzed: {len(prs)}")
        print(f"   Total comments received: {len(all_comments)}")
        print(f"   Errors: {errors}")
        
        return all_comments

