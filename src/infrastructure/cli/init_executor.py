"""Init command execution logic (≤100 lines)."""
from typing import Any, Dict, List
import click


def execute_analysis(config) -> Any:
    """Execute the analysis."""
    orch = _create_orchestrator(config['repo'])
    _process_all_users(orch, config['users'])
    _finalize_analysis(orch, config)


def _create_orchestrator(repo) -> Any:
    """Create orchestrator instance."""
    from src.services.core.orchestrator import Orchestrator
    return Orchestrator(repo)


def _process_all_users(orch, users) -> Any:
    """Process all users."""
    for user_cfg in users:
        click.echo(f"\n{'='*60}\nProcessing {user_cfg['username']}...\n{'='*60}")
        orch.run_pr_analysis(user_cfg['username'], user_cfg['start_date'], user_cfg.get('end_date'))
        orch.generate_pr_analyzer(user_cfg['username'])


def _finalize_analysis(orch, config) -> Any:
    """Finalize analysis with comparisons."""
    if config.get('pr_comparison'):
        orch.generate_pr_comparison(config['pr_comparison'])
    orch.generate_home_page(config['users'][0]['username'])
