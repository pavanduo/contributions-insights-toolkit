"""Init command - All methods ≤ 15 lines."""

import click
import yaml
from pathlib import Path
from src.cli.user_parser import parse_users, parse_user_list
from src.services.validation import ValidationService
from src.exceptions import ValidationError, ToolkitError

validator = ValidationService()

@click.command()
@click.argument('repo')
@click.option('--period', default='26W', help='Analysis period')
@click.option('--user', 'users', multiple=True, required=True, help='User config')
@click.option('--pr-compare', help='Users to compare PRs')
@click.option('--jira-compare', help='Users to compare Jira')
@click.option('--ranking', help='Users for ranking')
@click.option('--jira-url', help='Jira base URL')
def init(repo, period, users, pr_compare, jira_compare, ranking, jira_url) -> None:
    """Initialize complete analysis."""
    try:
        config = _build_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url)
        _validate_and_save(config)
        _execute_analysis(config)
        click.echo("\n✅ Complete! Open output/index.html")
    except (ValidationError, ToolkitError) as e:
        click.echo(f"❌ {e.message}", err=True)
        raise SystemExit(1)

def _build_config(repo, period, users, pr_compare, jira_compare, ranking, jira_url):
    """Build configuration dict. SLAP: build and return."""
    parsed_users = parse_users(users, period)
    comparison_lists = _parse_comparison_lists(pr_compare, jira_compare, ranking)
    return _create_config_dict(repo, period, parsed_users, comparison_lists, jira_url)

def _parse_comparison_lists(pr_compare, jira_compare, ranking):
    """Parse all comparison lists."""
    return {
        'pr': parse_user_list(pr_compare),
        'jira': parse_user_list(jira_compare),
        'ranking': parse_user_list(ranking)
    }

def _create_config_dict(repo, period, parsed_users, comparison_lists, jira_url):
    """Create configuration dictionary."""
    return {
        'repo': repo,
        'default_period': period,
        'users': parsed_users,
        'pr_comparison': comparison_lists['pr'],
        'jira_comparison': comparison_lists['jira'],
        'ranking_users': comparison_lists['ranking'],
        'jira_base_url': jira_url
    }

def _validate_and_save(config):
    """Validate and save configuration."""
    _validate_config(config)
    _save_config(config)

def _validate_config(config):
    """Validate all configuration."""
    validator.validate_repo(config['repo'])
    _validate_users(config['users'])
    _validate_comparison_users(config)

def _validate_users(user_configs):
    """Validate user configurations."""
    for user in user_configs:
        validator.validate_username(user['username'])
        if 'start_date' in user:
            validator.validate_date(user['start_date'])

def _validate_comparison_users(config):
    """Validate comparison user lists."""
    all_users = config['pr_comparison'] + config['jira_comparison'] + config['ranking_users']
    for user in all_users:
        validator.validate_username(user)

def _save_config(config):
    """Save configuration to file."""
    config_file = Path('.toolkit-config.yaml')
    with open(config_file, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    click.echo(f"💾 Saved to {config_file}")

def _execute_analysis(config):
    """Execute complete analysis workflow."""
    from src.services.orchestrator import Orchestrator
    click.echo("\n🚀 Starting analysis...")
    orchestrator = Orchestrator(config['repo'])
    orchestrator.run_complete_analysis(config)
