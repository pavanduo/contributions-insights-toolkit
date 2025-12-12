"""Engineer Data Loader - All methods ≤ 15 lines"""
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

class DataLoader:
    """Loads and processes engineer data."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
    
    def load_engineer(self, username: str, start_date: str = None) -> dict:
        """Load data for one engineer - refactored."""
        user_dir = self.data_dir / username
        raw, analyzed = self._load_json_files(user_dir)
        pr_count, valid_count = self._count_prs_and_comments(raw, analyzed)
        
        return {
            'pr_count': pr_count,
            'valid_count': valid_count,
            'avg_per_pr': round(valid_count / pr_count, 2) if pr_count > 0 else 0,
            'weekly_progression': [],
            'milestones': {}
        }
    
    def _load_json_files(self, user_dir):
        """Load raw and analyzed JSON files."""
        with open(user_dir / 'raw_comments.json') as f:
            raw = json.load(f)
        with open(user_dir / 'analyzed_comments.json') as f:
            analyzed = json.load(f)
        return raw, analyzed
    
    def _count_prs_and_comments(self, raw, analyzed):
        """Count PRs and valid comments."""
        pr_count = len(set(c['pr_number'] for c in raw))
        valid_count = len(analyzed['valid'])
        return pr_count, valid_count
