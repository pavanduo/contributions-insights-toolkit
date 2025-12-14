"""Dashboard generation helper - All methods ≤ 15 lines."""
from typing import Any, Dict
from src.domain.models.breakdown_request import BreakdownRequest

class DashboardGenerator:
    """Generates all dashboards."""
    
    def __init__(self, orchestrator: Any, config: Dict[str, Any]) -> None:
        self.orch = orchestrator
        self.config = config
    
    def generate_all(self) -> None:
        """Generate all dashboards."""
        self._generate_user_dashboards()
        self._generate_comparisons()
        self.orch.home_gen.generate_home_page()
    
    def _generate_user_dashboards(self) -> None:
        """Generate dashboards for all users."""
        for user_config in self.config['users']:
            username = user_config['username']
            self._generate_for_user(username)
    
    def _generate_for_user(self, username: str) -> None:
        """Generate dashboards for single user."""
        raw = self.orch.data_manager.load_raw_comments(username)
        analyzed = self.orch.data_manager.load_analyzed_comments(username)
        
        pr_path = f"{self.orch.output_dir}/dashboards/pr_breakdown_{username}.html"
        review_path = f"{self.orch.output_dir}/dashboards/code_review_{username}.html"
        
        self.orch.pr_gen.generate_breakdown(BreakdownRequest(username, raw, analyzed, pr_path))
        self.orch.review_gen.generate_analysis(username, raw, analyzed, review_path)
        self._generate_essence_checklist(username)
    
    def _generate_comparisons(self) -> None:
        """Generate comparison dashboards."""
        if self.config.get('pr_comparison'):
            self.orch.comparison_gen.generate_comparison(self.config['pr_comparison'])
        
        if self.config.get('ranking_users'):
            self._generate_ranking()
    
    def _generate_ranking(self) -> None:
        """Generate ranking dashboard."""
        from src.generators.multi_engineer_comparison_generator import MultiEngineerComparisonGenerator
        ranking_gen = MultiEngineerComparisonGenerator(self.orch.output_dir)
        ranking_gen.generate_comparison(self.config['ranking_users'])
    
    def _generate_essence_checklist(self, username: str) -> None:
        """Generate essence-based pre-commit checklist."""
        import subprocess
        script_path = "scripts/generate_essence_checklist.py"
        result = subprocess.run(['python3', script_path, username], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✓ Generated essence checklist for {username}")
        else:
            print(f"   ⚠ Checklist generation failed: {result.stderr}")
