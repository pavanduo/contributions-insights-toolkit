"""
Engineer comparison and ranking analyzer.
Supports case studies, multi-year trends, and weekly progression.
"""

from typing import List, Dict, Tuple
from collections import defaultdict
from datetime import datetime, timedelta
import statistics


class ComparisonAnalyzer:
    """Analyzes and compares engineers based on PR and comment data."""
    
    def __init__(self):
        self.engineers = {}
    
    def add_engineer_data(self, username: str, name: str, data: Dict):
        """
        Add engineer data for comparison.
        
        Args:
            username: GitHub username
            name: Full name
            data: Dictionary containing PR and comment data
        """
        self.engineers[username] = {
            'name': name,
            'data': data
        }
    
    def calculate_comments_per_pr(self, comments: List[Dict], prs: List[Dict]) -> float:
        """Calculate average comments per PR."""
        if not prs:
            return 0.0
        
        # Count valid comments per PR
        pr_comment_count = defaultdict(int)
        for comment in comments:
            if comment.get('is_valid', True):
                pr_number = comment.get('pr_number')
                if pr_number:
                    pr_comment_count[pr_number] += 1
        
        # Average across all PRs
        total_comments = sum(pr_comment_count.values())
        return round(total_comments / len(prs), 2)
    
    def calculate_weekly_progression(
        self, 
        comments: List[Dict], 
        prs: List[Dict],
        start_date: str,
        weeks: int = 26
    ) -> List[Dict]:
        """
        Calculate week-by-week progression.
        
        Args:
            comments: List of comments
            prs: List of PRs
            start_date: Start date (YYYY-MM-DD)
            weeks: Number of weeks to analyze
            
        Returns:
            List of weekly statistics
        """
        start = datetime.fromisoformat(start_date)
        weekly_data = []
        
        for week_num in range(1, weeks + 1):
            week_end = start + timedelta(weeks=week_num)
            
            # Filter PRs up to this week
            prs_up_to_week = [
                pr for pr in prs
                if datetime.fromisoformat(pr['created_at'].split('T')[0]) <= week_end
            ]
            
            # Filter comments for these PRs
            pr_numbers = set(pr['number'] for pr in prs_up_to_week)
            comments_up_to_week = [
                c for c in comments
                if c.get('pr_number') in pr_numbers and c.get('is_valid', True)
            ]
            
            # Calculate average
            avg = self.calculate_comments_per_pr(comments_up_to_week, prs_up_to_week)
            
            weekly_data.append({
                'week': week_num,
                'prs': len(prs_up_to_week),
                'comments': len(comments_up_to_week),
                'avg_comments_per_pr': avg
            })
        
        return weekly_data
    
    def calculate_improvement_from_peak(self, weekly_data: List[Dict]) -> Dict:
        """Calculate improvement percentage from peak week."""
        if not weekly_data:
            return {'peak_week': 0, 'peak_avg': 0, 'final_avg': 0, 'improvement_pct': 0}
        
        # Find peak (highest avg)
        peak_week_data = max(weekly_data, key=lambda x: x['avg_comments_per_pr'])
        final_week_data = weekly_data[-1]
        
        peak_avg = peak_week_data['avg_comments_per_pr']
        final_avg = final_week_data['avg_comments_per_pr']
        
        if peak_avg > 0:
            improvement_pct = round(((peak_avg - final_avg) / peak_avg) * 100, 1)
        else:
            improvement_pct = 0.0
        
        return {
            'peak_week': peak_week_data['week'],
            'peak_avg': peak_avg,
            'final_avg': final_avg,
            'improvement_pct': improvement_pct
        }
    
    def rank_engineers(self, by: str = 'avg_comments_per_pr') -> List[Tuple[str, float]]:
        """
        Rank engineers by specified metric.
        
        Args:
            by: Metric to rank by ('avg_comments_per_pr', 'total_prs', etc.)
            
        Returns:
            List of (username, score) tuples, sorted best to worst
        """
        rankings = []
        
        for username, info in self.engineers.items():
            data = info['data']
            
            if by == 'avg_comments_per_pr':
                score = self.calculate_comments_per_pr(
                    data.get('comments', []),
                    data.get('prs', [])
                )
            elif by == 'total_prs':
                score = len(data.get('prs', []))
            elif by == 'total_comments':
                score = len([c for c in data.get('comments', []) if c.get('is_valid', True)])
            else:
                score = 0.0
            
            rankings.append((username, score))
        
        # Sort by score (ascending for avg_comments_per_pr means better quality)
        rankings.sort(key=lambda x: x[1])
        
        return rankings
    
    def generate_case_study(
        self,
        username: str,
        start_date: str,
        end_date: str,
        weeks: int = 26
    ) -> Dict:
        """
        Generate comprehensive case study for an engineer.
        
        Args:
            username: GitHub username
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            weeks: Analysis period in weeks
            
        Returns:
            Dictionary with case study data
        """
        if username not in self.engineers:
            return {}
        
        info = self.engineers[username]
        data = info['data']
        
        # Basic metrics
        prs = data.get('prs', [])
        comments = [c for c in data.get('comments', []) if c.get('is_valid', True)]
        
        avg_comments = self.calculate_comments_per_pr(comments, prs)
        
        # Weekly progression
        weekly_data = self.calculate_weekly_progression(
            data.get('comments', []),
            prs,
            start_date,
            weeks
        )
        
        # Improvement
        improvement = self.calculate_improvement_from_peak(weekly_data)
        
        return {
            'username': username,
            'name': info['name'],
            'period': f"{start_date} to {end_date}",
            'weeks': weeks,
            'total_prs': len(prs),
            'total_comments': len(comments),
            'avg_comments_per_pr': avg_comments,
            'weekly_progression': weekly_data,
            'improvement': improvement
        }
    
    def compare_engineers(
        self,
        usernames: List[str],
        metric: str = 'avg_comments_per_pr'
    ) -> Dict:
        """
        Generate comparison report for multiple engineers.
        
        Args:
            usernames: List of GitHub usernames to compare
            metric: Metric to compare
            
        Returns:
            Comparison dictionary
        """
        comparison = {
            'metric': metric,
            'engineers': []
        }
        
        for username in usernames:
            if username not in self.engineers:
                continue
            
            info = self.engineers[username]
            data = info['data']
            
            prs = data.get('prs', [])
            comments = [c for c in data.get('comments', []) if c.get('is_valid', True)]
            
            comparison['engineers'].append({
                'username': username,
                'name': info['name'],
                'total_prs': len(prs),
                'total_comments': len(comments),
                'avg_comments_per_pr': self.calculate_comments_per_pr(comments, prs)
            })
        
        # Sort by metric
        comparison['engineers'].sort(key=lambda x: x.get(metric, 0))
        
        return comparison

