"""Init command - All methods ≤ 15 lines."""
from typing import Any, Dict, List, Optional
import click
import yaml
from pathlib import Path
from src.cli.user_parser import parse_users, parse_user_list
from src.services.validation import ValidationService
from src.exceptions import ValidationError, ToolkitError
from src.domain.models.fetch_options import FetchOptions
from src.domain.models.init_config import InitConfig

validator = ValidationService()

@click.command()
@click.argument('repo')
@click.option('--period', default='26W', help='Analysis period')
@click.option('--user', 'users', multiple=True, required=True, help='User config')
@click.option('--pr-compare', help='Users to compare PRs')
@click.option('--jira-compare', help='Users to compare Jira')
@click.option('--ranking', help='Users for ranking')
@click.option('--jira-url', help='Jira base URL')
def init(repo, period, users, pr_compare, jira_compare, ranking, jira_url) -> None:
    """Initialize complete analysis. SLAP: build, validate, execute."""
    try:
        config = _build_and_validate_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url)
        _execute_and_complete(config)
    except (ValidationError, ToolkitError) as e:
        _handle_init_error(e)

def _handle_init_error(e: Exception) -> None:
    """Handle initialization error."""
    click.echo(f"❌ {e.message}", err=True)
    raise SystemExit(1)

def _build_init_config(repo: str, period: str, users: tuple, pr_compare: Optional[str], jira_compare: Optional[str], ranking: Optional[str], jira_url: Optional[str]) -> InitConfig:
    """Build InitConfig object. Uncle Bob: reduce 7 params to 1 object."""
    parsed_users = parse_users(users, period)
    comparison_lists = _parse_comparison_lists(pr_compare, jira_compare, ranking)
    config = InitConfig(repo, period, parsed_users, comparison_lists['pr'], comparison_lists['jira'], comparison_lists['ranking'], jira_url)
    _validate_config(config)
    return config

def _execute_and_complete(config: InitConfig) -> None:
    """Execute analysis and show completion."""
    _execute_analysis(config)
    click.echo("\n✅ Complete! Open output/index.html")


def _parse_comparison_lists(pr_compare: Optional[str], jira_compare: Optional[str], ranking: Optional[str]) -> Dict[str, List[str]]:
    """Parse all comparison lists."""
    return {'pr': parse_user_list(pr_compare), 'jira': parse_user_list(jira_compare), 'ranking': parse_user_list(ranking)}



def _parse_comparison_lists(pr_compare: Optional[str], jira_compare: Optional[str], ranking: Optional[str]) -> Dict[str, List[str]]:
    """Parse comparison lists from CLI strings."""
    return {
        'pr': pr_compare.split(',') if pr_compare else [],
        'jira': jira_compare.split(',') if jira_compare else [],
        'ranking': ranking.split(',') if ranking else []
    }

def _validate_config(config: InitConfig) -> None:
    """Validate configuration."""
    validator.validate_repo(config.repo)
    for user in config.users:
        validator.validate_username(user['username'])

def _save_config(config: Dict[str, Any]) -> None:
    """Save configuration to file."""
    with open('toolkit.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    click.echo(f"✅ Config saved to toolkit.yaml")

def _execute_analysis(config: InitConfig) -> None:
    """Execute the analysis. SLAP: init, process, finalize."""
    orch = _create_orchestrator(config.repo)
    _process_all_users(orch, config.users)
    _finalize_analysis(orch, config)

def _create_orchestrator(repo: str) -> Any:
    """Create orchestrator instance."""
    from src.services.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig
    return Orchestrator(OrchestratorConfig(repo=repo))

def _process_all_users(orch: Any, users: List[Dict[str, Any]]) -> None:
    """Process all users."""
    for user_cfg in users:
        click.echo(f"\n{'='*60}\nProcessing {user_cfg['username']}...\n{'='*60}")
        options = FetchOptions(since_date=user_cfg['start_date'])
        analysis = orch.run_pr_analysis(user_cfg['username'], options)
        orch.generate_pr_breakdown(user_cfg['username'])

def _finalize_analysis(orch: Any, config: InitConfig) -> None:
    """Finalize analysis with comparisons."""
    if config.pr_comparison:
        orch.generate_pr_comparison(config.pr_comparison)
    orch.generate_home_page(config.users[0]['username'])
