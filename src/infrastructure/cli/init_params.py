"""Parameter objects for init command (Parameter Object pattern)."""


class InitParams:
    """Parameter object for init command (≤3 params via Parameter Object)."""
    def __init__(self, repo, period, users):
        self.repo = repo
        self.period = period
        self.users = users


class ComparisonParams:
    """Parameter object for comparison lists (≤3 params via Parameter Object)."""
    def __init__(self, pr_compare, jira_compare, ranking):
        self.pr_compare = pr_compare
        self.jira_compare = jira_compare
        self.ranking = ranking
