"""Comparison Analyzer Helper Functions"""
from datetime import datetime, timedelta
from collections import defaultdict

def calculate_week_data(comments, start_date_str):
    """Calculate weekly progression data."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    weekly_data = defaultdict(lambda: {'prs': set(), 'comments': 0})
    
    for comment in comments:
        comment_date = datetime.strptime(comment['created_at'][:10], '%Y-%m-%d')
        weeks_diff = (comment_date - start_date).days // 7
        week_num = weeks_diff + 1
        
        if week_num > 0:
            weekly_data[week_num]['prs'].add(comment['pr_number'])
            weekly_data[week_num]['comments'] += 1
    
    return weekly_data

def calculate_score(pr_count, avg_comments):
    """Calculate engineer score."""
    return (pr_count * 0.3) + (avg_comments * 0.7)

def calculate_milestones(weekly_data, total_weeks=26):
    """Calculate milestone averages."""
    milestones = {}
    for week in [4, 8, 12, 20, 26]:
        if week <= total_weeks:
            cumulative_prs = sum(len(weekly_data.get(w, {}).get('prs', set())) for w in range(1, week + 1))
            cumulative_comments = sum(weekly_data.get(w, {}).get('comments', 0) for w in range(1, week + 1))
            milestones[f'W{week}'] = round(cumulative_comments / cumulative_prs, 2) if cumulative_prs > 0 else 0
    return milestones
