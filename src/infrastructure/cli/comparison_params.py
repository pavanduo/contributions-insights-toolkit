"""Parameter object for comparison lists (Parameter Object pattern)."""


class ComparisonParams:
    """Parameter object for comparison lists (≤3 params via Parameter Object)."""
    def __init__(self, pr_compare, jira_compare, ranking):
        self.pr_compare = pr_compare
        self.jira_compare = jira_compare
        self.ranking = ranking
