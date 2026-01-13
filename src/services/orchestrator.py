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
    
    def _init_data_manager(self, data_dir: str) -> None:
        """Initialize data manager."""
        from src.storage.user_data_manager import UserDataManager
        self.data_manager = UserDataManager(data_dir)
    
    def _init_all_generators(self, config: OrchestratorConfig) -> None:
        """Initialize generators from config. Uncle Bob: config object."""
        factory = DependencyFactory()
        self._init_core_generators(factory, config.fetcher, config.analyzer)
        self._init_output_generators(factory, config)
    
    def _init_core_generators(self, factory: Any, fetcher: Any, analyzer: Any) -> None:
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
        raw_comments = self.data_manager.load_raw_comments(username)
        analyzed_data = self.data_manager.load_analyzed_comments(username)
        pr_list = self._load_pr_list(username)
        request = self._create_breakdown_request(username, raw_comments, analyzed_data, pr_list)
        self.pr_gen.generate_breakdown(request)
    
    def _load_pr_list(self, username: str) -> Optional[List]:
        """Load PR list if available."""
        try:
            pr_list_path = self.data_dir / username / "pr_list.json"
            from src.storage.json_handler import JSONHandler
            return JSONHandler().read(pr_list_path) if pr_list_path.exists() else None
        except:
            return None
    
    def _create_breakdown_request(self, username: str, raw_comments: List, analyzed_data: Dict, pr_list: Optional[List]):
        """Create breakdown request object."""
        from src.domain.models.breakdown_request import BreakdownRequest
        output_path = str(self.output_dir / username / "pr_breakdown.html")
        return BreakdownRequest(username, raw_comments, analyzed_data, output_path, pr_list)
    
    def generate_code_review_analysis(self, username: str) -> None:
        """Generate code review analysis."""
        analyzed_data = self.data_manager.load_analyzed_comments(username)
        cleaned_comments = analyzed_data.get('cleaned_comments', [])
        output_dir = str(self.output_dir / 'analysis')
        self.review_gen.generate_analysis(username, cleaned_comments, output_dir)
    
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
        """Generate checklist using AI workflow (guides user through steps)."""
        print(f"\n{'='*80}\n📋 GENERATING PRE-COMMIT CHECKLIST FOR {username}\n{'='*80}")
        print("\n🎯 NEW WORKFLOW: High-Quality AI Analysis with Claude in Cursor")
        print("=" * 80)
        data_path = self.data_dir / username
        if not data_path.exists():
            print(f"\n❌ No data found for {username}")
            print(f"\n💡 First run: python fetch_fresh_data.py {username}")
            return ""
        print(f"\n📊 Step 1/3: Ensuring 100% code coverage...")
        print(f"   Run: python prepare_comments_100_percent_real_code.py")
        print(f"\n📝 Step 2/3: Formatting for Claude analysis...")
        print(f"   Run: python claude_deep_analysis.py")
        print(f"\n🤖 Step 3/3: AI Analysis with Claude in Cursor")
        print(f"   Open Cursor Chat and say:")
        print(f"   'Please read output/{username}/items_for_claude_analysis.txt")
        print(f"    and analyze all forests/paths. Extract high-quality advice")
        print(f"    with WHAT/WHERE/WHY/HOW and code into generate_final_checklist_html.py'")
        print(f"\n📄 Step 4/5: Generate HTML (for viewing)")
        print(f"   Run: python generate_final_checklist_html.py")
        print(f"\n📝 Step 5/5: Generate Markdown (for pre-commit hook)")
        print(f"   Run: python generate_markdown_checklist.py {username}")
        print(f"\n🪝 Step 6/5: Install pre-commit hook (optional)")
        print(f"   Run: TARGET_REPO=/path/to/duolingo-android USERNAME={username} ./scripts/install_private_hook.sh")
        print(f"   Or: toolkit checklist {username} --auto-install")
        output_path = self.output_dir / username / 'claude_deep_analysis_checklist.html'
        print(f"\n{'='*80}")
        print(f"📚 Full guide: docs/guides/team_workflow.md")
        print(f"🚀 Quick start: TEAM_QUICKSTART.md")
        print(f"{'='*80}\n")
        return str(output_path)
