"""CLI Commands - Main entry point."""
import click
from src.domain.models.init_config import InitConfig
from src.infrastructure.cli.pr_analyzer_commands import analyze_prs, analyze_reviews
from src.infrastructure.cli.code_review_checklist_command import generate_pre_checks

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
    from src.infrastructure.cli.init_command import init as init_impl
    config = InitConfig(repo, period, users, pr_compare, jira_compare, ranking, email, token, jira_url)
    init_impl(config)

# Register commands
cli.add_command(analyze_prs)
cli.add_command(analyze_reviews)
cli.add_command(generate_pre_checks)

if __name__ == '__main__':
    cli()
