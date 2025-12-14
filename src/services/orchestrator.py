"""Orchestrator - Dependency Injection Pattern"""
from pathlib import Path
from typing import Optional
from src.services.dependency_factory import DependencyFactory

class Orchestrator:
    """Orchestrates workflow. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, repo: str, fetcher=None, analyzer=None, pr_gen=None,
                 review_gen=None, comparison_gen=None, home_gen=None,
                 data_dir: str = 'data', output_dir: str = 'output'):
        """Initialize with dependencies (injected or default)."""
        self.repo = repo
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self._init_data_manager(data_dir)
        self._init_generators(fetcher, analyzer, pr_gen, review_gen, comparison_gen, home_gen, data_dir, output_dir)
    
    def _init_data_manager(self, data_dir):
        """Initialize data manager."""
        from src.storage.user_data_manager import UserDataManager
        self.data_manager = UserDataManager(data_dir)
    
    def _init_generators(self, fetcher, analyzer, pr_gen, review_gen, comparison_gen, home_gen, data_dir, output_dir):
        """Initialize generators (injected or defaults)."""
        factory = DependencyFactory()
        self.fetcher = fetcher or factory.create_fetcher(self.repo)
        self.analyzer = analyzer or factory.create_analyzer()
        self.pr_gen = pr_gen or factory.create_pr_generator(self.repo)
        self.review_gen = review_gen or factory.create_review_generator()
        self.comparison_gen = comparison_gen or factory.create_comparison_generator(data_dir)
        self.home_gen = home_gen or factory.create_home_generator(output_dir)
    
    def run_pr_analysis(self, username: str, start_date: Optional[str] = None,
                       end_date: Optional[str] = None, from_pr: Optional[int] = None,
                       to_pr: Optional[int] = None) -> None:
        """Run PR analysis workflow. SLAP: log, fetch, save, return."""
        self._log_pr_analysis_start(username)
        prs, comments = self._fetch_pr_data(username, start_date, end_date, from_pr, to_pr)
        self._save_pr_data(username, prs, comments)
        return self.analyzer.analyze(comments)
    
    def _log_pr_analysis_start(self, username):
        """Log PR analysis start."""
        print(f"\n{'='*60}\nAnalyzing PRs for {username}...\n{'='*60}")
    
    def _fetch_pr_data(self, username, start_date, end_date, from_pr, to_pr):
        """Fetch PRs and comments."""
        prs = self.fetcher.fetch_prs(username, start_date, end_date, from_pr, to_pr)
        comments = self.fetcher.fetch_all_comments(prs)
        return prs, comments
    
    def _save_pr_data(self, username, prs, comments):
        """Save PRs and comments to storage."""
        self.data_manager.save_prs(username, prs)
        self.data_manager.save_comments(username, comments)
    
    def run_jira_analysis(self, username: str, email: str, api_token: str, base_url: str):
        """Run Jira analysis. SLAP: log, fetch, save, return."""
        print(f"\n{'='*60}\nFetching Jira tickets for {username}...\n{'='*60}")
        tickets = self._fetch_jira_tickets(username, email, api_token, base_url)
        self.data_manager.save_jira_tickets(username, tickets)
        return tickets
    
    def generate_pr_breakdown(self, username: str):
        """Generate PR breakdown dashboard."""
        analysis = self.data_manager.load_analysis(username)
        self.pr_gen.generate(username, analysis, str(self.output_dir))
    
    def generate_code_review_analysis(self, username: str):
        """Generate code review analysis."""
        analysis = self.data_manager.load_analysis(username)
        self.review_gen.generate(username, analysis, str(self.output_dir))
    
    def generate_pr_comparison(self, usernames: list):
        """Generate PR comparison dashboard."""
        self.comparison_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_jira_comparison(self, usernames: list):
        """Generate Jira comparison dashboard."""
        jira_gen = DependencyFactory.create_jira_comparison_generator(str(self.data_dir))
        jira_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_multi_engineer_ranking(self, usernames: list, role_groups: dict):
        """Generate multi-engineer ranking."""
        ranking_gen = DependencyFactory.create_multi_engineer_generator(str(self.data_dir))
        ranking_gen.generate_comparison(usernames, role_groups, str(self.output_dir))
    
    def generate_home_page(self, primary_user: str):
        """Generate home page."""
        self.home_gen.generate(primary_user)
    
    def _fetch_jira_tickets(self, username: str, email: str, api_token: str, base_url: str):
        """Fetch Jira tickets with factory."""
        jira_fetcher = DependencyFactory.create_jira_fetcher(email, api_token, base_url)
        return jira_fetcher.fetch_tickets(username)
