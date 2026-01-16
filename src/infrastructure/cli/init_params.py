"""Parameter object for init command (Parameter Object pattern)."""


class InitParams:
    """Parameter object for init command (≤3 params via Parameter Object)."""
    def __init__(self, repo, period, users):
        self.repo = repo
        self.period = period
        self.users = users
