"""Init command configuration building (≤100 lines)."""
from typing import Any
import yaml
import click
from src.infrastructure.cli.user_parser import parse_users, parse_user_list
from src.services.core.validation import ValidationService

validator = ValidationService()


def build_and_validate_config(params, cmp_params, jira_url) -> Any:
    """Build and validate configuration."""
    config = build_config(params, cmp_params, jira_url)
    validate_and_save(config)
    return config


def build_config(params, cmp_params, jira_url) -> Any:
    """Build configuration dict."""
    parsed_users = parse_users(params.users, params.period)
    comparison_lists = parse_comparison_lists(cmp_params)
    return create_config_dict(params, parsed_users, comparison_lists)


def parse_comparison_lists(cmp_params) -> Any:
    """Parse all comparison lists."""
    return {
        'pr': parse_user_list(cmp_params.pr_compare),
        'jira': parse_user_list(cmp_params.jira_compare),
        'ranking': parse_user_list(cmp_params.ranking)
    }


def create_config_dict(params, parsed_users, comparison_lists) -> Any:
    """Create configuration dictionary."""
    return {'repo': params.repo, 'period': params.period, 'users': parsed_users, 'pr_comparison': comparison_lists['pr'], 'jira_comparison': comparison_lists['jira'], 'ranking': comparison_lists['ranking']}


def validate_and_save(config) -> Any:
    """Validate and save configuration."""
    validator.validate_repo(config['repo'])
    for user in config['users']:
        validator.validate_username(user['username'])
    save_config(config)


def save_config(config) -> Any:
    """Save configuration to file."""
    with open('toolkit.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    click.echo(f"✅ Config saved to toolkit.yaml")
