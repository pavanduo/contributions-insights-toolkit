"""PR Listing and Code Review CLI commands."""
import click
from pathlib import Path
from src.services.core.validation import ValidationService
from .orchestrator_loader import load_orchestrator

@click.command('analyse-prs')
@click.argument('username')
def analyse_prs(username: str) -> None:
    """Analyse PR feedback received from code reviews."""
    ValidationService.validate_username(username)
    click.echo(f"\n📊 Analysing PRs for {username}...")
    _try_generate_pr_analyser(username)

@click.command('analyze-reviews')
@click.argument('username')
def analyze_reviews(username: str) -> None:
    """Analyze code review patterns by category."""
    ValidationService.validate_username(username)
    click.echo(f"\n📝 Analyzing code reviews for {username}...")
    _try_generate_code_review(username)

def _try_generate_pr_analyser(username: str) -> None:
    """Try to generate PR listing, handle errors."""
    try:
        load_orchestrator().generate_pr_analyser(username)
        _show_pr_analyser_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_pr_analyser_result(username: str) -> None:
    """Show PR listing generation result."""
    output_path = Path('output') / username / 'pr_analyser.html'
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
