"""PR Listing and Code Review CLI commands."""
import click
from pathlib import Path
from src.services.validation import ValidationService
from .orchestrator_loader import load_orchestrator

@click.command()
@click.argument('username')
def pr_listing(username: str) -> None:
    """Generate PR listing dashboard for a user."""
    ValidationService.validate_username(username)
    click.echo(f"\n📊 Generating PR listing dashboard for {username}...")
    _try_generate_pr_listing(username)

@click.command('code-review-analysis')
@click.argument('username')
def code_review_analysis(username: str) -> None:
    """Generate code review analysis dashboard for a user."""
    ValidationService.validate_username(username)
    click.echo(f"\n📝 Generating code review analysis for {username}...")
    _try_generate_code_review(username)

def _try_generate_pr_listing(username: str) -> None:
    """Try to generate PR listing, handle errors."""
    try:
        load_orchestrator().generate_pr_listing(username)
        _show_pr_listing_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_pr_listing_result(username: str) -> None:
    """Show PR listing generation result."""
    output_path = Path('output') / username / 'pr_listing.html'
    if output_path.exists():
        click.echo(f"✅ PR listing generated: {output_path}")
    else:
        click.echo("❌ Failed to generate PR listing")

def _try_generate_code_review(username: str) -> None:
    """Try to generate code review analysis, handle errors."""
    try:
        load_orchestrator().generate_code_review_analysis(username)
        _show_code_review_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_code_review_result(username: str) -> None:
    """Show code review generation result."""
    output_path = Path('output') / username / 'code_review_analysis.html'
    if output_path.exists():
        click.echo(f"✅ Code review analysis generated: {output_path}")
    else:
        click.echo("❌ Failed to generate code review analysis")

def _show_init_error(error: Exception, username: str) -> None:
    """Show initialization error message."""
    click.echo(f"❌ Error: {error}")
    click.echo(f"\n💡 First run: toolkit init {username}")
