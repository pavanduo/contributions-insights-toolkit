"""Init command - All methods ≤ 15 lines."""
from typing import Any, Dict, List, Optional
import click
import yaml
from pathlib import Path
from src.infrastructure.cli.user_parser import parse_users, parse_user_list
from src.services.core.validation import ValidationService
from src.infrastructure.exceptions import ValidationError, ToolkitError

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

def _build_and_validate_config(
    repo: str, 
    period: str, 
    users: tuple, 
    pr_compare: Optional[str], 
    jira_compare: Optional[str], 
    ranking: Optional[str], 
    jira_url: Optional[str]
) -> Dict[str, Any]:
    """Build and validate configuration."""
    config = _build_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url)
    _validate_and_save(config)
    return config

def _execute_and_complete(config: Dict[str, Any]) -> None:
    """Execute analysis and show completion."""
    _execute_analysis(config)
    click.echo("\n✅ Complete! Open output/index.html")

def _build_config(
    repo: str, 
    period: str, 
    users: tuple, 
    pr_compare: Optional[str], 
    jira_compare: Optional[str], 
    ranking: Optional[str], 
    jira_url: Optional[str]
) -> Dict[str, Any]:
    """Build configuration dict. SLAP: build and return."""
    parsed_users = parse_users(users, period)
    comparison_lists = _parse_comparison_lists(pr_compare, jira_compare, ranking)
    return _create_config_dict(repo, period, parsed_users, comparison_lists, jira_url)

def _parse_comparison_lists(
    pr_compare: Optional[str], 
    jira_compare: Optional[str], 
    ranking: Optional[str]
) -> Dict[str, List[str]]:
    """Parse all comparison lists."""
    return {
        'pr': parse_user_list(pr_compare), 
        'jira': parse_user_list(jira_compare), 
        'ranking': parse_user_list(ranking)
    }

def _create_config_dict(
    repo: str, 
    period: str, 
    parsed_users: List[Dict[str, Any]], 
    comparison_lists: Dict[str, List[str]], 
    jira_url: Optional[str]
) -> Dict[str, Any]:
    """Create configuration dictionary."""
    return {
        'repo': repo, 
        'period': period, 
        'users': parsed_users, 
        'pr_comparison': comparison_lists['pr'],
        'jira_comparison': comparison_lists['jira'], 
        'ranking': comparison_lists['ranking'], 
        'jira_url': jira_url
    }

def _validate_and_save(config: Dict[str, Any]) -> None:
    """Validate and save configuration."""
    validator.validate_repo(config['repo'])
    for user in config['users']:
        validator.validate_username(user['username'])
    _save_config(config)

def _save_config(config: Dict[str, Any]) -> None:
    """Save configuration to file."""
    with open('toolkit.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    click.echo(f"✅ Config saved to toolkit.yaml")

def _execute_analysis(config: Dict[str, Any]) -> None:
    """Execute the analysis. SLAP: init, process, finalize."""
    orch = _create_orchestrator(config['repo'])
    _process_all_users(orch, config['users'])
    _finalize_analysis(orch, config)

def _create_orchestrator(repo: str) -> Any:
    """Create orchestrator instance."""
    from src.services.core.orchestrator import Orchestrator
    return Orchestrator(repo)

def _process_all_users(orch: Any, users: List[Dict[str, Any]]) -> None:
    """Process all users."""
    for user_cfg in users:
        click.echo(f"\n{'='*60}\nProcessing {user_cfg['username']}...\n{'='*60}")
        analysis = orch.run_pr_analysis(user_cfg['username'], user_cfg['start_date'], user_cfg.get('end_date'))
        orch.generate_pr_listing(user_cfg['username'])

def _finalize_analysis(orch: Any, config: Dict[str, Any]) -> None:
    """Finalize analysis with comparisons."""
    if config.get('pr_comparison'):
        orch.generate_pr_comparison(config['pr_comparison'])
    orch.generate_home_page(config['users'][0]['username'])
