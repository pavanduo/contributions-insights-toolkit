"""PR Filtering and Logging Helpers"""
from typing import List, Dict, Optional

def filter_prs(prs: List[Dict], since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> List[Dict]:
    """Apply all PR filters."""
    prs = filter_by_date(prs, since_date)
    prs = filter_by_pr_range(prs, from_pr, to_pr)
    return sorted(prs, key=lambda pr: pr['number'])

def filter_by_date(prs: List[Dict], since_date: Optional[str]) -> List[Dict]:
    """Filter PRs by date."""
    if not since_date:
        return prs
    return [pr for pr in prs if pr['createdAt'] >= since_date]

def filter_by_pr_range(prs: List[Dict], from_pr: Optional[int], to_pr: Optional[int]) -> List[Dict]:
    """Filter PRs by number range."""
    prs = filter_by_min_pr(prs, from_pr)
    prs = filter_by_max_pr(prs, to_pr)
    return prs

def filter_by_min_pr(prs: List[Dict], from_pr: Optional[int]) -> List[Dict]:
    """Filter PRs by minimum number."""
    if not from_pr:
        return prs
    return [pr for pr in prs if pr['number'] >= from_pr]

def filter_by_max_pr(prs: List[Dict], to_pr: Optional[int]) -> List[Dict]:
    """Filter PRs by maximum number."""
    if not to_pr:
        return prs
    return [pr for pr in prs if pr['number'] <= to_pr]

def build_pr_count_message(count: int, since_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int]) -> str:
    """Build PR count log message."""
    msg = f"📊 Found {count} PRs"
    msg += add_date_suffix(since_date)
    msg += add_pr_range_suffix(from_pr, to_pr)
    return msg

def add_date_suffix(since_date: Optional[str]) -> str:
    """Add date suffix to message."""
    return f" since {since_date}" if since_date else ""

def add_pr_range_suffix(from_pr: Optional[int], to_pr: Optional[int]) -> str:
    """Add PR range suffix to message."""
    if not (from_pr or to_pr):
        return ""
    return f" (PR range: {from_pr or 'start'}-{to_pr or 'end'})"

