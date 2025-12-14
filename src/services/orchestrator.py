"""Orchestrator - Dependency Injection Pattern"""
from pathlib import Path
from typing import Optional, List, Dict, Any
from src.services.dependency_factory import DependencyFactory
from src.domain.models.jira_credentials import JiraCredentials
from src.domain.models.fetch_options import FetchOptions

class Orchestrator:
    """Orchestrates workflow with injected dependencies."""
    
    def __init__(self, repo: str, fetcher=None, analyzer=None, pr_gen=None,
                 review_gen=None, comparison_gen=None, home_gen=None,
                 data_dir: str = 'data', output_dir: str = 'output'):
        """Initialize with dependencies (injected or default)."""
        self.repo = repo
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self._init_data_manager(data_dir)
        self._init_generators(fetcher, analyzer, pr_gen, review_gen, comparison_gen, home_gen, data_dir, output_dir)
    
    def _init_data_manager(self, data_dir: str) -> None:
        """Initialize data manager."""
        from src.storage.user_data_manager import UserDataManager
        self.data_manager = UserDataManager(data_dir)
    
    def _init_generators(self, fetcher: Any, analyzer: Any, pr_gen: Any, review_gen: Any, comparison_gen: Any, home_gen: Any, data_dir: str, output_dir: str) -> None:
        """Initialize generators. SLAP: create factory, init each type."""
        factory = DependencyFactory()
        self._init_core_generators(factory, fetcher, analyzer)
        self._init_output_generators(factory, pr_gen, review_gen, comparison_gen, home_gen, data_dir, output_dir)
    
    def _init_core_generators(self, factory: Any, fetcher: Any, analyzer: Any) -> None:
        """Initialize core generators (fetcher, analyzer)."""
        self.fetcher = fetcher or factory.create_fetcher(self.repo)
        self.analyzer = analyzer or factory.create_analyzer()
    
    def _init_output_generators(self, factory: Any, pr_gen: Any, review_gen: Any, comparison_gen: Any, home_gen: Any, data_dir: str, output_dir: str) -> None:
        """Initialize output generators."""
        self.pr_gen = pr_gen or factory.create_pr_generator(self.repo)
        self.review_gen = review_gen or factory.create_review_generator()
        self.comparison_gen = comparison_gen or factory.create_comparison_generator(data_dir)
        self.home_gen = home_gen or factory.create_home_generator(output_dir)
    
    def run_pr_analysis(self, username: str, options: FetchOptions = None) -> None:
        """Run PR analysis workflow. Uncle Bob: options object groups fetch params."""
        print(f"\n{'='*60}\nAnalyzing PRs for {username}...\n{'='*60}")
        prs, all_comments = self._fetch_and_save(username, options)
        return self.analyzer.analyze(all_comments)
    
    def _fetch_and_save(self, username: str, options: FetchOptions) -> tuple:
        """Fetch PRs/comments and save data."""
        prs = self.fetcher.fetch_user_prs(username, options)
        all_comments = self.fetcher.fetch_all_comments(prs)
        self.data_manager.save_prs(username, prs)
        self.data_manager.save_comments(username, all_comments)
        return prs, all_comments
    
    def run_jira_analysis(self, credentials: JiraCredentials) -> List[Dict]:
        """Run Jira analysis. Uncle Bob: credentials object reduces 4 params to 1."""
        print(f"\n{'='*60}\nFetching Jira tickets for {credentials.username}...\n{'='*60}")
        jira_fetcher = DependencyFactory.create_jira_fetcher(credentials.email, credentials.api_token, credentials.base_url)
        tickets = jira_fetcher.fetch_tickets(credentials.username)
        self.data_manager.save_jira_tickets(credentials.username, tickets)
        return tickets
    
    def generate_pr_breakdown(self, username: str) -> None:
        """Generate PR breakdown dashboard."""
        analysis = self.data_manager.load_analysis(username)
        self.pr_gen.generate(username, analysis, str(self.output_dir))
    
    def generate_code_review_analysis(self, username: str) -> None:
        """Generate code review analysis."""
        analysis = self.data_manager.load_analysis(username)
        self.review_gen.generate(username, analysis, str(self.output_dir))
    
    def generate_pr_comparison(self, usernames: list) -> None:
        """Generate PR comparison dashboard."""
        self.comparison_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_jira_comparison(self, usernames: list) -> None:
        """Generate Jira comparison dashboard."""
        jira_gen = DependencyFactory.create_jira_comparison_generator(str(self.data_dir))
        jira_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_multi_engineer_ranking(self, usernames: list, role_groups: dict) -> None:
        """Generate multi-engineer ranking."""
        ranking_gen = DependencyFactory.create_multi_engineer_generator(str(self.data_dir))
        ranking_gen.generate_comparison(usernames, role_groups, str(self.output_dir))
    
    def generate_home_page(self, primary_user: str) -> None:
        """Generate home page."""
        self.home_gen.generate(primary_user)
