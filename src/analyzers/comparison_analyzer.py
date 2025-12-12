"""
Comparison Analyzer - Refactored for <15 lines per method
"""

from typing import List, Dict, Tuple
from collections import defaultdict
from datetime import datetime, timedelta


class ComparisonAnalyzer:
    """Analyzes engineer comparisons. All methods < 15 lines (SLAP)."""
    
    def __init__(self):
        self.engineers = {}
    
    def add_engineer_data(self, username: str, name: str, data: Dict):
        """Add engineer data."""
        self.engineers[username] = {'name': name, 'data': data}
    
    def calculate_comments_per_pr(self, comments: List[Dict], prs: List[Dict]) -> float:
        """Calculate avg comments per PR."""
        if not prs:
            return 0.0
        pr_counts = self._count_comments_by_pr(comments)
        total = sum(pr_counts.values())
        return round(total / len(prs), 2)
    
    def calculate_weekly_progression(self, comments: List[Dict], prs: List[Dict], start_date: str, weeks: int = 26) -> List[Dict]:
        """Calculate week-by-week progression."""
        start = datetime.fromisoformat(start_date)
        return [self._calculate_week_data(comments, prs, start, w) for w in range(1, weeks + 1)]
    
    def calculate_improvement_from_peak(self, weekly_data: List[Dict]) -> Dict:
        """Calculate improvement from peak."""
        if not weekly_data:
            return {'peak_week': 0, 'peak_avg': 0, 'final_avg': 0, 'improvement_pct': 0}
        
        peak_data = max(weekly_data, key=lambda x: x['avg_comments_per_pr'])
        final_data = weekly_data[-1]
        improvement_pct = self._calculate_improvement_pct(peak_data['avg_comments_per_pr'], final_data['avg_comments_per_pr'])
        
        return {'peak_week': peak_data['week'], 'peak_avg': peak_data['avg_comments_per_pr'], 'final_avg': final_data['avg_comments_per_pr'], 'improvement_pct': improvement_pct}
    
    def rank_engineers(self, by: str = 'avg_comments_per_pr') -> List[Tuple[str, float]]:
        """Rank engineers by metric."""
        rankings = [(username, self._calculate_score(info['data'], by)) for username, info in self.engineers.items()]
        rankings.sort(key=lambda x: x[1])
        return rankings
    
    def generate_case_study(self, username: str, start_date: str, end_date: str, weeks: int = 26) -> Dict:
        """Generate case study."""
        if username not in self.engineers:
            return {}
        
        info = self.engineers[username]
        data = info['data']
        prs = data.get('prs', [])
        comments = self._get_valid_comments(data.get('comments', []))
        
        return self._build_case_study(username, info['name'], start_date, end_date, weeks, prs, comments, data)
    
    def compare_engineers(self, usernames: List[str], metric: str = 'avg_comments_per_pr') -> Dict:
        """Compare multiple engineers."""
        comparison = {'metric': metric, 'engineers': []}
        
        for username in usernames:
            if username in self.engineers:
                comparison['engineers'].append(self._build_engineer_comparison(username))
        
        comparison['engineers'].sort(key=lambda x: x.get(metric, 0))
        return comparison
    
    # Helper methods (each < 15 lines)
    
    def _count_comments_by_pr(self, comments: List[Dict]) -> Dict[int, int]:
        """Count valid comments per PR."""
        counts = defaultdict(int)
        for c in comments:
            if c.get('is_valid', True) and c.get('pr_number'):
                counts[c['pr_number']] += 1
        return counts
    
    def _calculate_week_data(self, comments: List[Dict], prs: List[Dict], start: datetime, week_num: int) -> Dict:
        """Calculate data for specific week."""
        week_end = start + timedelta(weeks=week_num)
        prs_week = [pr for pr in prs if datetime.fromisoformat(pr['created_at'].split('T')[0]) <= week_end]
        pr_nums = set(pr['number'] for pr in prs_week)
        comments_week = [c for c in comments if c.get('pr_number') in pr_nums and c.get('is_valid', True)]
        avg = self.calculate_comments_per_pr(comments_week, prs_week)
        return {'week': week_num, 'prs': len(prs_week), 'comments': len(comments_week), 'avg_comments_per_pr': avg}
    
    def _calculate_improvement_pct(self, peak_avg: float, final_avg: float) -> float:
        """Calculate improvement percentage."""
        if peak_avg > 0:
            return round(((peak_avg - final_avg) / peak_avg) * 100, 1)
        return 0.0
    
    def _calculate_score(self, data: Dict, metric: str) -> float:
        """Calculate score for ranking."""
        if metric == 'avg_comments_per_pr':
            return self.calculate_comments_per_pr(data.get('comments', []), data.get('prs', []))
        elif metric == 'total_prs':
            return len(data.get('prs', []))
        elif metric == 'total_comments':
            return len(self._get_valid_comments(data.get('comments', [])))
        return 0.0
    
    def _get_valid_comments(self, comments: List[Dict]) -> List[Dict]:
        """Filter to valid comments only."""
        return [c for c in comments if c.get('is_valid', True)]
    
    def _build_case_study(self, username: str, name: str, start: str, end: str, weeks: int, prs: List[Dict], comments: List[Dict], data: Dict) -> Dict:
        """Build case study dict."""
        weekly = self.calculate_weekly_progression(data.get('comments', []), prs, start, weeks)
        improvement = self.calculate_improvement_from_peak(weekly)
        return {
            'username': username, 'name': name, 'period': f"{start} to {end}", 'weeks': weeks,
            'total_prs': len(prs), 'total_comments': len(comments),
            'avg_comments_per_pr': self.calculate_comments_per_pr(comments, prs),
            'weekly_progression': weekly, 'improvement': improvement
        }
    
    def _build_engineer_comparison(self, username: str) -> Dict:
        """Build comparison entry for engineer."""
        info = self.engineers[username]
        data = info['data']
        prs = data.get('prs', [])
        comments = self._get_valid_comments(data.get('comments', []))
        return {
            'username': username, 'name': info['name'],
            'total_prs': len(prs), 'total_comments': len(comments),
            'avg_comments_per_pr': self.calculate_comments_per_pr(comments, prs)
        }
