"""Engineer Data Loader - All methods ≤ 15 lines"""
from typing import Any, Dict, List, Optional, Tuple
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

class DataLoader:
    """Loads and processes engineer data."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
    
    def load_engineer(self, username: str, start_date: str = None) -> dict:
        """Load data for one engineer. SLAP: load, count, build."""
        raw, analyzed = self._load_engineer_data(username)
        pr_count, valid_count = self._count_prs_and_comments(raw, analyzed)
        return self._build_engineer_dict(pr_count, valid_count)
    
    def _load_engineer_data(self, username: str) -> tuple:
        """Load raw and analyzed data for engineer."""
        user_dir = self.data_dir / username
        return self._load_json_files(user_dir)
    
    def _build_engineer_dict(self, pr_count: int, valid_count: int) -> Dict:
        """Build engineer data dictionary."""
        return {
            'pr_count': pr_count,
            'valid_count': valid_count,
            'avg_per_pr': round(valid_count / pr_count, 2) if pr_count > 0 else 0,
            'weekly_progression': [],
            'milestones': {}
        }
    
    def _load_json_files(self, user_dir: Path) -> tuple:
        """Load raw and analyzed JSON files."""
        with open(user_dir / 'raw_comments.json') as f:
            raw = json.load(f)
        with open(user_dir / 'analyzed_comments.json') as f:
            analyzed = json.load(f)
        return raw, analyzed
    
    def _count_prs_and_comments(self, raw: List, analyzed: Dict) -> tuple:
        """Count PRs and valid comments."""
        pr_count = len(set(c['pr_number'] for c in raw))
        valid_count = len(analyzed['valid'])
        return pr_count, valid_count
