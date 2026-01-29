"""GitHub file content fetching utilities."""
from typing import Any
import json
import os
import subprocess
import base64

# TLS fix for corporate networks / VPNs
_GH_ENV = {**os.environ, 'GIT_SSL_NO_VERIFY': '1'}


def _run_gh_api_command(repo: str, file_path: str, commit_sha: str) -> Any:
    """Run gh api command to fetch file content."""
    return subprocess.run(
        ['gh', 'api', f'repos/{repo}/contents/{file_path}', '-f', f'ref={commit_sha}'],
        capture_output=True, text=True, timeout=10, env=_GH_ENV
    )


def _decode_github_content(result_stdout: str) -> str:
    """Decode base64 content from GitHub API response."""
    data = json.loads(result_stdout)
    return base64.b64decode(data.get('content', '')).decode('utf-8', errors='ignore')


class _GitHubFetchContext:
    """Context for GitHub file fetching (≤3 params via Parameter Object)."""
    def __init__(self, repo, commit_sha, base_sha):
        self.repo = repo
        self.commit_sha = commit_sha
        self.base_sha = base_sha


def _fetch_at_commit(file_path, context) -> Any:
    """Fetch file content from GitHub at commit SHA."""
    try:
        result = _run_gh_api_command(context.repo, file_path, context.commit_sha)
        if result.returncode == 0:
            return _decode_github_content(result.stdout)
        return None
    except Exception as e:
        print(f"   ⚠️  Failed to fetch {file_path} at {context.commit_sha[:8]}: {e}")
        return None


def _calculate_line_range(lines, line_number, context_lines) -> Any:
    """Calculate start and end line range."""
    start = max(0, line_number - context_lines - 1)
    end = min(len(lines), line_number + context_lines)
    return start, end

def extract_code_from_file_content(file_content, line_number, context_lines=15) -> Any:
    """Extract code around specific line number from file content."""
    if not file_content or not line_number:
        return ""
    lines = file_content.split('\n')
    start, end = _calculate_line_range(lines, line_number, context_lines)
    return '\n'.join(lines[start:end])


def _try_fetch_from_sha(file_path, ctx, sha, sha_type) -> Any:
    """Try fetching from specific SHA."""
    print(f"\n   📥 Fetching {file_path} from {sha_type} {sha[:8]}...")
    fetch_ctx = _GitHubFetchContext(ctx.repo, sha, None)
    return _fetch_at_commit(file_path, fetch_ctx)

def _fetch_from_commits(file_path, ctx) -> Any:
    """Try fetching file from HEAD, then BASE commit."""
    if ctx.commit_sha:
        content = _try_fetch_from_sha(file_path, ctx, ctx.commit_sha, "HEAD")
        if content:
            return content
    if ctx.base_sha:
        return _try_fetch_from_sha(file_path, ctx, ctx.base_sha, "BASE")
    return None


def fetch_full_file(file_path, commit_sha, base_sha) -> Any:
    """Fetch full file content from GitHub. SLAP: fetch → return."""
    ctx = _GitHubFetchContext("duolingo/duolingo-android", commit_sha, base_sha)
    file_content = _fetch_from_commits(file_path, ctx)
    return file_content[:2000] if file_content else ""
