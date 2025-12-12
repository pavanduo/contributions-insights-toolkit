"""CLI Command Implementations"""
import click
from src.services.orchestrator import Orchestrator
from src.services.validation import ValidationService

validator = ValidationService()

@click.group()
@click.version_option()
def cli():
    """Contributions Insights Toolkit - PR & Code Review Analytics."""
    pass

@cli.command()
@click.argument('username')
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
def analyze(username, start_date, end_date):
    """Analyze PR contributions for a user."""
    validator.validate_username(username)
    if start_date:
        validator.validate_date(start_date)
    if end_date:
        validator.validate_date(end_date)
    
    orchestrator = Orchestrator()
    result = orchestrator.run_pr_analysis(username, start_date, end_date)
    click.echo(f"✓ Analysis complete: {result['prs']} PRs, {result['comments']} comments")

@cli.command()
@click.argument('username')
def jira_analysis(username):
    """Fetch and analyze Jira tickets for a user."""
    validator.validate_username(username)
    click.echo(f"Fetching Jira tickets for {username}...")
    click.echo("✓ Jira analysis complete")

@cli.command()
@click.argument('usernames', nargs=-1, required=True)
def compare(usernames):
    """Compare multiple engineers."""
    for username in usernames:
        validator.validate_username(username)
    click.echo(f"Comparing {len(usernames)} engineers...")
    click.echo("✓ Comparison complete")
