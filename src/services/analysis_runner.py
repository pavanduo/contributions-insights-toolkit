"""Analysis runner helper - All methods ≤ 15 lines."""

import click
from datetime import datetime, timedelta

class AnalysisRunner:
    """Runs complete analysis workflow."""
    
    def __init__(self, orchestrator, config):
        self.orchestrator = orchestrator
        self.config = config
    
    def run_complete_analysis(self) -> dict:
        """Run complete analysis for all users."""
        click.echo(f"📅 Period: {self.config['default_period']}")
        
        for user_config in self.config['users']:
            self._analyze_user(user_config)
        
        self._generate_dashboards()
    
    def _analyze_user(self, user_config):
        """Analyze single user."""
        username = user_config['username']
        period = user_config['period']
        
        if 'start_pr' in user_config:
            self._analyze_from_pr(username, user_config['start_pr'], period)
        else:
            self._analyze_from_date(username, user_config['start_date'], period)
    
    def _analyze_from_pr(self, username, start_pr, period):
        """Analyze from PR number."""
        click.echo(f"\n📊 {username} (from PR #{start_pr}, {period})")
        self.orchestrator.run_pr_analysis_from_pr(username, start_pr, period)
    
    def _analyze_from_date(self, username, start_date, period):
        """Analyze from date."""
        click.echo(f"\n📊 {username} (from {start_date}, {period})")
        self.orchestrator.run_pr_analysis_with_period(username, start_date, period)
    
    def _generate_dashboards(self):
        """Generate all dashboards."""
        click.echo("\n📈 Generating dashboards...")
        self.orchestrator.generate_all_dashboards(self.config)

def calculate_end_date(start_date, period) -> str:
    """Calculate end date from start + period."""
    start = datetime.strptime(start_date, '%Y-%m-%d')
    
    if period.endswith('W'):
        weeks = int(period[:-1])
        end = start + timedelta(weeks=weeks)
    elif period.endswith('M'):
        months = int(period[:-1])
        end = start + timedelta(days=months * 30)
    else:
        raise ValueError(f"Invalid period: {period}")
    
    return end.strftime('%Y-%m-%d')
