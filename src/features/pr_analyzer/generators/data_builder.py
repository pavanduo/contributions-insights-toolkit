"""Data builders for PR analyzer template - Uses domain business rules."""
from typing import Dict, List, Tuple, Any
from src.features.pr_analyzer.domain.tier_classifier import TIERS, classify_pr
from src.features.pr_analyzer.generators.pr_metadata import get_pr_metadata


def _calc_counts(ctx) -> Tuple[int, int, int, int]:
    """Calculate PR and comment counts."""
    pc = len(ctx.all_prs)
    vc, ic = len(ctx.analyzed_data['valid']), len(ctx.analyzed_data['ignored'])
    oc = sum(len(ctx.raw_by_pr.get(pr, [])) for pr in ctx.all_prs)
    return pc, vc, ic, oc


def build_basic_stats(ctx) -> Dict[str, Any]:
    """Build basic statistics."""
    pc, vc, ic, oc = _calc_counts(ctx)
    avg = vc / pc if pc > 0 else 0
    return {'pr_count': pc, 'valid_count': vc, 'ignored_count': ic, 'original_count': oc, 'avg_valid': avg}


def _tier_percentages(tier_dist: Dict, pr_count: int) -> Dict[str, float]:
    """Calculate tier percentages."""
    return {t: (c / pr_count * 100) if pr_count > 0 else 0 for t, c in tier_dist.items()}


def _get_tier_emoji(tier_name: str) -> str:
    """Get emoji for tier from domain."""
    for tier in TIERS:
        if tier.name == tier_name:
            return tier.emoji
    return '📊'


def build_tier_data(ctx, pr_count: int, avg_valid: float) -> Dict[str, Any]:
    """Build tier-related data using domain."""
    tier = classify_pr(int(avg_valid))
    ati = {'tier': tier.name, 'label': tier.label, 'color': tier.color, 'emoji': tier.emoji, 'description': tier.description}
    return {'tier_percentages': _tier_percentages(ctx.tier_dist, pr_count), 'avg_tier_info': ati, 'avg_tier_emoji': tier.emoji}


def build_acceptability_data(ctx, pr_count: int) -> Dict:
    """Build acceptable/unacceptable percentages."""
    acceptable_pct = (ctx.acceptable / pr_count * 100) if pr_count > 0 else 0
    unacceptable_pct = (ctx.unacceptable / pr_count * 100) if pr_count > 0 else 0
    return {'acceptable_pct': acceptable_pct, 'unacceptable_pct': unacceptable_pct}


def _build_pr_row(pr_num: int, ctx, pr_list_lookup: Dict, repo: str) -> Dict[str, Any]:
    """Build single PR table row."""
    original, valid, ignored = len(ctx.raw_by_pr.get(pr_num, [])), len(ctx.valid_by_pr.get(pr_num, [])), len(ctx.ignored_by_pr.get(pr_num, []))
    percentage = round((valid / original * 100), 1) if original > 0 else 0
    title, url = get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
    return {'number': pr_num, 'title': title, 'url': url, 'original': original, 'valid': valid, 'ignored': ignored, 'percentage': percentage}


def build_pr_table_data(ctx, repo: str) -> List[Dict[str, Any]]:
    """Build PR data for table."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    return [_build_pr_row(pr_num, ctx, pr_list_lookup, repo) for pr_num in ctx.all_prs]


def _format_comment(c: Dict, pr_url: str) -> Dict[str, str]:
    """Format single comment for JavaScript."""
    return {'author': c.get('author') or c.get('comment_author', ''), 'body': c.get('body') or c.get('comment_body', ''), 'url': c.get('url') or c.get('comment_url', '') or pr_url}


def _build_pr_comments(pr_num: int, ctx, pr_list_lookup: Dict, repo: str) -> Dict[str, Any]:
    """Build comments for single PR."""
    pr_title, pr_url = get_pr_metadata(pr_num, ctx.raw_by_pr, pr_list_lookup, repo)
    return {'title': pr_title, 'url': pr_url, 'comments': [_format_comment(c, pr_url) for c in ctx.valid_by_pr.get(pr_num, [])]}


def build_pr_comments_data(ctx, repo: str) -> Dict[str, Dict[str, Any]]:
    """Build PR comments data for JavaScript."""
    pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list} if ctx.pr_list else {}
    return {str(pr_num): _build_pr_comments(pr_num, ctx, pr_list_lookup, repo) for pr_num in ctx.all_prs}
