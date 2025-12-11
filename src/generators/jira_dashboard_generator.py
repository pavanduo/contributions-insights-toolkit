"""
Generate Jira dashboard with sortable, filterable ticket table matching parent directory format.
"""
from pathlib import Path
from datetime import datetime
from collections import Counter


class JiraDashboardGenerator:
    """Generate Jira ticket dashboard."""
    
    # Bug classification tags
    BUG_TAGS = ['rc-shakira', 'shake-to-report', 'prioritized-by-gpt', 'design-quality']
    
    # Invalid classification tags
    INVALID_TAGS = ['duplicate', 'not-a-bug', 'no-design-available']
    
    # Ignored feature labels
    IGNORED_LABELS = ['duplicate_detected', 'log_summarized', 'localization-contractor', 'bug-triage']
    
    # Specific feature project labels (matches parent directory exactly)
    FEATURE_LABELS = [
        'amp-up-new-word',
        'rating-primer', 
        'resurrected-welcome-banner',
        'skip-exercises',
        'yir-2025'
    ]
    
    def __init__(self, output_dir: str = 'output/jira'):
        self.output_dir = Path(output_dir)
    
    def classify_ticket(self, ticket: dict) -> tuple:
        """
        Classify a ticket as Bug, Feature, or Invalid.
        
        Returns:
            (type, is_invalid, feature_label)
        """
        labels = ticket.get('labels', [])
        resolution = ticket.get('resolution', '')
        issue_type = ticket.get('issue_type', '')
        
        # Check if invalid
        is_invalid = False
        if any(tag in resolution.lower() for tag in ['not a bug', 'duplicate']):
            is_invalid = True
        if any(any(invalid_tag in label.lower() for invalid_tag in self.INVALID_TAGS) for label in labels):
            is_invalid = True
        
        # Check if bug
        is_bug = False
        if issue_type.lower() == 'bug':
            is_bug = True
        if any(any(bug_tag in label.lower() for bug_tag in self.BUG_TAGS) for label in labels):
            is_bug = True
        
        # Find feature label (must be exact match with known feature projects)
        feature_label = None
        for label in labels:
            label_lower = label.lower()
            if label_lower in self.IGNORED_LABELS:
                continue
            # Check if this label is a known feature project
            if label in self.FEATURE_LABELS or label_lower in self.FEATURE_LABELS:
                feature_label = label
                break
        
        # Determine type
        if is_bug:
            ticket_type = 'Bug'
        else:
            ticket_type = 'Feature'
        
        return ticket_type, is_invalid, feature_label
    
    def map_status(self, status: str) -> str:
        """Map status to simplified version."""
        status_lower = status.lower()
        
        if status_lower in ['confirmed']:
            return 'Open'
        if status_lower in ['to do']:
            return 'Open'
        if status_lower in ['merged', 'closed']:
            return 'Done'
        
        return status
    
    def generate_dashboard(self, username: str, tickets: list, period: str = None):
        """
        Generate Jira dashboard HTML matching parent directory format exactly.
        
        Args:
            username: Engineer's name
            tickets: List of ticket dicts with keys: key, summary, issue_type, priority,
                    reporter, created, status, labels, resolution
            period: Optional time period string (e.g., "Jun 9 - Dec 8, 2025")
        """
        # Classify all tickets
        classified_tickets = []
        bug_count = 0
        feature_count = 0
        invalid_count = 0
        status_counts = Counter()
        feature_labels = []
        
        for ticket in tickets:
            ticket_type, is_invalid, feature_label = self.classify_ticket(ticket)
            status = self.map_status(ticket.get('status', 'Unknown'))
            
            classified_ticket = {
                **ticket,
                'ticket_type': ticket_type,
                'is_invalid': is_invalid,
                'feature_label': feature_label,
                'mapped_status': status
            }
            classified_tickets.append(classified_ticket)
            
            # Count by type
            if is_invalid:
                invalid_count += 1
            elif ticket_type == 'Bug':
                bug_count += 1
            else:
                feature_count += 1
            
            # Count by status
            status_counts[status] += 1
            
            # Collect feature labels
            if feature_label and feature_label not in feature_labels:
                feature_labels.append(feature_label)
        
        feature_labels = sorted(feature_labels)
        
        # Generate status stat cards
        status_stat_cards = []
        for status, count in sorted(status_counts.items()):
            status_stat_cards.append(f'''
                <div class="stat">
                    <div class="stat-number">{count}</div>
                    <div class="stat-label">{status}</div>
                </div>
            ''')
        status_stats_html = ''.join(status_stat_cards)
        
        # Generate feature label filter buttons
        feature_filter_buttons = []
        for label in feature_labels:
            feature_filter_buttons.append(f'<button class="filter-btn" data-filter-feature="{label}">📍 {label}</button>')
        feature_filters_html = '\n            '.join(feature_filter_buttons)
        
        # Generate table rows
        rows_html = []
        for ticket in classified_tickets:
            row_class = 'invalid-row' if ticket['is_invalid'] else ''
            
            # Collect feature labels for data attribute
            feature_labels_list = []
            if ticket['feature_label']:
                feature_labels_list.append(ticket['feature_label'])
            feature_labels_attr = ','.join(feature_labels_list)
            
            # Format labels with feature label highlighting (emoji is in CSS/template)
            labels_html = []
            for label in ticket.get('labels', []):
                if label == ticket['feature_label']:
                    # Feature label - template already adds 📍 emoji
                    labels_html.append(f'<span class="feature-label">📍 {label}</span>')
                else:
                    labels_html.append(f'<span class="label-tag">{label}</span>')
            labels_str = ''.join(labels_html) if labels_html else '-'
            
            # Format reported info (reporter + date)
            reported_date = ticket.get('created', '')
            if reported_date:
                try:
                    # Handle various date formats
                    if 'T' in reported_date:
                        dt = datetime.fromisoformat(reported_date.replace('Z', '+00:00'))
                    else:
                        dt = datetime.strptime(reported_date, '%Y-%m-%d')
                    reported_date = dt.strftime('%Y-%m-%d')
                except:
                    pass
            
            reporter = ticket.get('reporter', 'Unknown')
            
            # Priority
            priority = ticket.get('priority', 'Unprioritized')
            if not priority or priority == 'None':
                priority = 'Unprioritized'
            priority_class = f"priority-{priority.lower().replace(' ', '-')}"
            
            # Status badge
            status = ticket['mapped_status']
            status_class = 'status-done' if status == 'Done' else 'status-badge'
            
            # Jira link
            jira_key = ticket.get('key', '')
            jira_link = f'https://duolingo.atlassian.net/browse/{jira_key}'
            
            rows_html.append(f'''
                    <tr class="{row_class}" data-type="{ticket['ticket_type']}" data-status="{status}" data-feature-labels="{feature_labels_attr}">
                        <td><a href="{jira_link}" class="issue-key" target="_blank">{jira_key}</a></td>
                        <td><span class="badge type-{ticket['ticket_type'].lower()}">{ticket['ticket_type']}</span></td>
                        <td><span class="badge {priority_class}">{priority}</span></td>
                        <td class="reported-info"><div class="reported-name">{reporter}</div><div class="reported-date">{reported_date}</div></td>
                        <td><span class="badge {status_class}">{status}</span></td>
                        <td class="summary">{ticket.get('summary', '')}</td>
                        <td>{labels_str}</td>
                    </tr>
            ''')
        
        rows_str = '\n'.join(rows_html)
        
        # Get unique statuses for filter buttons
        unique_statuses = sorted(status_counts.keys())
        status_filter_buttons = []
        for status in unique_statuses:
            status_filter_buttons.append(f'<button class="filter-btn" data-filter-status="{status}">{status}</button>')
        status_filters_html = '\n            '.join(status_filter_buttons)
        
        # Build HTML (matching parent directory exactly)
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{username} - Jira Tickets</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 95%;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .header p {{
            font-size: 1.1em;
            opacity: 0.95;
            margin: 10px 0;
        }}
        .stats {{
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 30px;
            flex-wrap: wrap;
        }}
        .stat {{
            background: rgba(255, 255, 255, 0.2);
            padding: 20px 30px;
            border-radius: 15px;
            min-width: 100px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            line-height: 1;
        }}
        .stat-label {{
            font-size: 0.95em;
            margin-top: 8px;
            opacity: 0.95;
        }}
        
        .controls {{
            padding: 25px 30px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
            display: flex;
            gap: 12px;
            align-items: center;
            flex-wrap: wrap;
        }}
        .search-box {{
            flex: 1;
            min-width: 250px;
            padding: 12px 20px;
            border: 2px solid #ddd;
            border-radius: 25px;
            font-size: 1em;
            transition: all 0.3s;
        }}
        .search-box:focus {{
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }}
        .filter-btn {{
            padding: 10px 20px;
            border: 2px solid #667eea;
            background: white;
            color: #667eea;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: 600;
            font-size: 0.9em;
            white-space: nowrap;
        }}
        .filter-btn.active {{
            background: #667eea;
            color: white;
        }}
        .filter-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }}
        
        .table-container {{
            padding: 30px;
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
        }}
        thead {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            position: sticky;
            top: 0;
            z-index: 10;
        }}
        th {{
            padding: 16px;
            text-align: left;
            font-weight: 600;
            cursor: pointer;
            user-select: none;
            transition: background 0.2s;
        }}
        th:hover {{
            background: rgba(255,255,255,0.1);
        }}
        th.sortable::after {{
            content: ' ⇅';
            opacity: 0.5;
            font-size: 0.9em;
        }}
        th.sorted-asc::after {{
            content: ' ▲';
            opacity: 1;
        }}
        th.sorted-desc::after {{
            content: ' ▼';
            opacity: 1;
        }}
        tbody tr {{
            border-bottom: 1px solid #e9ecef;
            transition: all 0.2s;
        }}
        tbody tr:hover {{
            background: #f8f9fa;
        }}
        tbody tr.invalid-row {{
            opacity: 0.75;
        }}
        td {{
            padding: 15px 16px;
            line-height: 1.5;
        }}
        td:last-child {{
            max-width: 250px;
            min-width: 200px;
            word-wrap: break-word;
            white-space: normal;
            line-height: 1.8;
            vertical-align: top;
        }}
        .reported-info {{
            line-height: 1.4;
        }}
        .reported-name {{
            font-weight: 500;
            color: #333;
        }}
        .reported-date {{
            font-size: 0.9em;
            color: #666;
            margin-top: 2px;
        }}
        .badge {{
            display: inline-block;
            padding: 5px 12px;
            border-radius: 15px;
            font-size: 0.85em;
            font-weight: 600;
            white-space: nowrap;
        }}
        .type-bug {{ background: #FFEBE6; color: #BF2600; }}
        .type-feature {{ background: #E3FCEF; color: #006644; }}
        .type-task {{ background: #DEEBFF; color: #0747A6; }}
        .priority-highest {{ background: #DE350B; color: white; }}
        .priority-high {{ background: #FF5630; color: white; }}
        .priority-medium {{ background: #FF8B00; color: white; }}
        .priority-low {{ background: #36B37E; color: white; }}
        .priority-lowest {{ background: #00875A; color: white; }}
        .priority-unprioritized {{ background: #DFE1E6; color: #42526E; }}
        .status-badge {{ background: #DFE1E6; color: #42526E; }}
        .status-progress {{ background: #0052CC; color: white; }}
        .status-done {{ background: #00875A; color: white; }}
        .status-review {{ background: #5243AA; color: white; }}
        .label-tag {{
            display: inline-block;
            background: #f4f5f7;
            color: #42526E;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.75em;
            margin: 2px 2px 4px 0;
            word-break: break-word;
            max-width: 100%;
        }}
        .feature-label {{
            display: inline-block;
            background: #DEEBFF;
            color: #0747A6;
            padding: 5px 12px;
            border-radius: 15px;
            font-size: 0.85em;
            font-weight: 600;
            margin: 2px 2px 4px 0;
            word-break: break-word;
            max-width: 100%;
        }}
        .no-results {{
            text-align: center;
            padding: 50px;
            color: #999;
            font-size: 1.2em;
        }}
        .issue-key {{
            font-weight: 600;
            color: #667eea;
            text-decoration: none;
        }}
        .issue-key:hover {{
            text-decoration: underline;
        }}
        .summary {{
            max-width: 500px;
            word-wrap: break-word;
            white-space: normal;
        }}
        .breadcrumb {{
            display: flex;
            gap: 10px;
            margin: 20px 30px;
            align-items: center;
        }}
        .breadcrumb a {{
            background: #667eea;
            color: white;
            padding: 10px 25px;
            border-radius: 20px;
            text-decoration: none;
            font-size: 0.9em;
            transition: all 0.3s;
        }}
        .breadcrumb a:hover {{
            background: #764ba2;
            transform: translateY(-2px);
        }}
        .breadcrumb span {{
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="breadcrumb">
        <a href="../index.html">🏠 Home</a>
        <span>→</span>
        <span style="color: #667eea; font-weight: 600;">🎫 Jira Tickets</span>
    </div>
    
    <div class="container">
        <div class="header">
            <h1>🎫 {username}'s Jira Tickets</h1>
            {f'<p>Last updated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>' if not period else f'<p>{period}</p>'}
            <div class="stats">
                <div class="stat">
                    <div class="stat-number">{len(tickets)}</div>
                    <div class="stat-label">Total Tickets</div>
                </div>
                <div class="stat" style="background: rgba(255, 107, 107, 0.3);">
                    <div class="stat-number">{bug_count}</div>
                    <div class="stat-label">Bugs</div>
                </div>
                <div class="stat" style="background: rgba(46, 213, 115, 0.3);">
                    <div class="stat-number">{feature_count}</div>
                    <div class="stat-label">Features</div>
                </div>
                <div class="stat" style="background: rgba(255, 193, 7, 0.3);">
                    <div class="stat-number">{invalid_count}</div>
                    <div class="stat-label">Invalid</div>
                </div>

                {status_stats_html}

            </div>
        </div>

        
        <div class="controls">
            <input type="text" class="search-box" id="searchBox" placeholder="🔍 Search tickets...">
            <button class="filter-btn active" data-filter="all">All Tickets</button>
            <button class="filter-btn" data-filter="Bug">All Bugs</button>
            <button class="filter-btn" data-filter="Feature">All Features</button>
            <span style="color: #666; margin: 0 10px; font-size: 1.5em;">|</span>
            <button class="filter-btn active" data-filter-status="all">All Statuses</button>
            {status_filters_html}
            {f'<span style="color: #666; margin: 0 10px; font-size: 1.5em;">|</span>' if feature_filters_html else ''}
            {f'<button class="filter-btn active" data-filter-feature="all">All Feature Labels</button>' if feature_filters_html else ''}
            {feature_filters_html}

        </div>
        
        <div class="table-container">
            <table id="ticketsTable">
                <thead>
                    <tr>
                        <th class="sortable" data-column="key">Jira Issue No</th>
                        <th class="sortable" data-column="type">Bug / Feature</th>
                        <th class="sortable" data-column="priority">Priority</th>
                        <th class="sortable" data-column="reporter">Reported Info</th>
                        <th class="sortable" data-column="status">Status</th>
                        <th class="sortable" data-column="summary">Summary</th>
                        <th>Labels</th>
                    </tr>
                </thead>
                <tbody>
{rows_str}
                </tbody>
            </table>
            <div id="noResults" class="no-results" style="display: none;">
                No tickets found matching your filters.
            </div>
        </div>
    </div>
    
    <script>
        // Filtering
        const searchBox = document.getElementById('searchBox');
        const filterBtns = document.querySelectorAll('.filter-btn');
        const rows = document.querySelectorAll('#ticketsTable tbody tr');
        const noResults = document.getElementById('noResults');
        const table = document.getElementById('ticketsTable');
        
        let activeTypeFilter = 'all';
        let activeStatusFilter = 'all';
        let activeFeatureLabelFilter = 'all';
        
        filterBtns.forEach(btn => {{
            btn.addEventListener('click', () => {{
                if (btn.dataset.filter) {{
                    // Type filter (All Tickets, All Bugs, All Features)
                    document.querySelectorAll('[data-filter]').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    activeTypeFilter = btn.dataset.filter;
                    // Reset status and feature filters when clicking type filters
                    activeStatusFilter = 'all';
                    activeFeatureLabelFilter = 'all';
                    document.querySelectorAll('[data-filter-status]').forEach(b => b.classList.remove('active'));
                    document.querySelector('[data-filter-status="all"]')?.classList.add('active');
                    document.querySelectorAll('[data-filter-feature]').forEach(b => b.classList.remove('active'));
                    document.querySelector('[data-filter-feature="all"]')?.classList.add('active');
                }} else if (btn.dataset.filterStatus) {{
                    // Status filter
                    document.querySelectorAll('[data-filter-status]').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    activeStatusFilter = btn.dataset.filterStatus;
                }} else if (btn.dataset.filterFeature) {{
                    // Feature label filter
                    document.querySelectorAll('[data-filter-feature]').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    activeFeatureLabelFilter = btn.dataset.filterFeature;
                }}
                applyFilters();
            }});
        }});
        
        searchBox.addEventListener('input', applyFilters);
        
        function applyFilters() {{
            const searchTerm = searchBox.value.toLowerCase();
            let visibleCount = 0;
            
            rows.forEach(row => {{
                const type = row.dataset.type;
                const status = row.dataset.status;
                const featureLabels = row.dataset.featureLabels || '';
                const text = row.textContent.toLowerCase();
                
                const matchesSearch = text.includes(searchTerm);
                const matchesType = activeTypeFilter === 'all' || type === activeTypeFilter;
                const matchesStatus = activeStatusFilter === 'all' || status === activeStatusFilter;
                const matchesFeatureLabel = activeFeatureLabelFilter === 'all' || 
                    (featureLabels && featureLabels.split(',').includes(activeFeatureLabelFilter));
                
                if (matchesSearch && matchesType && matchesStatus && matchesFeatureLabel) {{
                    row.style.display = '';
                    visibleCount++;
                }} else {{
                    row.style.display = 'none';
                }}
            }});
            
            table.style.display = visibleCount === 0 ? 'none' : 'table';
            noResults.style.display = visibleCount === 0 ? 'block' : 'none';
        }}
        
        // Sorting
        const headers = document.querySelectorAll('th.sortable');
        let currentSort = {{ column: null, ascending: true }};
        
        headers.forEach(header => {{
            header.addEventListener('click', () => {{
                const column = header.dataset.column;
                const ascending = currentSort.column === column ? !currentSort.ascending : true;
                
                sortTable(column, ascending);
                
                headers.forEach(h => {{
                    h.classList.remove('sorted-asc', 'sorted-desc');
                }});
                header.classList.add(ascending ? 'sorted-asc' : 'sorted-desc');
                
                currentSort = {{ column, ascending }};
            }});
        }});
        
        function sortTable(column, ascending) {{
            const tbody = table.querySelector('tbody');
            const rowsArray = Array.from(rows);
            
            rowsArray.sort((a, b) => {{
                let aValue = a.querySelector(`td:nth-child(${{getColumnIndex(column)}})`).textContent.trim();
                let bValue = b.querySelector(`td:nth-child(${{getColumnIndex(column)}})`).textContent.trim();
                
                // Handle dates
                if (column === 'created' || column === 'updated') {{
                    aValue = new Date(aValue);
                    bValue = new Date(bValue);
                }}
                
                if (aValue < bValue) return ascending ? -1 : 1;
                if (aValue > bValue) return ascending ? 1 : -1;
                return 0;
            }});
            
            rowsArray.forEach(row => tbody.appendChild(row));
        }}
        
        function getColumnIndex(column) {{
            const columns = ['key', 'type', 'priority', 'reporter', 'status', 'summary', 'labels'];
            return columns.indexOf(column) + 1;
        }}
    </script>
</body>
</html>
'''
        
        # Save dashboard
        self.output_dir.mkdir(parents=True, exist_ok=True)
        dashboard_file = self.output_dir / f'jira_{username}.html'
        
        with open(dashboard_file, 'w') as f:
            f.write(html)
        
        return str(dashboard_file)
