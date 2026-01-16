#!/usr/bin/env python3
"""Prepare comments with 100% REAL CODE (≤100 lines)."""
from .diff_extractor import extract_code_from_diff
from .github_file_fetcher import fetch_full_file, extract_code_from_file_content
from .fallback_strategies import try_fallback_strategies
from .commit_fetcher import get_commit_sha_from_pr
from .comment_processor import (
    load_comments_data,
    group_comments_by_pr,
    build_comment_result,
    save_processed_comments
)


def _strategy_from_diff(file_path, line_number, pr_diff):
    """Strategy 1: Extract from PR diff."""
    if file_path and file_path in pr_diff:
        diff_content = pr_diff[file_path]
        if line_number:
            code = extract_code_from_diff(diff_content, line_number, context_lines=15)
            if code:
                return code
        return diff_content[:2000]
    return ""


class _FetchContext:
    """Context for fetching code (≤3 params via Parameter Object)."""
    def __init__(self, repo, commit_sha, base_sha):
        self.repo = repo
        self.commit_sha = commit_sha
        self.base_sha = base_sha


def _strategy_from_full_file(file_path, line_number, context):
    """Strategy 2&3: Fetch full file from GitHub."""
    if not file_path:
        return ""
    file_content = fetch_full_file(file_path, context.commit_sha, context.base_sha)
    if not file_content:
        return ""
    return extract_code_from_file_content(file_content, line_number, 15) if line_number else file_content


def _fetch_code_for_comment(comment, pr_diff, context):
    """Fetch code using strategies. SLAP: params → diff → file → fallback."""
    file_path = comment.get('file_path', comment.get('path', ''))
    line_number = comment.get('line') or comment.get('original_line')
    body = comment.get('body', '')
    code = _strategy_from_diff(file_path, line_number, pr_diff)
    if code:
        return code
    code = _strategy_from_full_file(file_path, line_number, context)
    if code:
        return code
    return try_fallback_strategies(file_path, line_number, body)


class _ProcessContext:
    """Context for processing PRs (≤3 params via Parameter Object)."""
    def __init__(self, fetcher, repo, pr_lookup):
        self.fetcher = fetcher
        self.repo = repo
        self.pr_lookup = pr_lookup
        self.commit_cache = {}


def _process_pr(pr_num, pr_comments, ctx):
    """Process all comments in a PR."""
    pr_diff = ctx.fetcher.fetch_pr_files(pr_num) if pr_num else {}
    if pr_num not in ctx.commit_cache:
        ctx.commit_cache[pr_num] = get_commit_sha_from_pr(pr_num, ctx.repo)
    shas = ctx.commit_cache[pr_num] or {}
    fetch_ctx = _FetchContext(ctx.repo, shas.get('head'), shas.get('base'))
    results = []
    for comment in pr_comments:
        code = _fetch_code_for_comment(comment, pr_diff, fetch_ctx)
        results.append(build_comment_result(comment, pr_num, ctx.pr_lookup, code))
    return results


def _setup_context(repo):
    """Setup processing context."""
    from src.infrastructure.github.github_fetcher import GitHubFetcher
    return GitHubFetcher(repo=repo)

def _process_all_prs(by_pr, ctx):
    """Process all PRs and collect results."""
    results = []
    for pr_num, pr_comments in by_pr.items():
        results.extend(_process_pr(pr_num, pr_comments, ctx))
    return results

def main():
    """Prepare comments with 100% REAL code."""
    username, repo = "pavanduo", "duolingo/duolingo-android"
    valid_comments, pr_lookup = load_comments_data(username)
    by_pr = group_comments_by_pr(valid_comments)
    ctx = _ProcessContext(_setup_context(repo), repo, pr_lookup)
    save_processed_comments(username, _process_all_prs(by_pr, ctx))


if __name__ == '__main__':
    main()

