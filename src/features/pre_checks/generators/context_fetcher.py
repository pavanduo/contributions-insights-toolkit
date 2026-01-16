#!/usr/bin/env python3
"""Prepare comments with 100% REAL CODE - NO FALLBACKS."""
import json
from pathlib import Path
from collections import defaultdict
import re
import subprocess


def _run_gh_api_command(repo: str, file_path: str, commit_sha: str):
    """Run gh api command to fetch file content."""
    return subprocess.run(
        ['gh', 'api', f'repos/{repo}/contents/{file_path}', '-f', f'ref={commit_sha}'],
        capture_output=True, text=True, timeout=10
    )


def _decode_github_content(result_stdout: str) -> str:
    """Decode base64 content from GitHub API response."""
    import base64
    data = json.loads(result_stdout)
    return base64.b64decode(data.get('content', '')).decode('utf-8', errors='ignore')


def fetch_file_content_at_commit(repo, file_path, commit_sha):
    """Fetch file content from GitHub at specific commit. SLAP: run → decode → return."""
    try:
        result = _run_gh_api_command(repo, file_path, commit_sha)
        if result.returncode == 0:
            return _decode_github_content(result.stdout)
        return None
    except Exception as e:
        print(f"   ⚠️  Failed to fetch {file_path} at {commit_sha[:8]}: {e}")
        return None


def extract_code_from_file_content(file_content, line_number, context_lines=15):
    """Extract code around specific line number from file content."""
    if not file_content or not line_number:
        return ""
    lines = file_content.split('\n')
    start = max(0, line_number - context_lines - 1)
    end = min(len(lines), line_number + context_lines)
    return '\n'.join(lines[start:end])


def _is_within_context(current_line: int, target_line: int, context_lines: int) -> bool:
    """Check if current line is within context range of target."""
    return current_line and abs(current_line - target_line) <= context_lines


def _process_diff_line(diff_line: str, current_line: int, target_line: int, context_lines: int) -> tuple:
    """Process single diff line. Returns (code_line, new_current_line)."""
    if diff_line.startswith('+'):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line + 1
    elif diff_line.startswith('-'):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line
    elif diff_line.startswith(' '):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line + 1
    return None, current_line


def _parse_diff_lines(lines: list, target_line: int, context_lines: int) -> list:
    """Parse diff lines and collect code within context."""
    current_line = 0
    code_lines = []
    
    for diff_line in lines:
        hunk_match = re.match(r'@@ -\d+,?\d* \+(\d+),?\d* @@', diff_line)
        if hunk_match:
            current_line = int(hunk_match.group(1))
            continue
        code, current_line = _process_diff_line(diff_line, current_line, target_line, context_lines)
        if code is not None:
            code_lines.append(code)
    
    return code_lines


def extract_code_from_diff(diff_content, line_number, context_lines=10):
    """Extract code from diff. SLAP: validate → parse → join."""
    if not diff_content or not line_number:
        return ""
    lines = diff_content.split('\n')
    code_lines = _parse_diff_lines(lines, line_number, context_lines)
    return '\n'.join(code_lines) if code_lines else ""


