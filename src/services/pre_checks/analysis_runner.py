"""Analysis runner helper - SLAP compliant."""

import click
from datetime import datetime, timedelta
from typing import Any, Dict


class AnalysisRunner:
    """Runs complete analysis workflow. All methods ≤5 lines."""
    
    def __init__(self, orchestrator: Any, config: Dict) -> None:
        self.orchestrator = orchestrator
        self.config = config
    
    def run_complete_analysis(self) -> dict:
        """Run complete analysis for all users."""
        self._log_period()
        self._analyze_all_users()
        self._generate_dashboards()
    
    # Private helpers
    
    def _log_period(self) -> None:
        """Log analysis period."""
        click.echo(f"📅 Period: {self.config['default_period']}")
    
    def _analyze_all_users(self) -> None:
        """Analyze all configured users."""
        for user_config in self.config['users']:
            self._analyze_user(user_config)
    
    def _analyze_user(self, user_config: Dict) -> None:
        """Analyze single user."""
        username = user_config['username']
        period = user_config['period']
        
        if 'start_pr' in user_config:
            self._analyze_from_pr(username, user_config['start_pr'], period)
        else:
            self._analyze_from_date(username, user_config['start_date'], period)
    
    def _analyze_from_pr(self, username: str, start_pr: int, period: str) -> None:
        """Analyze from PR number."""
        click.echo(f"\n📊 {username} (from PR #{start_pr}, {period})")
        self.orchestrator.run_pr_analysis_from_pr(username, start_pr, period)
    
    def _analyze_from_date(self, username: str, start_date: str, period: str) -> None:
        """Analyze from date."""
        click.echo(f"\n📊 {username} (from {start_date}, {period})")
        self.orchestrator.run_pr_analysis_with_period(username, start_date, period)
    
    def _generate_dashboards(self) -> None:
        """Generate all dashboards."""
        click.echo("\n📈 Generating dashboards...")
        self.orchestrator.generate_all_dashboards(self.config)


# Module-level function

def calculate_end_date(start_date, period) -> str:
    """Calculate end date from start + period."""
    start = _parse_date(start_date)
    delta = _parse_period(period)
    end = start + delta
    return _format_date(end)


# Private helpers for calculate_end_date

def _parse_date(date_string: str) -> datetime:
    """Parse date string."""
    return datetime.strptime(date_string, '%Y-%m-%d')

def _parse_period(period: str) -> timedelta:
    """Parse period string to timedelta."""
    if period.endswith('W'):
        return timedelta(weeks=int(period[:-1]))
    if period.endswith('M'):
        return timedelta(days=int(period[:-1]) * 30)
    raise ValueError(f"Invalid period: {period}")

def _format_date(date: datetime) -> str:
    """Format date as string."""
    return date.strftime('%Y-%m-%d')
