"""Comparison Analyzer - All methods ≤ 15 lines"""
from pathlib import Path
import json
from datetime import datetime, timedelta
from typing import Any, List, Dict
from .comparison_helpers import calculate_week_data, calculate_score, calculate_milestones

class ComparisonAnalyzer:
    """Analyzes and compares engineers. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
    
    def analyze_engineer(self, username: str, start_date: str = None, weeks: int = 26) -> dict:
        """Analyze engineer. SLAP: load, compute, build result."""
        raw, filtered, pr_count, avg = self._compute_metrics(username, start_date, weeks)
        return self._build_result(pr_count, filtered, avg, start_date, weeks)
    
    def _compute_metrics(self, username: str, start_date: str, weeks: int) -> tuple:
        """Compute metrics from comments."""
        raw = self._load_comments(username)
        filtered = self._filter_by_date(raw, start_date, weeks) if start_date else raw
        pr_count = len(set(c['pr_number'] for c in filtered))
        avg = len(filtered) / pr_count if pr_count > 0 else 0
        return raw, filtered, pr_count, avg
    
    
    def _load_comments(self, username: str) -> List[Dict]:
        """Load raw comments."""
        with open(self.data_dir / username / 'raw_comments.json') as f:
            return json.load(f)
    
    def _filter_by_date(self, comments: List[Dict], start_date_str: str, weeks: int) -> List[Dict]:
        """Filter by date range."""
        start = datetime.strptime(start_date_str, '%Y-%m-%d')
        end = start + timedelta(weeks=weeks)
        return [c for c in comments if start <= datetime.strptime(c['created_at'][:10], '%Y-%m-%d') < end]
    
    def _analyze_single_engineer(self, cfg) -> Any:
        """Analyze single engineer from config."""
        return self.analyze_engineer(cfg['username'], cfg.get('start_date'), cfg.get('weeks', 26))

    def compare_engineers(self, engineer_configs) -> Any:
        """Compare engineers."""
        return {cfg['username']: self._analyze_single_engineer(cfg) for cfg in engineer_configs}
