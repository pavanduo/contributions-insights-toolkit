"""Run command - All methods ≤ 15 lines."""
import click
import yaml
from pathlib import Path
from src.services.validation import ValidationService
from src.exceptions import ValidationError, ToolkitError

validator = ValidationService()

@click.command()
def run() -> None:
    """Run analysis using saved configuration. SLAP: load, execute, complete."""
    try:
        config = _load_and_validate_config()
        _execute_analysis(config)
        click.echo("\n✅ Complete! Open output/index.html")
    except FileNotFoundError:
        _handle_missing_config()
    except (ValidationError, ToolkitError) as e:
        _handle_error(e)

def _load_and_validate_config():
    """Load and validate configuration."""
    config = _load_config()
    _validate_config(config)
    return config

def _handle_missing_config():
    """Handle missing config file error."""
    click.echo("❌ No config found. Run 'toolkit init' first.", err=True)
    raise SystemExit(1)

def _handle_error(e):
    """Handle validation/toolkit errors."""
    click.echo(f"❌ {e.message}", err=True)
    raise SystemExit(1)

def _load_config():
    """Load configuration from file."""
    config_path = Path('toolkit.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def _validate_config(config):
    """Validate configuration."""
    validator.validate_repo(config['repo'])
    for user in config['users']:
        validator.validate_username(user['username'])

def _execute_analysis(config):
    """Execute analysis workflow."""
    from src.services.orchestrator import Orchestrator
    orch = Orchestrator(config['repo'])
    for user_cfg in config['users']:
        analysis = orch.run_pr_analysis(
            user_cfg['username'],
            user_cfg['start_date'],
            user_cfg.get('end_date')
        )
        orch.generate_pr_breakdown(user_cfg['username'])
    if config.get('pr_comparison'):
        orch.generate_pr_comparison(config['pr_comparison'])
    orch.generate_home_page(config['users'][0]['username'])
