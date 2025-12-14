"""Run command - All methods ≤ 15 lines."""
from typing import Any, Dict, List
import click
import yaml
from pathlib import Path
from src.services.validation import ValidationService
from src.exceptions import ValidationError, ToolkitError
from src.domain.models.fetch_options import FetchOptions

validator = ValidationService()

@click.command()
def run() -> None:
    """Run analysis using saved configuration. SLAP: load, execute, complete."""
    _run_with_error_handling()

def _run_with_error_handling() -> None:
    """Run with comprehensive error handling."""
    try:
        config = _load_and_validate_config()
        _execute_analysis(config)
        click.echo("\n✅ Complete! Open output/index.html")
    except FileNotFoundError:
        _handle_missing_config()
    except (ValidationError, ToolkitError) as e:
        _handle_error(e)

def _load_and_validate_config() -> Dict[str, Any]:
    """Load and validate configuration."""
    config = _load_config()
    _validate_config(config)
    return config

def _handle_missing_config() -> None:
    """Handle missing config file error."""
    click.echo("❌ No config found. Run 'toolkit init' first.", err=True)
    raise SystemExit(1)

def _handle_error(e: Exception) -> None:
    """Handle validation/toolkit errors."""
    click.echo(f"❌ {e.message}", err=True)
    raise SystemExit(1)

def _load_config() -> Dict[str, Any]:
    """Load configuration from file."""
    config_path = Path('toolkit.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def _validate_config(config: Dict[str, Any]) -> None:
    """Validate configuration."""
    validator.validate_repo(config['repo'])
    for user in config['users']:
        validator.validate_username(user['username'])

def _execute_analysis(config: Dict[str, Any]) -> None:
    """Execute analysis workflow. SLAP: init, process users, finalize."""
    orch = _create_orchestrator(config['repo'])
    _process_all_users(orch, config['users'])
    _finalize_analysis(orch, config)

def _create_orchestrator(repo: str) -> Any:
    """Create orchestrator instance."""
    from src.services.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig
    return Orchestrator(OrchestratorConfig(repo=repo))

def _process_all_users(orch: Any, users: List[Dict[str, Any]]) -> None:
    """Process all users."""
    for user_cfg in users:
        options = FetchOptions(since_date=user_cfg['start_date'])
        analysis = orch.run_pr_analysis(user_cfg['username'], options)
        orch.generate_pr_breakdown(user_cfg['username'])

def _finalize_analysis(orch: Any, config: Dict[str, Any]) -> None:
    """Finalize analysis with comparisons."""
    if config.get('pr_comparison'):
        orch.generate_pr_comparison(config['pr_comparison'])
    orch.generate_home_page(config['users'][0]['username'])
