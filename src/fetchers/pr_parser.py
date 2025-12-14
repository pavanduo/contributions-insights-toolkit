"""PR data parsing helpers - All methods ≤ 15 lines."""
from typing import List, Dict

def parse_reviews(reviews: List[Dict]) -> List[Dict]:
    """Parse review comments. SLAP: filter, map."""
    valid_reviews = [r for r in reviews if r.get('body')]
    return [_build_review_dict(r) for r in valid_reviews]

def _build_review_dict(r: Dict) -> Dict:
    """Build review comment dictionary."""
    return {
        'author': r['author']['login'],
        'body': r.get('body', ''),
        'created_at': r['createdAt'],
        'commit_id': r.get('commit', {}).get('oid', '')
    }

def parse_inline_comments(threads: List[Dict]) -> List[Dict]:
    """Parse inline comments."""
    inline = []
    for thread in threads:
        for comment in thread.get('comments', {}).get('nodes', []):
            inline.append({
                'author': comment['author']['login'],
                'body': comment['body'],
                'created_at': comment['createdAt'],
                'path': comment.get('path', ''),
                'line': comment.get('line'),
                'original_commit_id': comment.get('originalCommit', {}).get('oid', '')
            })
    return inline

def parse_general_comments(comments: List[Dict]) -> List[Dict]:
    """Parse general PR comments. SLAP: map."""
    return [_build_comment_dict(c) for c in comments]

def _build_comment_dict(c: Dict) -> Dict:
    """Build comment dictionary."""
    return {
        'author': c['author']['login'],
        'body': c['body'],
        'created_at': c['createdAt']
    }
