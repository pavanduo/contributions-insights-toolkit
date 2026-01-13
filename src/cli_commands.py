"""CLI Commands - Main entry point."""
import click
from src.domain.models.init_config import InitConfig
from src.cli.breakdown_commands import pr_breakdown, code_review
from src.cli.code_review_checklist_command import code_review_checklist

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

# Register commands
cli.add_command(pr_breakdown)
cli.add_command(code_review)
cli.add_command(code_review_checklist)

if __name__ == '__main__':
    cli()
