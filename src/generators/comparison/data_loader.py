"""Engineer Data Loader"""
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

class DataLoader:
    """Loads and processes engineer data."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
    
    def load_engineer(self, username: str, start_date: str = None) -> dict:
        """Load data for one engineer."""
        user_dir = self.data_dir / username
        
        with open(user_dir / 'raw_comments.json') as f:
            raw = json.load(f)
        with open(user_dir / 'analyzed_comments.json') as f:
            analyzed = json.load(f)
        
        pr_count = len(set(c['pr_number'] for c in raw))
        valid_count = len(analyzed['valid'])
        
        return {
            'pr_count': pr_count,
            'valid_count': valid_count,
            'avg_per_pr': round(valid_count / pr_count, 2) if pr_count > 0 else 0,
            'weekly_progression': [],
            'milestones': {}
        }