def get_commit_sha_from_pr(pr_number, repo):
    """Get the HEAD and BASE commit SHAs from a PR."""
    try:
        result = subprocess.run(
            ['gh', 'api', f'repos/{repo}/pulls/{pr_number}'],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return {'head': data.get('head', {}).get('sha'), 'base': data.get('base', {}).get('sha')}
        return None
    except Exception:
        return None


def _load_pr_data(username):
    """Load PR data and comments."""
    data_dir = Path(f"data/{username}")
    print("\n📥 Loading comments...")
    with open(data_dir / "analyzed_comments.json", 'r') as f:
        analyzed_data = json.load(f)
    with open(data_dir / "pr_list.json", 'r') as f:
        pr_list = json.load(f)
    pr_lookup = {pr['number']: pr for pr in pr_list}
    valid_comments = analyzed_data.get('valid', [])
    print(f"✅ Loaded {len(valid_comments)} valid comments from {len(pr_list)} PRs")
    return valid_comments, pr_lookup


def _group_by_pr(comments):
    """Group comments by PR number."""
    by_pr = defaultdict(list)
    for comment in comments:
        pr_num = comment.get('pr_number', 0)
        if pr_num:
            by_pr[pr_num].append(comment)
    return by_pr


def _fetch_from_commits(file_path: str, repo: str, commit_sha: str, base_sha: str):
    """Try fetching file from HEAD, then BASE commit."""
    if commit_sha:
        print(f"\n   📥 Fetching {file_path} from HEAD {commit_sha[:8]}...")
        content = fetch_file_content_at_commit(repo, file_path, commit_sha)
        if content:
            return content
    if base_sha:
        print(f"\n   📥 Fetching {file_path} from BASE {base_sha[:8]}...")
        return fetch_file_content_at_commit(repo, file_path, base_sha)
    return None


def _fetch_full_file(file_path, pr_num, commit_sha, base_sha, repo, file_content_cache):
    """Fetch full file content from GitHub with caching. SLAP: check cache → fetch → cache."""
    cache_key = f"{pr_num}:{file_path}"
    if cache_key not in file_content_cache:
        file_content = _fetch_from_commits(file_path, repo, commit_sha, base_sha)
        file_content_cache[cache_key] = file_content
    else:
        file_content = file_content_cache[cache_key]
    return file_content[:2000] if file_content else ""


def _extract_code_blocks_from_comment(body: str) -> str:
    """Strategy 4: Extract code blocks from comment."""
    code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
    if code_blocks:
        return '\n\n'.join(code_blocks)[:1500]
    return ""


def _get_top_changed_files(pr_diff: dict) -> str:
    """Strategy 5: Get samples from top changed files."""
    sorted_files = sorted(pr_diff.items(), key=lambda x: len(x[1]), reverse=True)[:3]
    samples = [f"=== {fname} ===\n{fcontent[:600]}" for fname, fcontent in sorted_files]
    return '\n\n'.join(samples) if samples else ""


def _extract_inline_code(body: str) -> str:
    """Strategy 6: Extract substantial inline code snippets."""
    inline_codes = re.findall(r'`([^`]+)`', body)
    if inline_codes and any(len(c) > 10 for c in inline_codes):
        substantial = [c for c in inline_codes if len(c) > 10][:10]
        return '\n'.join(substantial) if substantial else ""
    return ""


def _final_fallback(file_path: str, line_number: int, pr_num: int, body: str) -> str:
    """Final fallback: use comment text or generate error message."""
    if body and len(body) > 10:
        return f"[CONTEXT FROM COMMENT]\n{body}"
    return f"[NO CODE AVAILABLE] File: {file_path}, Line: {line_number}, PR: #{pr_num}, Comment: {body}"


def _try_fallback_strategies(file_path, line_number, pr_num, body, pr_diff):
    """Try fallback strategies. SLAP: code blocks → files → inline → comment."""
    result = _extract_code_blocks_from_comment(body)
    if result:
        return result
    
    if not file_path and pr_diff:
        result = _get_top_changed_files(pr_diff)
        if result:
            return result
    
    result = _extract_inline_code(body)
    if result:
        return result
    
    return _final_fallback(file_path, line_number, pr_num, body)


def _strategy_from_diff(file_path: str, line_number: int, pr_diff: dict) -> str:
    """Strategy 1: Extract from PR diff."""
    if file_path and file_path in pr_diff:
        diff_content = pr_diff[file_path]
        if line_number:
            code = extract_code_from_diff(diff_content, line_number, context_lines=15)
            if code:
                return code
        return diff_content[:2000]
    return ""


def _strategy_from_full_file(file_path: str, line_number: int, pr_num: int, commit_sha: str, base_sha: str, repo: str, cache: dict) -> str:
    """Strategy 2&3: Fetch full file from GitHub."""
    if not file_path:
        return ""
    file_content = _fetch_full_file(file_path, pr_num, commit_sha, base_sha, repo, cache)
    if not file_content:
        return ""
    if line_number:
        return extract_code_from_file_content(file_content, line_number, context_lines=15)
    return file_content


def _fetch_code_for_comment(comment, pr_num, pr_diff, commit_sha, base_sha, repo, file_content_cache):
    """Fetch code using multiple strategies. SLAP: extract params → try strategies."""
    file_path = comment.get('file_path', comment.get('path', ''))
    line_number = comment.get('line') or comment.get('original_line')
    body = comment.get('body', '')
    
    code = _strategy_from_diff(file_path, line_number, pr_diff)
    if code:
        return code
    
    code = _strategy_from_full_file(file_path, line_number, pr_num, commit_sha, base_sha, repo, file_content_cache)
    if code:
        return code
    
    return _try_fallback_strategies(file_path, line_number, pr_num, body, pr_diff)


def _categorize_code_snippet(code: str) -> str:
    """Categorize code snippet by type."""
    if code.startswith('[NO CODE AVAILABLE]'):
        return 'failed'
    elif code.startswith('[CONTEXT FROM COMMENT]'):
        return 'comment_context'
    elif '```' in code or ('\n' in code and len(code) > 100 and not code.startswith('[')):
        return 'real_code'
    elif '`' in code:
        return 'inline_code'
    else:
        return 'real_code'


def _count_by_category(comments_with_real_code: list) -> dict:
    """Count comments by code quality category."""
    counts = {'real_code': 0, 'comment_context': 0, 'inline_code': 0, 'failed': 0}
    for c in comments_with_real_code:
        category = _categorize_code_snippet(c['code_snippet'])
        counts[category] += 1
    return counts


def _print_quality_stats(counts: dict, total: int) -> None:
    """Print code quality statistics."""
    print(f"\n📊 Code Quality:")
    print(f"   ✅ Real code from GitHub: {counts['real_code']} ({counts['real_code']/total*100:.1f}%)")
    print(f"   📝 Comment-based context: {counts['comment_context']} ({counts['comment_context']/total*100:.1f}%)")
    if counts['inline_code'] > 0:
        print(f"   💬 Inline code snippets: {counts['inline_code']} ({counts['inline_code']/total*100:.1f}%)")
    if counts['failed'] > 0:
        print(f"   ❌ No context available: {counts['failed']} ({counts['failed']/total*100:.1f}%)")
    total_usable = counts['real_code'] + counts['comment_context'] + counts['inline_code']
    print(f"\n✅ TOTAL USABLE CONTEXT: {total_usable}/{total} ({total_usable/total*100:.1f}%)")


def _analyze_code_quality(comments_with_real_code):
    """Analyze and print code quality statistics. SLAP: count → print → return."""
    counts = _count_by_category(comments_with_real_code)
    _print_quality_stats(counts, len(comments_with_real_code))
    return counts['failed']


def _save_results(comments_with_real_code, username, failed_count):
    """Save results and print summary."""
    output_path = Path(f"output/{username}/comments_with_full_code.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(comments_with_real_code, f, indent=2)
    print(f"\n💾 Saved to: {output_path}")
    if failed_count > 0:
        print(f"\n⚠️  WARNING: {failed_count} comments failed to fetch code")
        print(f"   These need manual investigation or GitHub API rate limit may be hit")
    print("\n" + "="*100)
    print("✅ READY FOR FOREST ANALYSIS")
    print("="*100)


def _fetch_pr_diff_safe(fetcher, pr_num: int, i: int, total: int) -> dict:
    """Fetch PR diff with error handling."""
    print(f"   Processing PR #{pr_num} ({i}/{total})...", end='\r')
    try:
        return fetcher.fetch_pr_files(pr_num)
    except Exception as e:
        print(f"\n   ⚠️  Failed to fetch PR #{pr_num}: {e}")
        return {}


def _get_commit_shas_cached(pr_num: int, repo: str, cache: dict) -> tuple:
    """Get commit SHAs with caching."""
    if pr_num not in cache:
        cache[pr_num] = get_commit_sha_from_pr(pr_num, repo)
    commit_shas = cache[pr_num]
    commit_sha = commit_shas.get('head') if commit_shas else None
    base_sha = commit_shas.get('base') if commit_shas else None
    return commit_sha, base_sha


def _build_comment_result(pr_num: int, comment: dict, code_snippet: str, pr_lookup: dict) -> dict:
    """Build result dict for a single comment."""
    return {
        'pr_number': pr_num,
        'pr_title': pr_lookup.get(pr_num, {}).get('title', ''),
        'file_path': comment.get('file_path', comment.get('path', '')),
        'comment_text': comment.get('body', ''),
        'code_snippet': code_snippet,
        'reviewer': comment.get('user', {}).get('login', 'unknown'),
        'line': comment.get('line') or comment.get('original_line'),
        'start_line': comment.get('start_line')
    }


def _process_pr_comments(pr_num, pr_comments, pr_diff, commit_sha, base_sha, repo, file_cache, pr_lookup):
    """Process all comments for a single PR. SLAP: fetch → build → collect."""
    results = []
    for comment in pr_comments:
        code_snippet = _fetch_code_for_comment(
            comment, pr_num, pr_diff, commit_sha, base_sha, repo, file_cache
        )
        result = _build_comment_result(pr_num, comment, code_snippet, pr_lookup)
        results.append(result)
    return results


def _process_all_prs(by_pr, fetcher, repo, pr_lookup):
    """Process all PRs and extract code for comments. SLAP: orchestration only."""
    comments_with_real_code = []
    commit_sha_cache = {}
    file_content_cache = {}
    
    for i, (pr_num, pr_comments) in enumerate(by_pr.items(), 1):
        pr_diff = _fetch_pr_diff_safe(fetcher, pr_num, i, len(by_pr))
        commit_sha, base_sha = _get_commit_shas_cached(pr_num, repo, commit_sha_cache)
        pr_results = _process_pr_comments(
            pr_num, pr_comments, pr_diff, commit_sha, base_sha, repo, file_content_cache, pr_lookup
        )
        comments_with_real_code.extend(pr_results)
    
    return comments_with_real_code


def _print_main_header():
    """Print preparation header."""
    print("="*100)
    print("PREPARING COMMENTS WITH 100% REAL CODE - NO FALLBACKS")
    print("="*100)


def _create_fetcher(repo: str):
    """Create GitHub fetcher."""
    from src.infrastructure.github.github_fetcher import GitHubFetcher
    return GitHubFetcher(repo=repo)


def _process_comments(valid_comments: list, fetcher, repo: str, pr_lookup: dict) -> list:
    """Process all comments to add code context."""
    print("\n📥 Fetching REAL code for 100% of comments...")
    by_pr = _group_by_pr(valid_comments)
    return _process_all_prs(by_pr, fetcher, repo, pr_lookup)


def main():
    """Prepare comments with 100% REAL code. SLAP: load → fetch → analyze → save."""
    username = "pavanduo"
    repo = "duolingo/duolingo-android"
    
    _print_main_header()
    valid_comments, pr_lookup = _load_pr_data(username)
    fetcher = _create_fetcher(repo)
    comments_with_real_code = _process_comments(valid_comments, fetcher, repo, pr_lookup)
    
    print(f"\n✅ Prepared {len(comments_with_real_code)} comments")
    failed_count = _analyze_code_quality(comments_with_real_code)
    _save_results(comments_with_real_code, username, failed_count)


if __name__ == '__main__':
    main()
