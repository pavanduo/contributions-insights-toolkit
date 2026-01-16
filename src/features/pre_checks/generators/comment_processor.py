"""Comment processing utilities (≤100 lines)."""
from typing import Any
import json
from pathlib import Path
from collections import defaultdict
from .quality_analyzer import analyze_code_quality


def _parse_json_data(data) -> Any:
    """Parse loaded JSON data into comments and PR lookup."""
    valid_comments, pr_lookup = [], {}
    for item in data:
        pr_lookup[item['pr_number']] = {'title': item['pr_title']}
        valid_comments.extend(item['comments'])
    return valid_comments, pr_lookup

def load_comments_data(username) -> Any:
    """Load analyzed comments from JSON."""
    with open(Path(f"data/{username}/analyzed_comments.json")) as f:
        return _parse_json_data(json.load(f))

def group_comments_by_pr(comments) -> Any:
    """Group comments by PR number."""
    by_pr = defaultdict(list)
    for c in comments:
        by_pr[c.get('pr_number')].append(c)
    return by_pr

def _get_comment_fields(comment) -> Any:
    """Extract basic comment fields."""
    return (comment.get('file_path', comment.get('path', '')), comment.get('body', ''), comment.get('user', {}).get('login', 'unknown'), comment.get('line') or comment.get('original_line'), comment.get('start_line'))

def build_comment_result(comment, pr_num, pr_lookup, code) -> Any:
    """Build result dict for a comment."""
    file_path, body, reviewer, line, start_line = _get_comment_fields(comment)
    return {'pr_number': pr_num, 'pr_title': pr_lookup.get(pr_num, {}).get('title', ''), 'file_path': file_path, 'comment_text': body, 'code_snippet': code, 'reviewer': reviewer, 'line': line, 'start_line': start_line}

def _print_results(results, failed_count, output_path) -> Any:
    """Print processing results."""
    print(f"\n✅ Prepared {len(results)} comments")
    print(f"💾 Saved to: {output_path}")
    if failed_count > 0:
        print(f"⚠️  {failed_count} comments failed")

def save_processed_comments(username, results) -> Any:
    """Save results to JSON file."""
    output_path = Path(f"output/{username}/comments_with_full_code.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    _print_results(results, analyze_code_quality(results), output_path)
