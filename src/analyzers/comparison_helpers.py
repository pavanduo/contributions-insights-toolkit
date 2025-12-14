"""Comparison Analyzer Helper Functions"""
from datetime import datetime, timedelta
from collections import defaultdict

def calculate_week_data(comments, start_date_str) -> dict:
    """Calculate weekly progression. SLAP: init, populate, return."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    weekly_data = _create_and_populate(comments, start_date)
    return weekly_data

def _create_and_populate(comments, start_date):
    """Create weekly data dict and populate it."""
    weekly_data = defaultdict(lambda: {'prs': set(), 'comments': 0})
    _populate_weekly_data(comments, start_date, weekly_data)
    return weekly_data

def _populate_weekly_data(comments, start_date, weekly_data):
    """Populate weekly data from comments."""
    for comment in comments:
        week_num = _get_week_number(comment, start_date)
        if week_num > 0:
            _add_to_week(weekly_data, week_num, comment)

def _get_week_number(comment, start_date):
    """Extract week number from comment date."""
    comment_date = datetime.strptime(comment['created_at'][:10], '%Y-%m-%d')
    weeks_diff = (comment_date - start_date).days // 7
    return weeks_diff + 1

def _add_to_week(weekly_data, week_num, comment):
    """Add comment to weekly data."""
    weekly_data[week_num]['prs'].add(comment['pr_number'])
    weekly_data[week_num]['comments'] += 1

def calculate_score(pr_count, avg_comments) -> float:
    """Calculate engineer score."""
    return (pr_count * 0.3) + (avg_comments * 0.7)

def calculate_milestones(weekly_data, total_weeks=26) -> dict:
    """Calculate milestone averages. SLAP: build dict."""
    return {f'W{week}': _calculate_cumulative_avg(weekly_data, week)
            for week in [4, 8, 12, 20, 26] if week <= total_weeks}

def _calculate_cumulative_avg(weekly_data, week):
    """Calculate cumulative average up to given week."""
    cumulative_prs = _count_cumulative_prs(weekly_data, week)
    cumulative_comments = _count_cumulative_comments(weekly_data, week)
    return round(cumulative_comments / cumulative_prs, 2) if cumulative_prs > 0 else 0

def _count_cumulative_prs(weekly_data, week):
    """Count cumulative PRs up to week."""
    return sum(len(weekly_data.get(w, {}).get('prs', set())) for w in range(1, week + 1))

def _count_cumulative_comments(weekly_data, week):
    """Count cumulative comments up to week."""
    return sum(weekly_data.get(w, {}).get('comments', 0) for w in range(1, week + 1))
