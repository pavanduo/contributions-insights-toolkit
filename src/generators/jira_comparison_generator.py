"""
Generate Jira case study comparison across multiple engineers.
"""
from pathlib import Path
from src.generators.jira_dashboard_generator import JiraDashboardGenerator


class JiraComparisonGenerator:
    """Generate Jira comparison page across engineers."""
    
    def __init__(self, output_dir: str = 'output/jira'):
        self.output_dir = Path(output_dir)
        self.classifier = JiraDashboardGenerator()
    
    def generate_comparison(self, engineers_data: list):
        """
        Generate Jira comparison page.
        
        Args:
            engineers_data: List of dicts with:
                - name: Engineer name
                - period: Time period
                - tickets: List of ticket dicts
        """
        # Analyze each engineer's data
        engineer_stats = []
        
        for eng_data in engineers_data:
            tickets = eng_data['tickets']
            bugs = 0
            features = 0
            invalid = 0
            
            for ticket in tickets:
                ticket_type, is_invalid, _ = self.classifier.classify_ticket(ticket)
                
                if is_invalid:
                    invalid += 1
                elif ticket_type == 'Bug':
                    bugs += 1
                else:
                    features += 1
            
            engineer_stats.append({
                'name': eng_data['name'],
                'period': eng_data['period'],
                'total': len(tickets),
                'bugs': bugs,
                'features': features,
                'invalid': invalid
            })
        
        # Find winners
        max_total = max(s['total'] for s in engineer_stats)
        max_bugs = max(s['bugs'] for s in engineer_stats)
        max_features = max(s['features'] for s in engineer_stats)
        
        # Build table rows
        eng_names = [s['name'] for s in engineer_stats]
        header_cols = ''.join(f'<th>{name}</th>' for name in eng_names)
        
        # Period row
        period_cells = ''.join(f'<td>{s["period"]}</td>' for s in engineer_stats)
        
        # Total tickets
        total_cells = []
        for s in engineer_stats:
            badge = ' <span class="winner">Most</span>' if s['total'] == max_total else ''
            total_cells.append(f'<td class="metric-value">{s["total"]}{badge}</td>')
        total_row = ''.join(total_cells)
        
        # Bugs
        bug_cells = []
        for s in engineer_stats:
            badge = ' <span class="winner">Most</span>' if s['bugs'] == max_bugs else ''
            bug_cells.append(f'<td class="metric-value">{s["bugs"]}{badge}</td>')
        bug_row = ''.join(bug_cells)
        
        # Features
        feature_cells = []
        for s in engineer_stats:
            badge = ' <span class="winner">Most</span>' if s['features'] == max_features else ''
            feature_cells.append(f'<td class="metric-value">{s["features"]}{badge}</td>')
        feature_row = ''.join(feature_cells)
        
        # Invalid
        invalid_cells = ''.join(f'<td class="metric-value">{s["invalid"]}</td>' for s in engineer_stats)
        
        # Build chart data
        bugs_data = [s['bugs'] for s in engineer_stats]
        features_data = [s['features'] for s in engineer_stats]
        invalid_data = [s['invalid'] for s in engineer_stats]
        labels = [s['name'].split()[0] for s in engineer_stats]  # First names
        
        # Build individual dashboard cards
        dashboard_cards = []
        for s in engineer_stats:
            # Determine filename (use lowercase, replace spaces with underscores)
            filename = 'jira_' + s['name'].replace(' ', '_') + '.html'
            dashboard_cards.append(f'''<a href="{filename}" class="link-card">
                    <h3>{s['name']}</h3>
                    <p>{s['period']}</p>
                    <p style="font-size: 1.5em; margin-top: 10px;">{s['total']} tickets</p>
                    <p style="font-size: 0.9em; opacity: 0.9;">{s['bugs']} bugs • {s['features']} features</p>
                </a>''')
        
        # Build HTML
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Jira Case Study Comparison</title>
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
        .comparison-table {{ width: 100%; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 30px; }}
        .comparison-table table {{ width: 100%; border-collapse: collapse; }}
        .comparison-table th {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: left; font-size: 1.1em; }}
        .comparison-table td {{ padding: 15px 20px; border-bottom: 1px solid #e9ecef; }}
        .comparison-table tr:last-child td {{ border-bottom: none; }}
        .comparison-table tr:hover {{ background: #f8f9fa; }}
        .metric-label {{ font-weight: 600; color: #333; }}
        .metric-value {{ font-size: 1.2em; font-weight: bold; color: #667eea; }}
        .winner {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 5px 15px; border-radius: 15px; font-size: 0.85em; font-weight: 600; }}
        .chart-section {{ background: #f8f9fa; padding: 30px; border-radius: 15px; margin-bottom: 30px; }}
        .chart-section h2 {{ font-size: 1.8em; color: #333; margin-bottom: 20px; text-align: center; }}
        .chart-container {{ position: relative; height: 400px; background: white; padding: 20px; border-radius: 10px; }}
        .links-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
        .link-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 15px; text-align: center; text-decoration: none; display: block; transition: all 0.3s; }}
        .link-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
        .link-card h3 {{ font-size: 1.5em; margin-bottom: 10px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎫 Jira Case Study Comparison</h1>
            <p>Ticket Analysis: {' vs '.join(eng_names)}</p>
        </div>
        
        <div class="breadcrumb">
            <a href="../index.html">🏠 Home</a>
            <span>→</span>
            <a href="../comparison/index.html">📊 Case Studies</a>
            <span>→</span>
            <span style="color: #667eea; font-weight: 600;">🎫 Jira Comparison</span>
        </div>
        
        <div class="content">
            <div class="comparison-table">
                <table>
                    <thead>
                        <tr>
                            <th>Metric</th>
                            {header_cols}
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td class="metric-label">Period</td>
                            {period_cells}
                        </tr>
                        <tr>
                            <td class="metric-label">Total Tickets</td>
                            {total_row}
                        </tr>
                        <tr>
                            <td class="metric-label">Bugs</td>
                            {bug_row}
                        </tr>
                        <tr>
                            <td class="metric-label">Features</td>
                            {feature_row}
                        </tr>
                        <tr>
                            <td class="metric-label">Invalid (Duplicates/Not a Bug)</td>
                            {invalid_cells}
                        </tr>
                    </tbody>
                </table>
            </div>
            
            <div class="chart-section">
                <h2>📊 Bug vs Feature Distribution</h2>
                <div class="chart-container">
                    <canvas id="typeChart"></canvas>
                </div>
            </div>
            
            <h2 style="margin: 40px 0 20px; text-align: center; color: #333;">🔗 Individual Jira Dashboards</h2>
            <div class="links-grid">
                {''.join(dashboard_cards)}
            </div>
        </div>
    </div>
    
    <script>
        const typeCtx = document.getElementById('typeChart').getContext('2d');
        new Chart(typeCtx, {{
            type: 'bar',
            data: {{
                labels: {labels},
                datasets: [
                    {{
                        label: 'Bugs',
                        data: {bugs_data},
                        backgroundColor: 'rgba(220, 38, 38, 0.8)',
                        borderColor: '#dc2626',
                        borderWidth: 2
                    }},
                    {{
                        label: 'Features',
                        data: {features_data},
                        backgroundColor: 'rgba(34, 197, 94, 0.8)',
                        borderColor: '#22c55e',
                        borderWidth: 2
                    }},
                    {{
                        label: 'Invalid',
                        data: {invalid_data},
                        backgroundColor: 'rgba(251, 146, 60, 0.8)',
                        borderColor: '#fb923c',
                        borderWidth: 2
                    }}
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
                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                        padding: 12
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: 'Number of Tickets',
                            font: {{ size: 14, weight: 'bold' }},
                            color: '#333'
                        }},
                        grid: {{ color: '#e9ecef' }}
                    }},
                    x: {{
                        grid: {{ display: false }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
'''
        
        # Save comparison page
        self.output_dir.mkdir(parents=True, exist_ok=True)
        comparison_file = self.output_dir / 'jira_comparison.html'
        
        with open(comparison_file, 'w') as f:
            f.write(html)
        
        return str(comparison_file)

