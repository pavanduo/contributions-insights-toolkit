"""Orchestrator - Dependency Injection Pattern"""
from pathlib import Path
from typing import Optional, List, Dict, Any
from src.services.dependency_factory import DependencyFactory
from src.domain.models.fetch_options import FetchOptions
from src.domain.models.orchestrator_config import OrchestratorConfig
from src.domain.models.jira_credentials import JiraCredentials

class Orchestrator:
    """Orchestrates workflow with injected dependencies."""
    
    def __init__(self, config: OrchestratorConfig):
        """Initialize with config. Uncle Bob: 9 params → 1 object."""
        self.repo = config.repo
        self.data_dir = Path(config.data_dir)
        self.output_dir = Path(config.output_dir)
        self._init_data_manager(config.data_dir)
        self._init_all_generators(config)
    
    def _init_data_manager(self, data_dir):
        """Initialize data manager."""
        from src.storage.user_data_manager import UserDataManager
        self.data_manager = UserDataManager(data_dir)
    
    def _init_all_generators(self, config: OrchestratorConfig) -> None:
        """Initialize generators from config. Uncle Bob: config object."""
        factory = DependencyFactory()
        self._init_core_generators(factory, config.fetcher, config.analyzer)
        self._init_output_generators(factory, config)
    
    def _init_core_generators(self, factory, fetcher, analyzer):
        """Initialize core generators (fetcher, analyzer)."""
        self.fetcher = fetcher or factory.create_fetcher(self.repo)
        self.analyzer = analyzer or factory.create_analyzer()
    
    def _init_output_generators(self, factory: DependencyFactory, config: OrchestratorConfig) -> None:
        """Initialize output generators. Uncle Bob: config object."""
        self.pr_gen = config.pr_gen or factory.create_pr_generator(self.repo)
        self.review_gen = config.review_gen or factory.create_review_generator()
        self.comparison_gen = config.comparison_gen or factory.create_comparison_generator(config.data_dir)
        self.home_gen = config.home_gen or factory.create_home_generator(config.output_dir)
    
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
    
    def generate_checklist(self, username: str) -> str:
        """Generate checklist."""
        print(f"\n{'='*60}\nGenerating checklist for {username}...\n{'='*60}")
        data = self.data_manager.load_analyzed_data(username)
        output_path = self._gen_checklist_file(username, data)
        print(f"✅ Checklist: {output_path}")
        return output_path
    
