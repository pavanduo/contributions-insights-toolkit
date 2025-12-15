"""CLI Commands."""
import click
from pathlib import Path
from src.services.orchestrator import Orchestrator
from src.services.validation import ValidationService
from src.domain.models.orchestrator_config import OrchestratorConfig
from src.domain.models.init_config import InitConfig

@click.group()
def cli() -> None:
    """Contributions Insights Toolkit."""
    pass

@cli.command()
@click.argument('repo')
@click.option('--period', default='26W')
@click.option('--user', '-u', 'users', multiple=True)
@click.option('--pr-compare')
@click.option('--jira-compare')
@click.option('--ranking')
@click.option('--email')
@click.option('--token')
@click.option('--jira-url', default='https://duolingo.atlassian.net')
def init(repo, period, users, pr_compare, jira_compare, ranking, email, token, jira_url) -> None:
    """Initialize analysis."""
    from src.cli.init_command import init as init_impl
    config = InitConfig(repo, period, users, pr_compare, jira_compare, ranking, email, token, jira_url)
    init_impl(config)

@cli.command()
@click.argument('username')
def checklist(username: str) -> None:
    """Generate checklist."""
    ValidationService.validate_username(username)
    path = _load_orch().generate_checklist(username)
    click.echo(f"✅ {path}")

def _load_orch() -> Orchestrator:
    """Load orchestrator."""
    import yaml
    config = Path('.toolkit-config.yaml')
    if not config.exists():
        raise FileNotFoundError("Run 'toolkit init' first")
    with open(config) as f:
        data = yaml.safe_load(f)
    return Orchestrator(OrchestratorConfig(repo=data['repo'], data_dir=data.get('data_dir', 'data'), output_dir=data.get('output_dir', 'output')))

if __name__ == '__main__':
    cli()
