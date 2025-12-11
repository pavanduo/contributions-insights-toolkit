"""
Generate staff engineers comparison page.
"""
from pathlib import Path


class StaffComparisonGenerator:
    """Generate staff engineers ranking and comparison page."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
    
    def generate_comparison(self, engineers_data: list):
        """
        Generate staff comparison HTML.
        
        Args:
            engineers_data: List of engineer dicts with keys:
                rank, name, github, role, duo_age, period, prs, valid_comments, avg,
                special (optional), special_label (optional)
        """
        # Group by role
        platform_engineers = [e for e in engineers_data if e['role'] == 'Platform Engineer']
        staff_engineers = [e for e in engineers_data if e['role'] == 'Staff Software Engineer']
        senior_engineers = [e for e in engineers_data if e['role'] == 'Senior Software Engineer - Growth']
        
        # Calculate totals
        ranked = [e for e in engineers_data if e['rank'] is not None]
        total_ranked = len(ranked)
        total_prs = sum(e['prs'] for e in ranked)
        total_valid = sum(e['valid_comments'] for e in ranked)
        overall_avg = round(total_valid / total_prs, 2)
        
        # Generate cards HTML
        def generate_card(engineer):
            rank_str = f"#{engineer['rank']}" if engineer['rank'] else ""
            avg_str = f"{engineer['avg']}" if isinstance(engineer['avg'], int) else f"{engineer['avg']:.2f}"
            
            rank_badge_class = "rank-badge top" if engineer['rank'] and engineer['rank'] <= 3 else "rank-badge"
            card_class = "user-card special" if engineer.get('special') else "user-card"
            
            special_badge = f'<span class="special-badge">{engineer["special_label"]}</span>' if engineer.get('special') else ""
            
            href = f"dashboards/pr_breakdown_{engineer['github']}.html" if engineer.get('special') else "#"
            
            return f'''
                <a href="{href}" class="{card_class}">
                    {f'<span class="{rank_badge_class}">{rank_str} • {avg_str} comments/PR</span>' if rank_str else ''}
                    
                    {special_badge}
                    
                    <div class="user-name">{engineer['name']}</div>
                    <div class="user-github">@{engineer['github']}</div>
                    <div style="font-size: 0.8em; color: #999; margin-bottom: 5px;">👤 Duo age: {engineer['duo_age']}</div>
                    <div style="font-size: 0.85em; color: #888; margin-bottom: 10px;">📅 {engineer['period']}</div>
                    <div class="user-stats">
                        <div class="stat">
                            <div class="stat-value">{engineer['prs']}</div>
                            <div class="stat-label">PRs</div>
                        </div>
                        <div class="stat">
                            <div class="stat-value">{engineer['valid_comments']}</div>
                            <div class="stat-label">Valid</div>
                        </div>
                        <div class="stat">
                            <div class="avg-highlight">{avg_str}</div>
                        </div>
                    </div>
                    
                </a>
            '''
        
        platform_cards = '\n'.join(generate_card(e) for e in platform_engineers)
        staff_cards = '\n'.join(generate_card(e) for e in staff_engineers)
        senior_cards = '\n'.join(generate_card(e) for e in senior_engineers)
        
        # Build HTML
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Staff Engineers - Comment Browsers</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.1em; opacity: 0.9; }}
        .breadcrumb {{ display: flex; gap: 10px; margin: 20px 40px; align-items: center; }}
        .breadcrumb a {{ background: #667eea; color: white; padding: 10px 25px; border-radius: 20px; text-decoration: none; font-size: 0.9em; transition: all 0.3s; }}
        .breadcrumb a:hover {{ background: #764ba2; transform: translateY(-2px); }}
        .breadcrumb span {{ color: #999; }}
        .summary {{ padding: 30px 40px; background: #f8f9fa; border-bottom: 2px solid #e9ecef; }}
        .summary-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }}
        .summary-card {{ background: white; padding: 20px; border-radius: 10px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .summary-number {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        .summary-label {{ color: #666; font-size: 0.9em; margin-top: 5px; }}
        .content {{ padding: 40px; }}
        .user-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 20px; }}
        .user-card {{ background: #f8f9fa; padding: 25px; border-radius: 15px; border-left: 5px solid #667eea; transition: all 0.3s; text-decoration: none; display: block; }}
        .user-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(0,0,0,0.2); }}
        .user-card.special {{ border-left-color: #f093fb; border-left-width: 8px; }}
        .user-name {{ font-size: 1.3em; font-weight: bold; color: #333; margin-bottom: 5px; }}
        .user-github {{ color: #667eea; font-size: 0.9em; font-family: monospace; margin-bottom: 15px; }}
        .rank-badge {{ display: inline-block; background: #667eea; color: white; padding: 5px 12px; border-radius: 15px; font-size: 0.85em; font-weight: 600; margin-bottom: 10px; }}
        .rank-badge.top {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }}
        .user-stats {{ display: flex; gap: 20px; margin-top: 15px; justify-content: space-between; }}
        .stat {{ text-align: center; }}
        .stat-value {{ font-size: 1.5em; font-weight: bold; color: #667eea; }}
        .stat-label {{ font-size: 0.8em; color: #666; }}
        .avg-highlight {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 8px 16px; border-radius: 10px; font-size: 0.9em; font-weight: 700; }}
        .special-badge {{ background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); color: #333; padding: 5px 12px; border-radius: 15px; font-size: 0.8em; font-weight: 600; margin-top: 10px; display: inline-block; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>👥 Staff Engineers - Comment Browsers</h1>
            <p>Ranked by Average Comments per PR (26-Week Analysis)</p>
        </div>
        
        <div class="breadcrumb">
            <a href="index.html">🏠 Home</a>
            <span>→</span>
            <span style="color: #667eea; font-weight: 600;">👥 Staff Engineers</span>
        </div>
        
        <div class="summary">
            <div class="summary-grid">
                <div class="summary-card">
                    <div class="summary-number">{total_ranked}</div>
                    <div class="summary-label">Ranked Engineers</div>
                </div>
                <div class="summary-card">
                    <div class="summary-number">{total_prs:,}</div>
                    <div class="summary-label">Total PRs</div>
                </div>
                <div class="summary-card">
                    <div class="summary-number">{total_valid:,}</div>
                    <div class="summary-label">Valid Comments</div>
                </div>
                <div class="summary-card">
                    <div class="summary-number">{overall_avg}</div>
                    <div class="summary-label">Overall Avg/PR</div>
                </div>
            </div>
        </div>
        
        <div class="content">
            <h2 style="margin-bottom: 20px; color: #667eea; font-size: 1.8em;">🏗️ Platform Engineers</h2>
            <div class="user-grid">
{platform_cards}
            </div>

            <h2 style="margin-top: 50px; margin-bottom: 20px; color: #667eea; font-size: 1.8em;">🚀 Feature Engineers</h2>
            
            <h3 style="margin-bottom: 15px; color: #764ba2; font-size: 1.3em; margin-left: 10px;">Staff Software Engineers</h3>
            <div class="user-grid">
{staff_cards}
            </div>
            
            <h3 style="margin-top: 40px; margin-bottom: 15px; color: #764ba2; font-size: 1.3em; margin-left: 10px;">Senior Software Engineers - Growth</h3>
            <div class="user-grid">
{senior_cards}
            </div>
        </div>
    </div>
</body>
</html>
'''
        
        # Save page
        self.output_dir.mkdir(parents=True, exist_ok=True)
        staff_file = self.output_dir / 'staff_comparison.html'
        
        with open(staff_file, 'w') as f:
            f.write(html)
        
        return str(staff_file)

