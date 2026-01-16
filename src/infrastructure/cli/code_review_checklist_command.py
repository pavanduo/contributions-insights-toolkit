"""Checklist CLI command."""
import click
from pathlib import Path
from src.services.core.validation import ValidationService
from .orchestrator_loader import load_orchestrator

@click.command(name="generate-pre-checks")
@click.argument('username')
@click.option('--auto-install', is_flag=True, help='Skip install prompt')
def generate_pre_checks(username: str, auto_install: bool) -> None:
    """Generate pre-commit checklist using AI-powered workflow."""
    ValidationService.validate_username(username)
    path = load_orchestrator().generate_checklist(username)
    _handle_result(path, username, auto_install)

def _handle_result(path: str, username: str, auto_install: bool) -> None:
    """Handle checklist generation result."""
    if path and Path(path).exists():
        _show_result(path)
        if not auto_install:
            _offer_install(username)
    else:
        _show_guide()

def _show_result(path: str) -> None:
    """Show checklist generation result."""
    click.echo("")
    click.echo("━" * 60)
    click.echo(f"✅ Checklist generated: {path}")
    click.echo("━" * 60)

def _show_guide() -> None:
    """Show checklist generation guide."""
    click.echo("\n💡 Follow the steps above to generate your checklist!")
    click.echo("📚 Full guide: docs/guides/team_workflow.md")

def _offer_install(username: str) -> None:
    """Offer to install hook interactively."""
    _show_install_prompt()
    if not click.confirm("Install hook now?", default=True):
        click.echo("\nℹ️  To install later: ./scripts/pre_checks/install_private_hook.sh")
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

def _build_install_env(username: str, repo_path: str) -> dict:
    """Build environment for installation script."""
    import os
    return {**os.environ, 'TARGET_REPO': os.path.expanduser(repo_path), 'USERNAME': username}


def _execute_install_script(env: dict) -> str:
    """Execute installation script and return output."""
    import subprocess
    result = subprocess.run(
        ['./scripts/pre_checks/install_private_hook.sh'],
        env=env,
        capture_output=True,
        text=True
    )
    return result.stdout if result.returncode == 0 else f"❌ Failed: {result.stderr}"


def _run_install(username: str, repo_path: str) -> None:
    """Run installation script. SLAP: build env → execute → output."""
    click.echo("\n🔧 Installing private hook...")
    try:
        env = _build_install_env(username, repo_path)
        output = _execute_install_script(env)
        click.echo(output)
    except Exception as e:
        click.echo(f"❌ Error: {e}\n\nℹ️  Install manually: ./scripts/pre_checks/install_private_hook.sh")
