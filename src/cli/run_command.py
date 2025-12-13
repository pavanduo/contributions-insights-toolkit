"""Run command - All methods ≤ 15 lines."""

import click
import yaml
from pathlib import Path
from src.services.validation import ValidationService
from src.exceptions import ValidationError, ToolkitError

validator = ValidationService()

@click.command()
def run() -> None:
    """Run analysis using saved configuration."""
    try:
        config = _load_config()
        _validate_config(config)
        _execute_analysis(config)
        click.echo("\n✅ Complete! Open output/index.html")
    except FileNotFoundError:
        click.echo("❌ No config found. Run 'toolkit init' first.", err=True)
        raise SystemExit(1)
    except (ValidationError, ToolkitError) as e:
        click.echo(f"❌ {e.message}", err=True)
        raise SystemExit(1)

def _load_config():
    """Load configuration from file."""
    config_file = Path('.toolkit-config.yaml')
    with open(config_file) as f:
        return yaml.safe_load(f)

def _validate_config(config):
    """Validate configuration."""
    validator.validate_repo(config['repo'])
    for user in config['users']:
        validator.validate_username(user['username'])

def _execute_analysis(config):
    """Execute analysis workflow."""
    from src.services.orchestrator import Orchestrator
    click.echo("\n🚀 Re-running analysis...")
    orchestrator = Orchestrator(config['repo'])
    orchestrator.run_complete_analysis(config)
