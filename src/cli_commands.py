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
def pr_breakdown(username: str) -> None:
    """Generate PR breakdown dashboard for a user."""
    ValidationService.validate_username(username)
    click.echo(f"\n📊 Generating PR breakdown dashboard for {username}...")
    _try_generate_pr_breakdown(username)

@cli.command()
@click.argument('username')
def code_review(username: str) -> None:
    """Generate code review analysis dashboard for a user."""
    ValidationService.validate_username(username)
    click.echo(f"\n📝 Generating code review analysis for {username}...")
    _try_generate_code_review(username)

@cli.command()
@click.argument('username')
@click.option('--auto-install', is_flag=True, help='Skip install prompt')
def checklist(username: str, auto_install: bool) -> None:
    """Generate personal pre-commit checklist using AI-powered workflow."""
    ValidationService.validate_username(username)
    path = _load_orch().generate_checklist(username)
    _handle_checklist_result(path, username, auto_install)

def _try_generate_pr_breakdown(username: str) -> None:
    """Try to generate PR breakdown, handle errors."""
    try:
        _load_orch().generate_pr_breakdown(username)
        _show_pr_breakdown_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_pr_breakdown_result(username: str) -> None:
    """Show PR breakdown generation result."""
    output_path = Path('output') / username / 'pr_breakdown.html'
    if output_path.exists():
        click.echo(f"✅ PR breakdown generated: {output_path}")
    else:
        click.echo("❌ Failed to generate PR breakdown")

def _try_generate_code_review(username: str) -> None:
    """Try to generate code review analysis, handle errors."""
    try:
        _load_orch().generate_code_review_analysis(username)
        _show_code_review_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_code_review_result(username: str) -> None:
    """Show code review generation result."""
    output_path = Path('output') / 'analysis' / f'{username}_code_review_analysis.html'
    if output_path.exists():
        click.echo(f"✅ Code review analysis generated: {output_path}")
    else:
        click.echo("❌ Failed to generate code review analysis")

def _handle_checklist_result(path: str, username: str, auto_install: bool) -> None:
    """Handle checklist generation result."""
    if path and Path(path).exists():
        _show_checklist_result(path)
        if not auto_install:
            _offer_install(username)
    else:
        _show_checklist_guide()

def _show_checklist_guide() -> None:
    """Show checklist generation guide."""
    click.echo("\n💡 Follow the steps above to generate your checklist!")
    click.echo("📚 Full guide: docs/guides/team_workflow.md")

def _show_init_error(error: Exception, username: str) -> None:
    """Show initialization error message."""
    click.echo(f"❌ Error: {error}")
    click.echo(f"\n💡 First run: toolkit init {username}")

def _load_orch() -> Orchestrator:
    """Load orchestrator."""
    import yaml
    config = Path('.toolkit-config.yaml')
    if not config.exists():
        raise FileNotFoundError("Run 'toolkit init' first")
    with open(config) as f:
        data = yaml.safe_load(f)
    return Orchestrator(OrchestratorConfig(repo=data['repo'], data_dir=data.get('data_dir', 'data'), output_dir=data.get('output_dir', 'output')))

def _show_checklist_result(path: str) -> None:
    """Show checklist generation result."""
    click.echo("")
    click.echo("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    click.echo(f"✅ Checklist generated: {path}")
    click.echo("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

def _offer_install(username: str) -> None:
    """Offer to install hook interactively."""
    _show_install_prompt()
    if not click.confirm("Install hook now?", default=True):
        click.echo("\nℹ️  To install later: ./scripts/install_private_hook.sh")
        return
    repo_path = _get_repo_path()
    if _validate_repo(repo_path):
        _run_install(username, repo_path)

def _show_install_prompt() -> None:
    """Show install prompt message."""
    click.echo("\n🪝 Would you like to install this as a private pre-commit hook?")
    click.echo("   (Completely invisible to others, runs locally only)\n")

def _get_repo_path() -> str:
    """Get target repo path from user."""
    import os
    default = os.path.expanduser("~/Workspace/Android/duolingo-android")
    return click.prompt("\nEnter target repository path", default=default, type=str)

def _validate_repo(repo_path: str) -> bool:
    """Validate repo path."""
    import os
    repo_path = os.path.expanduser(repo_path)
    if not os.path.exists(os.path.join(repo_path, '.git')):
        click.echo(f"❌ Not a git repository: {repo_path}")
        return False
    return True

def _run_install(username: str, repo_path: str) -> None:
    """Run installation script."""
    import subprocess, os
    click.echo("\n🔧 Installing private hook...")
    try:
        result = subprocess.run(['./scripts/install_private_hook.sh'], env={**os.environ, 'TARGET_REPO': os.path.expanduser(repo_path), 'USERNAME': username}, capture_output=True, text=True)
        click.echo(result.stdout if result.returncode == 0 else f"❌ Failed: {result.stderr}")
    except Exception as e:
        click.echo(f"❌ Error: {e}\n\nℹ️  Install manually: ./scripts/install_private_hook.sh")

if __name__ == '__main__':
    cli()
