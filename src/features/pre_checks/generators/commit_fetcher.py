"""GitHub commit SHA fetching utilities (≤100 lines)."""
from typing import Any
import json
import os
import subprocess

# TLS fix for corporate networks / VPNs
_GH_ENV = {**os.environ, 'GIT_SSL_NO_VERIFY': '1'}


def _fetch_pr_api(pr_number, repo) -> Any:
    """Fetch PR data from GitHub API."""
    return subprocess.run(['gh', 'api', f'repos/{repo}/pulls/{pr_number}'], capture_output=True, text=True, timeout=10, env=_GH_ENV)

def _extract_shas(result) -> Any:
    """Extract HEAD and BASE SHAs from API result."""
    data = json.loads(result.stdout)
    return {'head': data['head']['sha'], 'base': data['base']['sha']}

def _handle_error(pr_number, e) -> Any:
    """Handle API fetch error."""
    print(f"   ⚠️  Failed to get commit SHAs for PR #{pr_number}: {e}")
    return None

def get_commit_sha_from_pr(pr_number, repo) -> Any:
    """Get the HEAD and BASE commit SHAs from a PR."""
    try:
        result = _fetch_pr_api(pr_number, repo)
        return _extract_shas(result) if result.returncode == 0 else None
    except Exception as e:
        return _handle_error(pr_number, e)
