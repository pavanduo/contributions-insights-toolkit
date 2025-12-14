"""CLI Command Definitions - Delegates to src/cli modules"""
from typing import Any, Optional
import click
from src.cli.init_command import InitCommand
from src.cli.run_command import RunCommand
from src.exceptions import ValidationError
from src.domain.models.jira_credentials import JiraCredentials
from src.domain.models.fetch_options import FetchOptions
from src.domain.models.init_config import InitConfig
@click.group()
@click.version_option()
def cli() -> None:
    """Contributions Insights Toolkit - PR & Code Review Analytics."""
    pass
@cli.command()
@click.argument('repo')
@click.option('--period', default='26W', help='Analysis period (e.g., 26W, 52W, 12M)')
@click.option('--user', 'users', multiple=True, required=True, help='User config: username:start-date or username:pr=123')
@click.option('--pr-compare', help='PR comparison users (comma-separated)')
@click.option('--jira-compare', help='Jira comparison users (comma-separated)')
@click.option('--ranking', help='Ranking users (comma-separated)')
@click.option('--jira-url', help='Jira base URL')
def init(repo, period, users, pr_compare, jira_compare, ranking, jira_url) -> None:
    """Initialize complete analysis."""
    cmd.execute(repo, period, users, pr_compare, jira_compare, ranking, jira_url)
@cli.command()
def run() -> None:
    """Re-run analysis from saved config."""
    cmd = RunCommand()
@cli.command()
@click.argument('repo')
@click.argument('username')
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
@click.option('--from-pr', type=int, help='Start from PR number')
@click.option('--to-pr', type=int, help='End at PR number')
@click.option('--email', help='Jira email')
@click.option('--token', help='Jira API token')
@click.option('--jira-url', help='Jira base URL')
def analyze(repo, username, start_date, end_date, from_pr, to_pr, email, token, jira_url) -> None:
    """Analyze single user's PRs."""
    try:
        _validate_inputs(repo, username, start_date, end_date)
        _run_analysis(repo, username, start_date, end_date, from_pr, to_pr, email, token, jira_url)
    except ValidationError as e:
        _handle_analyze_error(e)

def _handle_analyze_error(e) -> None:
    """Handle analyze command error."""
    click.echo(f"❌ {e.message}", err=True)
    raise click.Abort()
def _validate_inputs(repo: str, username: str, start_date: Optional[str], end_date: Optional[str]) -> None:
    """Validate all inputs. SLAP: validate each field."""
    _validate_repo_and_username(repo, username)
    _validate_dates(start_date, end_date)

def _validate_repo_and_username(repo: str, username: str) -> None:
    """Validate repository and username."""
    from src.services.validation import ValidationService
    validator = ValidationService()
    validator.validate_repo(repo)
    validator.validate_username(username)

def _validate_dates(start_date: Optional[str], end_date: Optional[str]) -> None:
    """Validate dates if provided."""
    from src.services.validation import ValidationService
    validator = ValidationService()
    if start_date:
        validator.validate_date(start_date)
    if end_date:
        validator.validate_date(end_date)

def _create_orchestrator(repo: str) -> Any:
    """Create orchestrator instance."""
    from src.services.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig
    return Orchestrator(OrchestratorConfig(repo=repo))

def _run_analysis(repo: str, username: str, start_date: Optional[str], end_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int], email: Optional[str], token: Optional[str], jira_url: Optional[str]) -> None:
    """Run analysis workflow."""
    orch = _create_orchestrator(repo)
    _execute_analysis(orch, username, start_date, end_date, from_pr, to_pr, email, token, jira_url)
    click.echo("\n✅ Complete! Check output directory.")
def _execute_analysis(orch: Any, username: str, start_date: Optional[str], end_date: Optional[str], from_pr: Optional[int], to_pr: Optional[int], email: Optional[str], token: Optional[str], jira_url: Optional[str]) -> None:
    """Execute analysis workflow."""
    options = FetchOptions(since_date=start_date, from_pr=from_pr, to_pr=to_pr)
    orch.run_pr_analysis(username, options)
    _run_jira_if_provided(orch, username, email, token, jira_url)
    _generate_all_dashboards(orch, username)
def _run_jira_if_provided(orch: Any, username: str, email: Optional[str], token: Optional[str], jira_url: Optional[str]) -> None:
    """Run Jira analysis if credentials provided. Uncle Bob: extract credentials object."""
    if email and token and jira_url:
        credentials = JiraCredentials(username=username, email=email, api_token=token, base_url=jira_url)
        orch.run_jira_analysis(credentials)
def _generate_all_dashboards(orch: Any, username: str) -> None:
    """Generate all dashboards."""
    orch.generate_pr_breakdown(username)
    orch.generate_code_review_analysis(username)
if __name__ == '__main__':
    cli()
