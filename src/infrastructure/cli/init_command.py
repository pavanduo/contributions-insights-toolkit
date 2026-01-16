"""Init command (≤100 lines)."""
from typing import Any
import click
from src.infrastructure.exceptions import ValidationError, ToolkitError
from .init_params import InitParams
from .comparison_params import ComparisonParams


def _build_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url) -> Any:
    """Build and validate config from parameters."""
    from .init_config_builder import build_and_validate_config
    return build_and_validate_config(InitParams(repo, period, users), ComparisonParams(pr_compare, jira_compare, ranking), jira_url)

@click.command()
@click.argument('repo')
@click.option('--period', default='26W', help='Analysis period')
@click.option('--user', 'users', multiple=True, required=True, help='User config')
@click.option('--pr-compare', help='Users to compare PRs')
@click.option('--jira-compare', help='Users to compare Jira')
@click.option('--ranking', help='Users for ranking')
@click.option('--jira-url', help='Jira base URL')
def init(repo, period, users, pr_compare, jira_compare, ranking, jira_url) -> Any:
    """Initialize complete analysis."""
    try:
        _execute_and_complete(_build_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url))
    except (ValidationError, ToolkitError) as e:
        _handle_init_error(e)


def _handle_init_error(e) -> Any:
    """Handle initialization error."""
    click.echo(f"❌ {e.message}", err=True)
    raise SystemExit(1)


def _execute_and_complete(config) -> Any:
    """Execute analysis and show completion."""
    from .init_executor import execute_analysis
    execute_analysis(config)
    click.echo("\n✅ Complete! Open output/index.html")
