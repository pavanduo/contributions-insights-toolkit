"""Context for fetching code from GitHub (Parameter Object pattern)."""


class FetchContext:
    """Context for fetching code (≤3 params via Parameter Object)."""
    def __init__(self, repo, commit_sha, base_sha):
        self.repo = repo
        self.commit_sha = commit_sha
        self.base_sha = base_sha
