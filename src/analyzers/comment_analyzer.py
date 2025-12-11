"""
Comment analyzer for PR analysis toolkit.
Filters and categorizes PR comments.
"""

from typing import List, Dict, Set
from collections import Counter


class CommentAnalyzer:
    """Analyzes and filters PR comments."""
    
    # Default ignored authors (bots and automation)
    # Note: Copilot removed - use filter_copilot_summaries to filter only summaries
    DEFAULT_IGNORED_AUTHORS = [
        'duolingo',
        'duolingo-jenkins',
        'duolingo-wiz[bot]',
        'duolingo-wiz',
        'sentry',
        'emerge-tools',
        'app/duolingo-github-token-app-1'
    ]
    
    # Default automated patterns
    DEFAULT_IGNORED_PATTERNS = [
        'seems legit',
        'seemslegit',
        'risk assessment changed',
        'no longer seems like you need my review',
        'removing myself',
        "i'll unassign",
        'perhaps you can reroll',
        'seems valid',
        'we are past the patch deadline'
    ]
    
    def __init__(
        self,
        ignored_authors: List[str] = None,
        ignored_patterns: List[str] = None,
        filter_ai: bool = False,
        filter_empty_graphite: bool = True,
        filter_empty_comments: bool = True,
        filter_copilot_summaries: bool = True,
        filter_ai_on_deleted_commits: bool = True
    ):
        """
        Initialize the comment analyzer.
        
        Args:
            ignored_authors: List of author usernames to ignore
            ignored_patterns: List of text patterns to ignore
            filter_ai: Whether to filter ALL AI reviewers (Graphite, Copilot)
            filter_empty_graphite: Whether to filter empty Graphite comments
            filter_empty_comments: Whether to filter comments/reviews with no body text
            filter_copilot_summaries: Whether to filter Copilot "PR Overview" summaries
            filter_ai_on_deleted_commits: Whether to filter AI inline comments on deleted/force-pushed commits
        """
        self.ignored_authors = ignored_authors or self.DEFAULT_IGNORED_AUTHORS.copy()
        self.ignored_patterns = ignored_patterns or self.DEFAULT_IGNORED_PATTERNS.copy()
        self.filter_ai = filter_ai
        self.filter_empty_graphite = filter_empty_graphite
        self.filter_empty_comments = filter_empty_comments
        self.filter_copilot_summaries = filter_copilot_summaries
        self.filter_ai_on_deleted_commits = filter_ai_on_deleted_commits
        
    def is_ignored_comment(self, comment: Dict) -> bool:
        """
        Check if a comment should be ignored.
        
        Args:
            comment: Comment dictionary with 'author' and 'body'
            
        Returns:
            True if comment should be ignored
        """
        author = comment.get('author', '')
        body = comment.get('body', '')
        
        # Check if filtering empty comments
        if self.filter_empty_comments:
            if comment.get('is_empty', False):
                return True
        
        # Check ignored authors
        if author in self.ignored_authors:
            return True
        
        # Check if filtering all AI
        if self.filter_ai:
            if 'graphite' in author.lower() or 'copilot' in author.lower():
                return True
        
        # Check if filtering empty Graphite
        if self.filter_empty_graphite:
            if 'graphite' in author.lower():
                if body.strip() in ['', '...', '…']:
                    return True
        
        # Check if filtering Copilot PR Overview summaries
        if self.filter_copilot_summaries:
            if 'copilot' in author.lower():
                if '## pull request overview' in body.lower():
                    return True
        
        # Check ignored patterns (with smart detection)
        body_lower = body.lower()
        body_stripped = body.strip()
        
        for pattern in self.ignored_patterns:
            if pattern in body_lower:
                # Smart pattern detection: distinguish between pure automated responses
                # and compound comments with substantive content
                
                # Check if this is a SHORT comment that's ONLY the pattern (or very close)
                # e.g., "seems legit" (11 chars) should be ignored
                # but "Patch score seems legit\n\nCan you add..." (194 chars) should be kept
                
                if len(body_stripped) <= 30:
                    # Short comment with pattern = automated response
                    return True
                
                # For longer comments, check if there's substantive content beyond the pattern
                # Indicators of substantive content:
                # - Has questions (?)
                # - Has requests (can you, please, could you, would you)
                # - Multiple sentences/lines
                
                has_question = '?' in body
                has_request = any(req in body_lower for req in [
                    'can you', 'could you', 'would you', 'please', 
                    'can we', 'should we', 'how about'
                ])
                has_multiple_lines = '\n' in body_stripped
                
                # If it has substantive content indicators, keep it as valid
                if has_question or has_request or (has_multiple_lines and len(body_stripped) > 50):
                    # This is a compound comment with real feedback, don't ignore
                    continue
                
                # Otherwise, it's just the pattern, ignore it
                return True
        
        return False
    
    def filter_comments(
        self,
        comments: List[Dict],
        pr_author: str = None,
        pr_commits_map: Dict[int, List[str]] = None
    ) -> Dict:
        """
        Filter comments and separate into valid and ignored.
        
        Args:
            comments: List of comment dictionaries
            pr_author: Optional PR author username to filter self-comments
            pr_commits_map: Optional dict mapping PR number to list of commit SHAs
            
        Returns:
            Dictionary with 'valid', 'ignored', and 'stats' keys
        """
        valid = []
        ignored = []
        
        for comment in comments:
            # Check if self-comment (handle both 'author' and 'comment_author' fields)
            comment_author = comment.get('author') or comment.get('comment_author', '')
            if pr_author and comment_author == pr_author:
                comment['reason_ignored'] = 'Self-comment'
                ignored.append(comment)
                continue
            
            # Check if AI inline comment on deleted commit
            if self.filter_ai_on_deleted_commits and pr_commits_map:
                is_ai = any(ai in comment_author.lower() for ai in ['graphite', 'copilot'])
                is_inline = comment.get('type') == 'inline'
                original_commit = comment.get('original_commit_id', '')
                pr_number = comment.get('pr_number')
                
                if is_ai and is_inline and original_commit and pr_number:
                    pr_commits = pr_commits_map.get(pr_number, [])
                    if pr_commits and original_commit not in pr_commits:
                        comment['reason_ignored'] = 'AI comment on deleted commit'
                        ignored.append(comment)
                        continue
            
            # Check if ignored
            if self.is_ignored_comment(comment):
                # Add reason for ignored comments
                if comment.get('is_empty', False):
                    comment['reason_ignored'] = 'Empty review'
                elif comment_author in self.ignored_authors:
                    comment['reason_ignored'] = 'Bot account'
                elif self.filter_ai and ('graphite' in comment_author.lower() or 'copilot' in comment_author.lower()):
                    comment['reason_ignored'] = 'AI reviewer (filtered by config)'
                elif self.filter_empty_graphite and 'graphite' in comment_author.lower() and comment.get('body', '').strip() in ['', '...', '…']:
                    comment['reason_ignored'] = 'Empty Graphite'
                elif self.filter_copilot_summaries and 'copilot' in comment_author.lower() and '## pull request overview' in comment.get('body', '').lower():
                    comment['reason_ignored'] = 'Copilot PR summary'
                else:
                    # Check for pattern match
                    body_lower = comment.get('body', '').lower()
                    matched_pattern = next((p for p in self.ignored_patterns if p in body_lower), None)
                    if matched_pattern:
                        comment['reason_ignored'] = f'Automated pattern ("{matched_pattern}")'
                    else:
                        comment['reason_ignored'] = 'Other filter rule'
                ignored.append(comment)
            else:
                valid.append(comment)
        
        # Calculate stats
        author_counts = Counter([c['author'] for c in valid])
        
        stats = {
            'total': len(comments),
            'valid': len(valid),
            'ignored': len(ignored),
            'unique_authors': len(author_counts),
            'top_authors': author_counts.most_common(10)
        }
        
        return {
            'valid': valid,
            'ignored': ignored,
            'stats': stats
        }
    
    def categorize_by_theme(self, comments: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Categorize comments by theme/topic.
        
        Args:
            comments: List of valid comment dictionaries
            
        Returns:
            Dictionary mapping theme to list of comments
        """
        categories = {
            'Testing': [],
            'Naming': [],
            'Documentation': [],
            'Code Quality': [],
            'Performance': [],
            'Security': [],
            'Experiments': [],
            'RxJava/Coroutines': [],
            'Architecture': [],
            'UI/UX': [],
            'Other': []
        }
        
        # Keywords for each category
        keywords = {
            'Testing': ['test', 'unittest', 'mock', 'coverage', 'assert'],
            'Naming': ['name', 'rename', 'variable', 'function name', 'constant'],
            'Documentation': ['comment', 'doc', 'documentation', 'javadoc', 'readme'],
            'Code Quality': ['clean', 'refactor', 'simplify', 'duplicate', 'smell'],
            'Performance': ['performance', 'slow', 'optimize', 'cache', 'memory'],
            'Security': ['security', 'auth', 'permission', 'vulnerability'],
            'Experiments': ['experiment', 'treatment', 'control', 'a/b'],
            'RxJava/Coroutines': ['rx', 'rxjava', 'coroutine', 'suspend', 'flow'],
            'Architecture': ['architecture', 'design', 'pattern', 'interface'],
            'UI/UX': ['ui', 'ux', 'view', 'layout', 'compose', 'design']
        }
        
        for comment in comments:
            body_lower = comment['body'].lower()
            categorized = False
            
            # Check each category
            for category, terms in keywords.items():
                if any(term in body_lower for term in terms):
                    categories[category].append(comment)
                    categorized = True
                    break
            
            # If no category matched, put in "Other"
            if not categorized:
                categories['Other'].append(comment)
        
        # Remove empty categories
        return {k: v for k, v in categories.items() if v}
    
    def calculate_metrics(self, comments: List[Dict], pr_count: int) -> Dict:
        """
        Calculate metrics for comments.
        
        Args:
            comments: List of valid comments
            pr_count: Number of PRs
            
        Returns:
            Dictionary of metrics
        """
        if pr_count == 0:
            return {}
        
        total_comments = len(comments)
        avg_per_pr = total_comments / pr_count if pr_count > 0 else 0
        
        # Count by author
        author_counts = Counter([c['author'] for c in comments])
        
        # Count AI vs human
        ai_count = sum(1 for c in comments if 'graphite' in c['author'].lower() or 'copilot' in c['author'].lower())
        human_count = total_comments - ai_count
        
        return {
            'total_comments': total_comments,
            'pr_count': pr_count,
            'avg_per_pr': round(avg_per_pr, 2),
            'human_comments': human_count,
            'ai_comments': ai_count,
            'unique_reviewers': len(author_counts),
            'top_reviewer': author_counts.most_common(1)[0] if author_counts else ('None', 0)
        }

