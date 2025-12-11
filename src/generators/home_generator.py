"""
Generate home page dashboard with links to all analyses.
"""
from pathlib import Path


class HomeGenerator:
    """Generate main dashboard home page."""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = Path(output_dir)
    
    def generate_home(self, username: str, pr_count: int = 0, jira_count: int = 0):
        """
        Generate home page dashboard.
        
        Args:
            username: GitHub username
            pr_count: Total PRs analyzed
            jira_count: Total Jira tickets (0 if not available)
        """
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Work Analysis Dashboard - {username}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        
        .container {{
            max-width: 900px;
            width: 100%;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 50px 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 3em;
            margin-bottom: 15px;
            font-weight: 700;
        }}
        
        .header .subtitle {{
            font-size: 1.3em;
            opacity: 0.95;
        }}
        
        .content {{
            padding: 60px 40px;
        }}
        
        .dashboard-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 30px;
        }}
        
        .dashboard-card {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            transition: all 0.3s;
            cursor: pointer;
            text-decoration: none;
            color: inherit;
            display: block;
            border: 3px solid transparent;
            position: relative;
            overflow: hidden;
        }}
        
        .dashboard-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
            opacity: 0;
            transition: opacity 0.3s;
        }}
        
        .dashboard-card:hover::before {{
            opacity: 1;
        }}
        
        .dashboard-card:hover {{
            transform: translateY(-10px);
            box-shadow: 0 15px 40px rgba(102, 126, 234, 0.4);
            border-color: #667eea;
        }}
        
        .pr-card {{
            background: linear-gradient(135deg, #e3f2fd 0%, #90caf9 100%);
        }}
        
        .pr-card:hover {{
            border-color: #0052CC;
            box-shadow: 0 15px 40px rgba(0, 82, 204, 0.4);
        }}
        
        .jira-card {{
            background: linear-gradient(135deg, #fff3e0 0%, #ffb74d 100%);
        }}
        
        .jira-card:hover {{
            border-color: #FF8B00;
            box-shadow: 0 15px 40px rgba(255, 139, 0, 0.4);
        }}
        
        .card-icon {{
            font-size: 4em;
            margin-bottom: 20px;
            display: block;
        }}
        
        .card-title {{
            font-size: 2em;
            font-weight: 700;
            margin-bottom: 15px;
            color: #333;
            position: relative;
            z-index: 1;
        }}
        
        .card-description {{
            font-size: 1.1em;
            color: #666;
            line-height: 1.8;
            position: relative;
            z-index: 1;
        }}
        
        .card-stats {{
            margin-top: 20px;
            padding-top: 20px;
            border-top: 2px solid rgba(0,0,0,0.1);
            font-size: 0.95em;
            color: #555;
            position: relative;
            z-index: 1;
        }}
        
        .footer {{
            text-align: center;
            padding: 30px;
            background: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }}
        
        @media (max-width: 768px) {{
            .dashboard-grid {{
                grid-template-columns: 1fr;
            }}
            
            .header h1 {{
                font-size: 2em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Work Analysis Dashboard</h1>
            <p class="subtitle">{username} • Track your PRs and Jira tickets</p>
        </div>
        
        <div class="content">
            <div class="dashboard-grid">
                <!-- PR Analysis Card -->
                <a href="dashboards/pr_breakdown_{username}.html" class="dashboard-card pr-card">
                    <span class="card-icon">🔀</span>
                    <h2 class="card-title">Pull Requests</h2>
                    <p class="card-description">
                        View complete breakdown, stats, and detailed analysis of all your PRs
                    </p>
                    <div class="card-stats">
                        ✓ {pr_count} PRs analyzed<br>
                        ✓ Quality metrics & breakdown<br>
                        ✓ Code review analysis
                    </div>
                </a>
                
                <!-- Jira Analysis Card -->
                {'<a href="jira/jira_' + username + '.html" class="dashboard-card jira-card">' if jira_count > 0 else '<div class="dashboard-card jira-card" style="opacity: 0.5; cursor: not-allowed;">'}
                    <span class="card-icon">🎫</span>
                    <h2 class="card-title">Jira Tickets</h2>
                    <p class="card-description">
                        {'View all tickets assigned to you with bug/feature classification' if jira_count > 0 else 'No Jira data available yet'}
                    </p>
                    <div class="card-stats">
                        {f'✓ {jira_count} tickets analyzed<br>' if jira_count > 0 else '✗ Not configured<br>'}
                        ✓ Bug/feature classification<br>
                        ✓ Status & priority tracking
                    </div>
                {'</a>' if jira_count > 0 else '</div>'}
            </div>
            
            <div style="padding: 20px 0;">
                <h2 style="text-align: center; color: #333; margin-bottom: 20px; font-size: 1.5em;">📈 Engineering Excellence</h2>
                <div class="dashboard-grid">
                    <!-- Case Study Comparison Card -->
                    <a href="comparison/index.html" class="dashboard-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                        <span class="card-icon">📊</span>
                        <h2 class="card-title">Case Study Comparison</h2>
                        <p class="card-description">
                            Comprehensive 26-week analysis comparing PR quality metrics across multiple engineers
                        </p>
                        <div class="card-stats">
                            ✓ Weekly progression analysis (W1 → W26)<br>
                            ✓ Comments per PR trends & improvement tracking<br>
                            ✓ Individual dashboard links
                        </div>
                    </a>
                    
                    <!-- Staff Comparison Card -->
                    <a href="staff_comparison.html" class="dashboard-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                        <span class="card-icon">👥</span>
                        <h2 class="card-title">Staff, Sr Ranking</h2>
                        <p class="card-description">
                            Ranked comparison of staff and senior engineers across platform and feature teams
                        </p>
                        <div class="card-stats">
                            ✓ 10 ranked engineers<br>
                            ✓ Platform vs Feature teams<br>
                            ✓ Detailed metrics & periods
                        </div>
                    </a>
                </div>
            </div>
        </div>
        
        <div class="footer">
            Last updated: <span id="lastUpdated"></span>
        </div>
    </div>
    
    <script>
        // Update last updated time
        document.getElementById('lastUpdated').textContent = new Date().toLocaleString();
    </script>
</body>
</html>
'''
        
        # Save home page
        self.output_dir.mkdir(parents=True, exist_ok=True)
        home_file = self.output_dir / 'index.html'
        
        with open(home_file, 'w') as f:
            f.write(html)
        
        return str(home_file)

