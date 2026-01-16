"""Context for processing PRs (Parameter Object pattern)."""


class ProcessContext:
    """Context for processing PRs (≤3 params via Parameter Object)."""
    def __init__(self, fetcher, repo, pr_lookup):
        self.fetcher = fetcher
        self.repo = repo
        self.pr_lookup = pr_lookup
        self.commit_cache = {}
