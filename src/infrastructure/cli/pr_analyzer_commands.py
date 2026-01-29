"""PR Analyzer and Code Review CLI commands."""
import click
from pathlib import Path
from src.services.core.validation import ValidationService
from .orchestrator_loader import load_orchestrator

@click.command('analyze-prs')
@click.argument('username')
def analyze_prs(username: str) -> None:
    """Analyze PR feedback received from code reviews."""
    ValidationService.validate_username(username)
    click.echo(f"\n📊 Analyzing PRs for {username}...")
    _try_generate_pr_analyzer(username)

@click.command('analyze-reviews')
@click.argument('username')
def analyze_reviews(username: str) -> None:
    """Analyze code review patterns by category."""
    ValidationService.validate_username(username)
    click.echo(f"\n📝 Analyzing code reviews for {username}...")
    _try_generate_code_review(username)

def _try_generate_pr_analyzer(username: str) -> None:
    """Try to generate PR analysis, handle errors."""
    try:
        load_orchestrator().generate_pr_analyzer(username)
        _show_pr_analyzer_result(username)
    except FileNotFoundError as e:
        _show_init_error(e, username)

def _show_pr_analyzer_result(username: str) -> None:
    """Show PR analysis generation result."""
    output_path = Path('output') / username / 'pr_analyzer.html'
    if output_path.exists():
        click.echo(f"✅ PR analysis generated: {output_path}")
    else:
        click.echo("❌ Failed to generate PR analysis")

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
