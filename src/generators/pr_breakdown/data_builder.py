"""Data builders for PR breakdown template."""
from typing import Dict, List
from .tier_config import get_tier

def build_basic_stats(ctx) -> Dict:
    """Build basic statistics."""
    pr_count = len(ctx.all_prs)
    valid_count = len(ctx.analyzed_data['valid'])
    ignored_count = len(ctx.analyzed_data['ignored'])
    original_count = sum(len(ctx.raw_by_pr.get(pr, [])) for pr in ctx.all_prs)
    avg_valid = valid_count / pr_count if pr_count > 0 else 0
    return {'pr_count': pr_count, 'valid_count': valid_count, 'ignored_count': ignored_count, 
            'original_count': original_count, 'avg_valid': avg_valid}

def build_tier_data(ctx, pr_count: int, avg_valid: float) -> Dict:
    """Build tier-related data."""
    tier_percentages = {tier: (count / pr_count * 100) if pr_count > 0 else 0 
                        for tier, count in ctx.tier_dist.items()}
    avg_tier_info = get_tier(int(avg_valid))
    tier_emoji_map = {'diamond': '💎', 'gold': '🥇', 'silver': '🥈', 'copper': '🥉',
                      'low': '📊', 'medium': '⚠️', 'bad': '⛔', 'worst': '🚨'}
    avg_tier_emoji = tier_emoji_map.get(avg_tier_info['tier'], '📊')
    return {'tier_percentages': tier_percentages, 'avg_tier_info': avg_tier_info, 
            'avg_tier_emoji': avg_tier_emoji}

def build_acceptability_data(ctx, pr_count: int) -> Dict:
    """Build acceptable/unacceptable percentages."""
    acceptable_pct = (ctx.acceptable / pr_count * 100) if pr_count > 0 else 0
    unacceptable_pct = (ctx.unacceptable / pr_count * 100) if pr_count > 0 else 0
    return {'acceptable_pct': acceptable_pct, 'unacceptable_pct': unacceptable_pct}

def build_pr_table_data(ctx, repo: str) -> List[Dict]:
    """Build PR data for table."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    pr_data = []
    for pr_num in ctx.all_prs:
        original = len(ctx.raw_by_pr.get(pr_num, []))
        valid = len(ctx.valid_by_pr.get(pr_num, []))
        ignored = len(ctx.ignored_by_pr.get(pr_num, []))
        percentage = round((valid / original * 100), 1) if original > 0 else 0
        title, url = _get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
        pr_data.append({'number': pr_num, 'title': title, 'url': url, 'original': original,
                        'valid': valid, 'ignored': ignored, 'percentage': percentage})
    return pr_data

def build_pr_comments_data(ctx, repo: str) -> Dict:
    """Build PR comments data for JavaScript."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    pr_comments_data = {}
    for pr_num in ctx.all_prs:
        pr_title, pr_url = _get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
        pr_comments_data[str(pr_num)] = {
            'title': pr_title, 'url': pr_url,
            'comments': [{'author': c.get('author') or c.get('comment_author', ''),
                          'body': c.get('body') or c.get('comment_body', ''),
                          'url': c.get('url') or c.get('comment_url', '') or pr_url}
                         for c in ctx.valid_by_pr.get(pr_num, [])]
        }
    return pr_comments_data

def _get_pr_metadata(pr_num: int, raw_by_pr: Dict, pr_list_lookup: Dict, repo: str) -> tuple:
    """Get PR title and URL."""
    title, url = 'N/A', f'https://github.com/{repo}/pull/{pr_num}'
    if raw_by_pr.get(pr_num):
        first = raw_by_pr[pr_num][0]
        title = first.get('pr_title', title)
        url = first.get('pr_url', url)
    elif pr_num in pr_list_lookup:
        pr_info = pr_list_lookup[pr_num]
        title = pr_info.get('title', title)
        url = pr_info.get('url', url)
    return title, url
