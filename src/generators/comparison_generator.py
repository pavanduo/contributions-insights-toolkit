"""
Generate case study comparison hub with comprehensive analysis.
"""
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict


class ComparisonGenerator:
    """Generate comparison hub and detailed analysis pages."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
    
    def load_engineer_data(self, username: str, start_date: str = None):
        """Load and process data for one engineer."""
        user_dir = self.data_dir / username
        
        # Load raw and analyzed data
        with open(user_dir / 'raw_comments.json') as f:
            raw = json.load(f)
        with open(user_dir / 'analyzed_comments.json') as f:
            analyzed = json.load(f)
        
        # Get PR dates
        prs_data = {}
        for c in raw:
            pr_num = c['pr_number']
            if pr_num not in prs_data and 'created_at' in c and c['created_at']:
                prs_data[pr_num] = c['created_at']
        
        # Calculate weekly breakdown
        if start_date:
            start = datetime.fromisoformat(start_date)
            weekly_stats = defaultdict(lambda: {'prs': set(), 'comments': 0})
            
            for c in analyzed['valid']:
                pr_num = c['pr_number']
                if pr_num in prs_data:
                    pr_date = datetime.fromisoformat(prs_data[pr_num].replace('Z', '+00:00'))
                    week_num = ((pr_date - start.replace(tzinfo=pr_date.tzinfo)).days // 7) + 1
                    
                    if week_num >= 1:
                        weekly_stats[week_num]['prs'].add(pr_num)
                        weekly_stats[week_num]['comments'] += 1
            
            # Build weekly progression
            max_week = max(weekly_stats.keys()) if weekly_stats else 26
            weekly_progression = []
            
            for week in range(1, max_week + 1):
                stats = weekly_stats[week]
                pr_count = len(stats['prs'])
                comments = stats['comments']
                avg = round(comments / pr_count, 2) if pr_count > 0 else 0
                weekly_progression.append({
                    'week': week,
                    'prs': pr_count,
                    'comments': comments,
                    'avg': avg
                })
        else:
            weekly_progression = []
        
        # Calculate metrics
        all_prs = set(c['pr_number'] for c in raw)
        total_valid = len(analyzed['valid'])
        avg_per_pr = round(total_valid / len(all_prs), 2) if len(all_prs) > 0 else 0
        
        # Find peak (based on CUMULATIVE averages, not individual week spikes)
        peak_avg = 0
        peak_week = 0
        
        if start_date:
            start = datetime.fromisoformat(start_date)
            max_week = max((w['week'] for w in weekly_progression), default=26)
            
            for check_week in range(1, max_week + 1):
                cumulative_prs = set()
                cumulative_comments = 0
                
                for c in analyzed['valid']:
                    pr_num = c['pr_number']
                    if pr_num in prs_data:
                        pr_date = datetime.fromisoformat(prs_data[pr_num].replace('Z', '+00:00'))
                        c_week_num = ((pr_date - start.replace(tzinfo=pr_date.tzinfo)).days // 7) + 1
                        
                        if c_week_num >= 1 and c_week_num <= check_week:
                            cumulative_prs.add(pr_num)
                            cumulative_comments += 1
                
                cumulative_avg = round(cumulative_comments / len(cumulative_prs), 2) if len(cumulative_prs) > 0 else 0
                
                if cumulative_avg > peak_avg:
                    peak_avg = cumulative_avg
                    peak_week = check_week
        
        # Calculate improvement
        improvement = round((peak_avg - avg_per_pr) / peak_avg * 100, 1) if peak_avg > 0 else 0
        
        # Get milestones (CUMULATIVE averages from W1 to Wx)
        milestones = {}
        for week_num in [4, 8, 12, 20, 26]:
            if week_num == 26:
                # Week 26 is the final milestone - use ALL PRs (same as final average)
                cumulative_avg = avg_per_pr
            else:
                # For other milestones, calculate cumulative average up to that week
                cumulative_prs_actual = set()
                cumulative_comments_actual = 0
                
                start = datetime.fromisoformat(start_date)
                for c in analyzed['valid']:
                    pr_num = c['pr_number']
                    if pr_num in prs_data:
                        pr_date = datetime.fromisoformat(prs_data[pr_num].replace('Z', '+00:00'))
                        c_week_num = ((pr_date - start.replace(tzinfo=pr_date.tzinfo)).days // 7) + 1
                        
                        if c_week_num >= 1 and c_week_num <= week_num:
                            cumulative_prs_actual.add(pr_num)
                            cumulative_comments_actual += 1
                
                cumulative_avg = round(cumulative_comments_actual / len(cumulative_prs_actual), 2) if len(cumulative_prs_actual) > 0 else 0
            
            milestones[week_num] = cumulative_avg
        
        return {
            'username': username,
            'total_prs': len(all_prs),
            'total_valid': total_valid,
            'avg_per_pr': avg_per_pr,
            'peak_avg': peak_avg,
            'peak_week': peak_week,
            'improvement': improvement,
            'weekly_progression': weekly_progression,
            'milestones': milestones
        }
    
    def generate_hub(self, engineers: list, output_dir: str):
        """Generate comparison hub page."""
        engineers_data = self._load_all_engineer_data(engineers)
        html = self._generate_hub_html(engineers, engineers_data)
        output_path = self._save_hub_html(html, output_dir)
        self._generate_additional_pages(engineers, engineers_data, output_path)
        return str(output_path / 'index.html')
    
    def _load_all_engineer_data(self, engineers: list) -> dict:
        """Load data for all engineers."""
        engineers_data = {}
        for eng in engineers:
            data = self.load_engineer_data(eng['username'], eng.get('start_date'))
            engineers_data[eng['name']] = {**data, 'period': eng.get('period', 'N/A')}
        return engineers_data
    
    def _save_hub_html(self, html: str, output_dir: str) -> Path:
        """Save hub HTML and return path."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        (output_path / 'index.html').write_text(html)
        return output_path
    
    def _generate_additional_pages(self, engineers: list, engineers_data: dict, output_path: Path):
        """Generate detailed and weekly progression pages."""
        self._generate_detailed_comparison(engineers, engineers_data, output_path)
        self._generate_weekly_progression(engineers, engineers_data, output_path)
    
        eng_names = [e['name'] for e in engineers]
        
        # Prepare chart data with PR counts for tooltips
        weekly_labels = [f'W{i}' for i in range(1, 27)]
        colors = ['#667eea', '#f093fb', '#10b981', '#f59e0b']
        
        chart_datasets = []
        for idx, name in enumerate(eng_names):
            weekly_data = engineers_data[name]['weekly_progression'][:26]
            weekly_avgs = []
            weekly_prs = []
            weekly_comments = []
            
            for w in weekly_data:
                weekly_avgs.append(w['avg'])
                weekly_prs.append(w['prs'])
                weekly_comments.append(w['comments'])
            
            # Pad to 26 weeks if needed
            while len(weekly_avgs) < 26:
                weekly_avgs.append(0)
                weekly_prs.append(0)
                weekly_comments.append(0)
            
            chart_datasets.append(f'''{{
                label: '{name} ({engineers_data[name]["avg_per_pr"]} avg)',
                data: {json.dumps(weekly_avgs)},
                prs: {json.dumps(weekly_prs)},
                comments: {json.dumps(weekly_comments)},
                borderColor: '{colors[idx]}',
                backgroundColor: '{colors[idx]}20',
                tension: 0.4,
                fill: true,
                pointRadius: 3,
                pointHoverRadius: 6
            }}''')
        
        datasets_str = ',\n                    '.join(chart_datasets)
        
        # Build table header
        header_cols = ''.join(f'<th>{name}</th>' for name in eng_names)
        
        # Build peak average row
        peak_cells = []
        for name in eng_names:
            peak = engineers_data[name]['peak_avg']
            week = engineers_data[name]['peak_week']
            peak_cells.append(f'<td class="metric-value">{peak} (W{week})</td>')
        
        # Build final average row
        min_avg = min(engineers_data[name]['avg_per_pr'] for name in eng_names if engineers_data[name]['avg_per_pr'] > 0)
        final_cells = []
        for name in eng_names:
            avg = engineers_data[name]['avg_per_pr']
            badge = ' <span class="winner">Best</span>' if avg == min_avg else ''
            final_cells.append(f'<td class="metric-value">{avg}{badge}</td>')
        
        # Build improvement row
        max_improvement = max(engineers_data[name]['improvement'] for name in eng_names)
        improvement_cells = []
        for name in eng_names:
            improvement = engineers_data[name]['improvement']
            badge = ' <span class="winner">Best Improvement</span>' if improvement == max_improvement else ''
            improvement_cells.append(f'<td class="metric-value">{improvement}%{badge}</td>')
        
        # Build milestone rows
        milestone_rows_html = []
        for week in [4, 8, 12, 20, 26]:
            label = f"Week {week}" if week < 26 else "Week 26 (Final)"
            cells = []
            for name in eng_names:
                avg = engineers_data[name]['milestones'].get(week, 0)
                cells.append(f'<td class="metric-value">{avg if avg > 0 else 0}</td>')
            milestone_rows_html.append(f'<tr><td class="metric-label">{label}</td>{"".join(cells)}</tr>')
        
        # Build 6-month comparison rows
        max_prs = max(engineers_data[name]['total_prs'] for name in eng_names)
        prs_cells = []
        for name in eng_names:
            prs = engineers_data[name]['total_prs']
            badge = ' <span class="winner">Most</span>' if prs == max_prs else ''
            prs_cells.append(f'<td class="metric-value">{prs}{badge}</td>')
        
        max_comments = max(engineers_data[name]['total_valid'] for name in eng_names)
        comments_cells = []
        for name in eng_names:
            comments = engineers_data[name]['total_valid']
            badge = ' <span class="winner">Most</span>' if comments == max_comments else ''
            comments_cells.append(f'<td class="metric-value">{comments}{badge}</td>')
        
        avg_cells = []
        for name in eng_names:
            avg = engineers_data[name]['avg_per_pr']
            badge = ' <span class="winner">Best</span>' if avg == min_avg else ''
            avg_cells.append(f'<td class="metric-value">{avg}{badge}</td>')
        
        # Build individual dashboard links
        dashboard_cards = []
        for eng in engineers:
            name = eng['name']
            data = engineers_data[name]
            dashboard_cards.append(f'''<a href="../dashboards/pr_breakdown_{data['username']}.html" class="link-card">
                    <h3>{name}</h3>
                    <p>{eng["period"]} (26 weeks)</p>
                    <p style="font-size: 1.5em; margin-top: 10px;">{data['avg_per_pr']} avg/PR</p>
                    <p style="font-size: 0.9em; opacity: 0.9;">{data['total_prs']} PRs • {data['total_valid']} comments</p>
                </a>''')
        
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Case Study Comparison Hub</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1800px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .content {{ padding: 40px; }}
        .chart-section {{ background: #f8f9fa; padding: 30px; border-radius: 15px; margin-bottom: 30px; }}
        .chart-section h2 {{ font-size: 1.8em; color: #333; margin-bottom: 20px; text-align: center; }}
        .chart-container {{ position: relative; height: 400px; background: white; padding: 20px; border-radius: 10px; }}
        .comparison-table {{ width: 100%; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 30px; }}
        .comparison-table table {{ width: 100%; border-collapse: collapse; }}
        .comparison-table th {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: left; font-size: 1.1em; }}
        .comparison-table td {{ padding: 15px 20px; border-bottom: 1px solid #e9ecef; }}
        .comparison-table tr:last-child td {{ border-bottom: none; }}
        .comparison-table tr:hover {{ background: #f8f9fa; }}
        .metric-label {{ font-weight: 600; color: #333; }}
        .metric-value {{ font-size: 1.2em; font-weight: bold; color: #667eea; }}
        .winner {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 5px 15px; border-radius: 15px; font-size: 0.85em; font-weight: 600; }}
        .links-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
        .link-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 15px; text-align: center; text-decoration: none; display: block; transition: all 0.3s; }}
        .link-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
        .link-card h3 {{ font-size: 1.5em; margin-bottom: 10px; }}
        .link-card p {{ opacity: 0.9; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Case Study Comparison Hub</h1>
            <p>Comparative Analysis: {' vs '.join(eng_names)}</p>
            <p style="margin-top: 10px; font-size: 0.9em; opacity: 0.9;">✅ Updated with refined data (all inline comments included)</p>
        </div>
        
        <div class="content">
            <h2 style="margin-bottom: 20px; text-align: center; color: #333;">📊 PR Analysis</h2>
            <div class="links-grid" style="margin-bottom: 40px;">
                <a href="comparison_detailed.html" class="link-card">
                    <h3>6-Month Final Results</h3>
                    <p>Complete Period Analysis (~26 weeks)</p>
                    <p style="font-size: 0.9em; margin-top: 10px;">Final PRs, comments, and averages</p>
                </a>
            </div>
            
            <h2 style="margin-bottom: 20px; text-align: center; color: #333;">🎫 Jira Analysis</h2>
            <div class="links-grid" style="margin-bottom: 40px;">
                <a href="../jira/jira_comparison.html" class="link-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                    <h3>Jira Ticket Comparison</h3>
                    <p>Bug vs Feature Distribution</p>
                    <p style="font-size: 0.9em; margin-top: 10px;">Compare ticket types across engineers</p>
                </a>
            </div>
            
            <h2 style="margin-bottom: 20px; text-align: center; color: #333;">👤 Individual Analytics Dashboards</h2>
            <div class="links-grid" style="margin-bottom: 40px;">
                {''.join(dashboard_cards)}
            </div>
            
            <h2 style="margin: 40px 0 20px; text-align: center; color: #333;">📈 Quick Overview - Comments/PR</h2>
            <div class="comparison-table">
                <table>
                    <thead>
                        <tr>
                            <th>Comparison Type</th>
                            {header_cols}
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="background: #f8f9fa;">
                            <td colspan="{len(eng_names) + 1}" style="font-weight: 700; text-align: center; padding: 15px; color: #667eea;">WEEKLY PROGRESSION (PEAK → FINAL)</td>
                        </tr>
                        <tr>
                            <td class="metric-label">Peak Average</td>
                            {''.join(peak_cells)}
                        </tr>
                        <tr>
                            <td class="metric-label">Final Average</td>
                            {''.join(final_cells)}
                        </tr>
                        <tr>
                            <td class="metric-label">Improvement from Peak</td>
                            {''.join(improvement_cells)}
                        </tr>
                        <tr style="background: #f8f9fa;">
                            <td colspan="{len(eng_names) + 1}" style="font-weight: 700; text-align: center; padding: 15px; color: #667eea;">MILESTONE PROGRESSION (W4 → W26)</td>
                        </tr>
                        {''.join(milestone_rows_html)}
                        <tr style="background: #f8f9fa;">
                            <td colspan="{len(eng_names) + 1}" style="font-weight: 700; text-align: center; padding: 15px; color: #667eea;">6-MONTH COMPARISON (~26 WEEKS)</td>
                        </tr>
                        <tr>
                            <td class="metric-label">Total PRs (26w)</td>
                            {''.join(prs_cells)}
                        </tr>
                        <tr>
                            <td class="metric-label">Valid Comments (26w)</td>
                            {''.join(comments_cells)}
                        </tr>
                        <tr>
                            <td class="metric-label">Avg Comments/PR (26w)</td>
                            {''.join(avg_cells)}
                        </tr>
                    </tbody>
                </table>
            </div>
            
            <div class="chart-section" style="margin-top: 40px;">
                <h2>📈 Weekly Progression: Comments per PR Over Time (W1 → W26)</h2>
                <div class="chart-container">
                    <canvas id="progressionChart"></canvas>
                </div>
                <p style="text-align: center; margin-top: 15px; color: #666; font-size: 0.95em;">
                    💡 Lower is better • Tracks code quality improvement • Hover for details (avg / PRs)
                </p>
            </div>
        </div>
    </div>
    
    <script>
        const ctx = document.getElementById('progressionChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(weekly_labels)},
                datasets: [
                    {datasets_str}
                ]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        display: true,
                        position: 'top',
                        labels: {{
                            font: {{ size: 14 }},
                            padding: 15,
                            usePointStyle: true
                        }}
                    }},
                    tooltip: {{
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                        titleFont: {{ size: 14, weight: 'bold' }},
                        bodyFont: {{ size: 13 }},
                        padding: 12,
                        displayColors: true,
                        callbacks: {{
                            label: function(context) {{
                                const datasetIndex = context.datasetIndex;
                                const dataIndex = context.dataIndex;
                                const dataset = context.chart.data.datasets[datasetIndex];
                                const avg = dataset.data[dataIndex];
                                const prs = dataset.prs[dataIndex];
                                const comments = dataset.comments[dataIndex];
                                const name = dataset.label.split(' (')[0];
                                
                                if (prs === 0) {{
                                    return name + ': No PRs this week';
                                }}
                                
                                return name + ': ' + avg + ' avg / ' + prs + ' PR' + (prs > 1 ? 's' : '') + ' (' + comments + ' comments)';
                            }}
                        }}
                    }}
                }},
                interaction: {{
                    mode: 'nearest',
                    axis: 'x',
                    intersect: false
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: 'Avg Comments per PR',
                            font: {{ size: 14, weight: 'bold' }},
                            color: '#333'
                        }},
                        grid: {{ color: '#e9ecef' }},
                        ticks: {{ color: '#666' }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: 'Week Number',
                            font: {{ size: 14, weight: 'bold' }},
                            color: '#333'
                        }},
                        grid: {{ color: '#f8f9fa' }},
                        ticks: {{ color: '#666' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
'''
    
    def _generate_detailed_comparison(self, engineers, engineers_data, output_path):
        """Generate detailed comparison page with charts and milestone tables."""
        eng_names = [e['name'] for e in engineers]
        
        # Prepare chart data
        weekly_labels = [f'W{i}' for i in range(1, 27)]
        colors = ['#667eea', '#f093fb', '#10b981', '#f59e0b']
        
        chart_datasets = []
        for idx, name in enumerate(eng_names):
            weekly_avgs = [w['avg'] for w in engineers_data[name]['weekly_progression'][:26]]
            while len(weekly_avgs) < 26:
                weekly_avgs.append(0)
            
            chart_datasets.append(f'''{{
                label: '{name} ({engineers_data[name]["avg_per_pr"]} avg)',
                data: {json.dumps(weekly_avgs)},
                borderColor: '{colors[idx]}',
                backgroundColor: '{colors[idx]}20',
                tension: 0.4,
                fill: true,
                pointRadius: 3,
                pointHoverRadius: 6
            }}''')
        
        datasets_str = ',\n                    '.join(chart_datasets)
        
        # Build milestone table rows
        milestone_rows = []
        for week in [4, 8, 12, 20, 26]:
            cells = []
            for name in eng_names:
                avg = engineers_data[name]['milestones'].get(week, 0)
                cells.append(f'<td class="metric-value">{avg if avg > 0 else 0}</td>')
            milestone_rows.append(f'<tr><td class="metric-label">Week {week}</td>{"".join(cells)}</tr>')
        
        milestone_html = '\n                            '.join(milestone_rows)
        header_cols = ''.join(f'<th>{name}</th>' for name in eng_names)
        
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Complete Comparison Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1800px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .breadcrumb {{ display: flex; gap: 10px; margin: 20px 40px; align-items: center; flex-wrap: wrap; }}
        .breadcrumb a {{ background: #667eea; color: white; padding: 10px 25px; border-radius: 20px; text-decoration: none; font-size: 0.9em; transition: all 0.3s; }}
        .breadcrumb a:hover {{ background: #764ba2; transform: translateY(-2px); }}
        .breadcrumb span {{ color: #999; }}
        .content {{ padding: 40px; }}
        .chart-section {{ background: #f8f9fa; padding: 30px; border-radius: 15px; margin-bottom: 30px; }}
        .chart-section h2 {{ font-size: 1.8em; color: #333; margin-bottom: 20px; text-align: center; }}
        .chart-container {{ position: relative; height: 500px; background: white; padding: 20px; border-radius: 10px; }}
        .comparison-table {{ width: 100%; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .comparison-table table {{ width: 100%; border-collapse: collapse; }}
        .comparison-table th {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: left; font-size: 1.1em; }}
        .comparison-table td {{ padding: 15px 20px; border-bottom: 1px solid #e9ecef; }}
        .comparison-table tr:last-child td {{ border-bottom: none; }}
        .comparison-table tr:hover {{ background: #f8f9fa; }}
        .metric-label {{ font-weight: 600; color: #333; }}
        .metric-value {{ font-size: 1.2em; font-weight: bold; color: #667eea; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Complete Comparison Analysis</h1>
            <p>{' vs '.join(eng_names)}</p>
        </div>
        
        <div class="breadcrumb">
            <a href="index.html">🏠 Hub</a>
            <span>→</span>
            <span style="color: #667eea; font-weight: 600;">Complete Analysis</span>
        </div>
        
        <div class="content">
            <div class="chart-section">
                <h2>📈 Weekly Progression: Comments per PR Over Time</h2>
                <div class="chart-container">
                    <canvas id="progressionChart"></canvas>
                </div>
            </div>
            
            <div class="chart-section">
                <h2>🎯 Milestone Progression (W4 → W26)</h2>
                <div class="comparison-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Week</th>
                                {header_cols}
                            </tr>
                        </thead>
                        <tbody>
                            {milestone_html}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        const ctx = document.getElementById('progressionChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(weekly_labels)},
                datasets: [
                    {datasets_str}
                ]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        display: true,
                        position: 'top',
                        labels: {{
                            font: {{ size: 14 }},
                            padding: 15
                        }}
                    }},
                    tooltip: {{
                        mode: 'index',
                        intersect: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: 'Avg Comments per PR',
                            font: {{ size: 14, weight: 'bold' }}
                        }},
                        grid: {{ color: '#e9ecef' }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: 'Week',
                            font: {{ size: 14, weight: 'bold' }}
                        }},
                        grid: {{ color: '#e9ecef' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
'''
        
        # Save detailed page
        with open(output_path / 'comparison_detailed.html', 'w') as f:
            f.write(html)
    
    def _generate_weekly_progression(self, engineers, engineers_data, output_path):
        """Generate weekly progression page with interactive chart showing 'avg / x PRs' format."""
        eng_names = [e['name'] for e in engineers]
        
        # Prepare chart data with PR counts for tooltips
        weekly_labels = [f'W{i}' for i in range(1, 27)]
        colors = ['#667eea', '#f093fb', '#10b981', '#f59e0b']
        
        chart_datasets = []
        for idx, name in enumerate(eng_names):
            weekly_data = engineers_data[name]['weekly_progression'][:26]
            weekly_avgs = []
            weekly_prs = []
            weekly_comments = []
            
            for w in weekly_data:
                weekly_avgs.append(w['avg'])
                weekly_prs.append(w['prs'])
                weekly_comments.append(w['comments'])
            
            # Pad to 26 weeks if needed
            while len(weekly_avgs) < 26:
                weekly_avgs.append(0)
                weekly_prs.append(0)
                weekly_comments.append(0)
            
            chart_datasets.append(f'''{{
                label: '{name} ({engineers_data[name]["avg_per_pr"]} avg)',
                data: {json.dumps(weekly_avgs)},
                prs: {json.dumps(weekly_prs)},
                comments: {json.dumps(weekly_comments)},
                borderColor: '{colors[idx]}',
                backgroundColor: '{colors[idx]}20',
                tension: 0.4,
                fill: true,
                pointRadius: 3,
                pointHoverRadius: 6
            }}''')
        
        datasets_str = ',\n                    '.join(chart_datasets)
        
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Weekly Progression Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1800px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .breadcrumb {{ display: flex; gap: 10px; margin: 20px 40px; align-items: center; flex-wrap: wrap; }}
        .breadcrumb a {{ background: #667eea; color: white; padding: 10px 25px; border-radius: 20px; text-decoration: none; font-size: 0.9em; transition: all 0.3s; }}
        .breadcrumb a:hover {{ background: #764ba2; transform: translateY(-2px); }}
        .breadcrumb span {{ color: #999; }}
        .content {{ padding: 40px; }}
        .chart-section {{ background: #f8f9fa; padding: 30px; border-radius: 15px; margin-bottom: 30px; }}
        .chart-section h2 {{ font-size: 1.8em; color: #333; margin-bottom: 20px; text-align: center; }}
        .chart-container {{ position: relative; height: 500px; background: white; padding: 20px; border-radius: 10px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📈 Weekly Progression Analysis</h1>
            <p>Week-by-Week Trend (W1 → W26)</p>
        </div>
        
        <div class="breadcrumb">
            <a href="../../index.html">🏠 Home</a>
            <span>→</span>
            <a href="index.html">📊 Case Studies</a>
            <span>→</span>
            <span style="color: #667eea; font-weight: 600;">Weekly Progression</span>
        </div>
        
        <div class="content">
            <div class="chart-section">
                <h2>📊 Comments per PR Over Time</h2>
                <div class="chart-container">
                    <canvas id="progressionChart"></canvas>
                </div>
                <p style="text-align: center; margin-top: 15px; color: #666; font-size: 0.95em;">
                    💡 Lower is better • Tracks code quality improvement • Hover for details (avg / PRs)
                </p>
            </div>
        </div>
    </div>
    
    <script>
        const ctx = document.getElementById('progressionChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(weekly_labels)},
                datasets: [
                    {datasets_str}
                ]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        display: true,
                        position: 'top',
                        labels: {{
                            font: {{ size: 14 }},
                            padding: 15,
                            usePointStyle: true
                        }}
                    }},
                    tooltip: {{
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                        titleFont: {{ size: 14, weight: 'bold' }},
                        bodyFont: {{ size: 13 }},
                        padding: 12,
                        displayColors: true,
                        callbacks: {{
                            label: function(context) {{
                                const datasetIndex = context.datasetIndex;
                                const dataIndex = context.dataIndex;
                                const dataset = context.chart.data.datasets[datasetIndex];
                                const avg = dataset.data[dataIndex];
                                const prs = dataset.prs[dataIndex];
                                const comments = dataset.comments[dataIndex];
                                const name = dataset.label.split(' (')[0];
                                
                                if (prs === 0) {{
                                    return name + ': No PRs this week';
                                }}
                                
                                return name + ': ' + avg + ' avg / ' + prs + ' PR' + (prs > 1 ? 's' : '') + ' (' + comments + ' comments)';
                            }}
                        }}
                    }}
                }},
                interaction: {{
                    mode: 'nearest',
                    axis: 'x',
                    intersect: false
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: 'Avg Comments per PR',
                            font: {{ size: 14, weight: 'bold' }},
                            color: '#333'
                        }},
                        grid: {{ color: '#e9ecef' }},
                        ticks: {{ color: '#666' }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: 'Week Number',
                            font: {{ size: 14, weight: 'bold' }},
                            color: '#333'
                        }},
                        grid: {{ color: '#f8f9fa' }},
                        ticks: {{ color: '#666' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
'''
        
        with open(output_path / 'weekly_progression.html', 'w') as f:
            f.write(html)

