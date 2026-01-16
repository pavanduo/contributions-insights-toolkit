"""Comment processing utilities (≤100 lines)."""
import json
from pathlib import Path
from collections import defaultdict
from .quality_analyzer import analyze_code_quality


def load_comments_data(username):
    """Load analyzed comments from JSON."""
    with open(Path(f"data/{username}/analyzed_comments.json")) as f:
        data = json.load(f)
    valid_comments = []
    pr_lookup = {}
    for item in data:
        pr_lookup[item['pr_number']] = {'title': item['pr_title']}
        valid_comments.extend(item['comments'])
    return valid_comments, pr_lookup


def group_comments_by_pr(comments):
    """Group comments by PR number."""
    by_pr = defaultdict(list)
    for c in comments:
        by_pr[c.get('pr_number')].append(c)
    return by_pr


def build_comment_result(comment, pr_num, pr_lookup, code):
    """Build result dict for a comment."""
    return {
        'pr_number': pr_num,
        'pr_title': pr_lookup.get(pr_num, {}).get('title', ''),
        'file_path': comment.get('file_path', comment.get('path', '')),
        'comment_text': comment.get('body', ''),
        'code_snippet': code,
        'reviewer': comment.get('user', {}).get('login', 'unknown'),
        'line': comment.get('line') or comment.get('original_line'),
        'start_line': comment.get('start_line')
    }


def save_processed_comments(username, results):
    """Save results to JSON file."""
    output_path = Path(f"output/{username}/comments_with_full_code.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    failed_count = analyze_code_quality(results)
    print(f"\n✅ Prepared {len(results)} comments")
    print(f"💾 Saved to: {output_path}")
    if failed_count > 0:
        print(f"⚠️  {failed_count} comments failed")
