"""Pre-Checks Generator - Main Orchestrator"""
from pathlib import Path

class PreChecksGenerator:
    """
    Generates pre-commit checklists from code review comments.
    
    Uses AI-powered analysis with Claude to extract high-quality advice.
    """
    
    def __init__(self, data_dir: str, output_dir: str):
        """Initialize with data and output directories."""
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
    
    def generate_checklist(self, username: str) -> str:
        """
        Generate pre-commit checklist for user.
        
        Returns path to the workflow guide that shows next steps.
        """
        from src.features.pre_checks.services.code_review_workflow import show_code_review_workflow
        return show_code_review_workflow(username, self.data_dir, self.output_dir)
