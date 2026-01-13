"""Comparison and ranking generation service."""
from typing import List, Dict
from src.services.core.dependency_factory import DependencyFactory

class ComparisonService:
    """Handles comparison and ranking generation."""
    def __init__(self, data_dir: str, output_dir: str):
        self.data_dir = data_dir
        self.output_dir = output_dir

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
        """Generate checklist - shows AI workflow steps."""
        from src.services.pre_checks.code_review_workflow import show_code_review_workflow
        return show_code_review_workflow(username, self.data_dir, self.output_dir)
