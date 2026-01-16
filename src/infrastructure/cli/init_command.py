"""Init command (≤100 lines)."""
import click
from src.infrastructure.exceptions import ValidationError, ToolkitError


class _InitParams:
    """Parameter object for init command (≤3 params via Parameter Object)."""
    def __init__(self, repo, period, users):
        self.repo = repo
        self.period = period
        self.users = users


class _ComparisonParams:
    """Parameter object for comparison lists (≤3 params via Parameter Object)."""
    def __init__(self, pr_compare, jira_compare, ranking):
        self.pr_compare = pr_compare
        self.jira_compare = jira_compare
        self.ranking = ranking


@click.command()
@click.argument('repo')
@click.option('--period', default='26W', help='Analysis period')
@click.option('--user', 'users', multiple=True, required=True, help='User config')
@click.option('--pr-compare', help='Users to compare PRs')
@click.option('--jira-compare', help='Users to compare Jira')
@click.option('--ranking', help='Users for ranking')
@click.option('--jira-url', help='Jira base URL')
def init(repo, period, users, pr_compare, jira_compare, ranking, jira_url):
    """Initialize complete analysis."""
    try:
        params = _InitParams(repo, period, users)
        cmp_params = _ComparisonParams(pr_compare, jira_compare, ranking)
        from .init_config_builder import build_and_validate_config
        config = build_and_validate_config(params, cmp_params, jira_url)
        _execute_and_complete(config)
    except (ValidationError, ToolkitError) as e:
        _handle_init_error(e)


def _handle_init_error(e):
    """Handle initialization error."""
    click.echo(f"❌ {e.message}", err=True)
    raise SystemExit(1)


def _execute_and_complete(config):
    """Execute analysis and show completion."""
    from .init_executor import execute_analysis
    execute_analysis(config)
    click.echo("\n✅ Complete! Open output/index.html")
