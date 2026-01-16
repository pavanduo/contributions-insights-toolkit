"""Data builders for PR breakdown template."""
from typing import Dict, List
from .tier_config import get_tier

def _calc_counts(ctx):
    """Calculate PR and comment counts."""
    pc = len(ctx.all_prs)
    vc, ic = len(ctx.analyzed_data['valid']), len(ctx.analyzed_data['ignored'])
    oc = sum(len(ctx.raw_by_pr.get(pr, [])) for pr in ctx.all_prs)
    return pc, vc, ic, oc

def build_basic_stats(ctx):
    """Build basic statistics."""
    pc, vc, ic, oc = _calc_counts(ctx)
    return {'pr_count': pc, 'valid_count': vc, 'ignored_count': ic, 'original_count': oc, 'avg_valid': vc / pc if pc > 0 else 0}

def _tier_percentages(tier_dist, pr_count):
    """Calculate tier percentages."""
    return {t: (c / pr_count * 100) if pr_count > 0 else 0 for t, c in tier_dist.items()}

def _tier_emoji():
    """Get tier emoji mapping."""
    return {'diamond': '💎', 'gold': '🥇', 'silver': '🥈', 'copper': '🥉', 'low': '📊', 'medium': '⚠️', 'bad': '⛔', 'worst': '🚨'}

def build_tier_data(ctx, pr_count, avg_valid):
    """Build tier-related data."""
    ati = get_tier(int(avg_valid))
    return {'tier_percentages': _tier_percentages(ctx.tier_dist, pr_count), 'avg_tier_info': ati, 'avg_tier_emoji': _tier_emoji().get(ati['tier'], '📊')}

def build_acceptability_data(ctx, pr_count: int) -> Dict:
    """Build acceptable/unacceptable percentages."""
    acceptable_pct = (ctx.acceptable / pr_count * 100) if pr_count > 0 else 0
    unacceptable_pct = (ctx.unacceptable / pr_count * 100) if pr_count > 0 else 0
    return {'acceptable_pct': acceptable_pct, 'unacceptable_pct': unacceptable_pct}

def _build_pr_row(pr_num, ctx, pr_list_lookup, repo):
    """Build single PR table row."""
    original, valid, ignored = len(ctx.raw_by_pr.get(pr_num, [])), len(ctx.valid_by_pr.get(pr_num, [])), len(ctx.ignored_by_pr.get(pr_num, []))
    percentage = round((valid / original * 100), 1) if original > 0 else 0
    title, url = _get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
    return {'number': pr_num, 'title': title, 'url': url, 'original': original, 'valid': valid, 'ignored': ignored, 'percentage': percentage}

def build_pr_table_data(ctx, repo):
    """Build PR data for table."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    return [_build_pr_row(pr_num, ctx, pr_list_lookup, repo) for pr_num in ctx.all_prs]

def _format_comment(c, pr_url):
    """Format single comment for JavaScript."""
    return {'author': c.get('author') or c.get('comment_author', ''), 'body': c.get('body') or c.get('comment_body', ''), 'url': c.get('url') or c.get('comment_url', '') or pr_url}

def _build_pr_comments(pr_num, ctx, pr_list_lookup, repo):
    """Build comments for single PR."""
    pr_title, pr_url = _get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
    return {'title': pr_title, 'url': pr_url, 'comments': [_format_comment(c, pr_url) for c in ctx.valid_by_pr.get(pr_num, [])]}

def build_pr_comments_data(ctx, repo):
    """Build PR comments data for JavaScript."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    return {str(pr_num): _build_pr_comments(pr_num, ctx, pr_list_lookup, repo) for pr_num in ctx.all_prs}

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
