"""PR Metadata helpers for data building."""
from typing import Dict, Tuple


def get_pr_metadata(pr_num: int, raw_by_pr: Dict, pr_list_lookup: Dict, repo: str) -> Tuple[str, str]:
    """Get PR title and URL."""
    title, url = _get_default_metadata(pr_num, repo)
    result = _try_from_comments(pr_num, raw_by_pr, title, url)
    return result or _try_from_list(pr_num, pr_list_lookup, title, url)


def _get_default_metadata(pr_num: int, repo: str) -> Tuple[str, str]:
    """Get default title and URL."""
    return 'N/A', f'https://github.com/{repo}/pull/{pr_num}'


def _try_from_comments(pr_num: int, raw_by_pr: Dict, title: str, url: str) -> Tuple[str, str]:
    """Try to get metadata from comments."""
    if raw_by_pr.get(pr_num):
        first = raw_by_pr[pr_num][0]
        return first.get('pr_title', title), first.get('pr_url', url)
    return None


def _try_from_list(pr_num: int, lookup: Dict, title: str, url: str) -> Tuple[str, str]:
    """Try to get metadata from PR list."""
    if pr_num in lookup:
        pr_info = lookup[pr_num]
        return pr_info.get('title', title), pr_info.get('url', url)
    return title, url
