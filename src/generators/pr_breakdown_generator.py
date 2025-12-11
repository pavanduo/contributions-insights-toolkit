"""
PR Breakdown HTML Generator for contributions-insights-toolkit.
Generates interactive PR-by-PR breakdown with comment statistics.
"""

from datetime import datetime
from collections import defaultdict
from pathlib import Path
from typing import Dict, List


class PRBreakdownGenerator:
    """Generates PR breakdown HTML dashboard."""
    
    def __init__(self):
        """Initialize the generator."""
        pass
    
    @staticmethod
    def get_pr_quality_tier(valid_count: int) -> Dict:
        """
        Calculate PR quality tier based on valid comment count.
        
        Args:
            valid_count: Number of valid comments
            
        Returns:
            Dict with 'tier', 'label', 'color', 'description'
        """
        if valid_count == 0:
            return {'tier': 'diamond', 'label': 'Diamond', 'color': '#e8f4f8', 'description': 'Perfect'}
        elif valid_count <= 2:
            return {'tier': 'gold', 'label': 'Gold', 'color': '#fff8dc', 'description': 'Excellent'}
        elif valid_count <= 4:
            return {'tier': 'silver', 'label': 'Silver', 'color': '#f0f0f0', 'description': 'Good'}
        elif valid_count <= 7:
            return {'tier': 'copper', 'label': 'Copper', 'color': '#ffe4c4', 'description': 'Average'}
        elif valid_count <= 10:
            return {'tier': 'low', 'label': 'Average', 'color': '#ffebcd', 'description': 'Average'}
        elif valid_count <= 14:
            return {'tier': 'medium', 'label': 'Below Avg', 'color': '#ffd7a3', 'description': 'Below Avg'}
        elif valid_count <= 20:
            return {'tier': 'bad', 'label': 'Bad', 'color': '#ff9999', 'description': 'Very High'}
        else:
            return {'tier': 'worst', 'label': 'Worst', 'color': '#ff6666', 'description': 'Extreme'}
    
    def generate_breakdown(
        self,
        username: str,
        raw_comments: List[Dict],
        analyzed_data: Dict,
        output_path: str
    ) -> str:
        """
        Generate PR breakdown HTML dashboard.
        
        Args:
            username: GitHub username
            raw_comments: List of all raw comments
            analyzed_data: Analyzed comments with 'valid', 'ignored', 'stats'
            output_path: Path to save HTML file
            
        Returns:
            Path to generated HTML file
        """
        # Count AI reviews
        ai_review_count = sum(
            1 for c in raw_comments 
            if any(ai in (c.get('author', '') or c.get('comment_author', '')).lower() 
                   for ai in ['graphite', 'copilot'])
        )
        
        # Group by PR
        raw_by_pr = defaultdict(list)
        for c in raw_comments:
            pr_num = c.get('pr_number')
            if pr_num:
                raw_by_pr[pr_num].append(c)
        
        valid_by_pr = defaultdict(list)
        ignored_by_pr = defaultdict(list)
        
        for c in analyzed_data['valid']:
            pr_num = c.get('pr_number')
            if pr_num:
                valid_by_pr[pr_num].append(c)
        
        for c in analyzed_data['ignored']:
            pr_num = c.get('pr_number')
            if pr_num:
                ignored_by_pr[pr_num].append(c)
        
        all_prs = sorted(set(raw_by_pr.keys()))
        
        # Calculate PR quality tier distribution
        tier_distribution = {
            'diamond': 0, 'gold': 0, 'silver': 0, 'copper': 0,
            'low': 0, 'medium': 0, 'bad': 0, 'worst': 0
        }
        
        for pr_num in all_prs:
            valid_count = len(valid_by_pr.get(pr_num, []))
            tier_info = self.get_pr_quality_tier(valid_count)
            tier_distribution[tier_info['tier']] += 1
        
        # Calculate acceptable vs unacceptable
        # Acceptable: Diamond (0), Gold (1-2), Silver (3-4), Copper (5-7)
        acceptable_count = (tier_distribution['diamond'] + tier_distribution['gold'] + 
                           tier_distribution['silver'] + tier_distribution['copper'])
        # Unacceptable: Average (8-10), Below Avg (11-14), Bad (15-20), Worst (21+)
        unacceptable_count = (tier_distribution['low'] + tier_distribution['medium'] + 
                             tier_distribution['bad'] + tier_distribution['worst'])
        
        # Generate HTML
        html = self._generate_html_content(
            username=username,
            all_prs=all_prs,
            raw_comments=raw_comments,
            analyzed_data=analyzed_data,
            raw_by_pr=raw_by_pr,
            valid_by_pr=valid_by_pr,
            ignored_by_pr=ignored_by_pr,
            ai_review_count=ai_review_count,
            tier_distribution=tier_distribution,
            acceptable_count=acceptable_count,
            unacceptable_count=unacceptable_count
        )
        
        # Save to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write(html)
        
        return str(output_file)
    
    def _generate_html_content(
        self,
        username: str,
        all_prs: List[int],
        raw_comments: List[Dict],
        analyzed_data: Dict,
        raw_by_pr: Dict,
        valid_by_pr: Dict,
        ignored_by_pr: Dict,
        ai_review_count: int,
        tier_distribution: Dict,
        acceptable_count: int,
        unacceptable_count: int
    ) -> str:
        """Generate the full HTML content."""
        
        pr_count = len(all_prs)
        valid_count = len(analyzed_data['valid'])
        ignored_count = len(analyzed_data['ignored'])
        original_count = len(raw_comments)
        avg_valid = valid_count / pr_count if pr_count > 0 else 0
        
        # Calculate tier percentages
        tier_percentages = {}
        for tier, count in tier_distribution.items():
            percentage = (count / pr_count * 100) if pr_count > 0 else 0
            tier_percentages[tier] = percentage
        
        # Calculate acceptable/unacceptable percentages
        acceptable_pct = (acceptable_count / pr_count * 100) if pr_count > 0 else 0
        unacceptable_pct = (unacceptable_count / pr_count * 100) if pr_count > 0 else 0
        
        # Get tier badge emoji for average comments/PR
        avg_tier_info = self.get_pr_quality_tier(int(avg_valid))
        tier_emoji_map = {
            'diamond': '💎',
            'gold': '🥇',
            'silver': '🥈',
            'copper': '🥉',
            'low': '📊',
            'medium': '⚠️',
            'bad': '⛔',
            'worst': '🚨'
        }
        avg_tier_emoji = tier_emoji_map.get(avg_tier_info['tier'], '📊')
        
        # Prepare PR comments data for JavaScript
        import json
        pr_comments_data = {}
        for pr_num in all_prs:
            pr_comments_data[str(pr_num)] = {
                'title': raw_by_pr[pr_num][0].get('pr_title', 'N/A'),
                'url': raw_by_pr[pr_num][0].get('pr_url', f'https://github.com/duolingo/duolingo-android/pull/{pr_num}'),
                'comments': [
                    {
                        'author': c.get('author') or c.get('comment_author', ''),
                        'body': c.get('body') or c.get('comment_body', ''),
                        'url': c.get('url') or c.get('comment_url', ''),
                        'created_at': c.get('created_at', '')
                    }
                    for c in valid_by_pr.get(pr_num, [])
                ]
            }
        pr_comments_json = json.dumps(pr_comments_data)
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{pr_count} PRs Breakdown - {username}</title>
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
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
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
        
        .header .subtitle {{
            font-size: 1.2em;
            opacity: 0.95;
        }}
        
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px 40px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }}
        
        .section-header {{
            padding: 20px 40px 0;
            font-size: 18px;
            font-weight: 600;
            color: #333;
        }}
        
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .stat-card .label {{
            font-size: 0.85em;
            color: #666;
            margin-bottom: 8px;
            white-space: nowrap;
        }}
        
        .stat-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        
        .stat-card.gray .value {{
            color: #999;
        }}
        
        .controls {{
            padding: 20px 40px;
            background: white;
            border-bottom: 2px solid #e9ecef;
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }}
        
        .search-box {{
            flex: 1;
            min-width: 300px;
        }}
        
        .search-box input {{
            width: 100%;
            padding: 10px 15px;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            font-size: 1em;
        }}
        
        .search-box input:focus {{
            outline: none;
            border-color: #667eea;
        }}
        
        .filter-buttons {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        
        .filter-btn {{
            padding: 10px 20px;
            border: 2px solid #667eea;
            background: white;
            color: #667eea;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9em;
            transition: all 0.3s;
        }}
        
        .filter-btn:hover {{
            background: #667eea;
            color: white;
        }}
        
        .filter-btn.active {{
            background: #667eea;
            color: white;
        }}
        
        .table-container {{
            padding: 40px;
            overflow-x: auto;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            cursor: pointer;
            user-select: none;
            position: sticky;
            top: 0;
            z-index: 10;
        }}
        
        th:hover {{
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        }}
        
        th::after {{
            content: ' ↕';
            opacity: 0.5;
        }}
        
        td {{
            padding: 15px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        tr:hover {{
            background: #f8f9fa;
        }}
        
        .pr-number {{
            font-weight: bold;
            color: #667eea;
        }}
        
        .pr-number a {{
            color: #667eea;
            text-decoration: none;
        }}
        
        .pr-number a:hover {{
            text-decoration: underline;
        }}
        
        .comment-count {{
            text-align: center;
            font-weight: 600;
        }}
        
        .valid-count {{
            text-align: center;
            color: #28a745;
            font-weight: 600;
        }}
        
        .ignored-count {{
            text-align: center;
            color: #dc3545;
            font-weight: 600;
        }}
        
        .percentage {{
            text-align: center;
            font-size: 0.9em;
            color: #666;
        }}
        
        .tier-badge {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.75em;
            font-weight: 500;
            margin-left: 8px;
            opacity: 0.85;
        }}
        
        .tier-diamond {{ background: #e8f4f8; color: #5a7d8c; border: 1px solid #b0d4de; }}
        .tier-gold {{ background: #fff8dc; color: #8b7d55; border: 1px solid #e6d7a3; }}
        .tier-silver {{ background: #f0f0f0; color: #666; border: 1px solid #d0d0d0; }}
        .tier-copper {{ background: #ffe4c4; color: #8b6f47; border: 1px solid #e6c9a3; }}
        .tier-low {{ background: #ffebcd; color: #8b7355; border: 1px solid #e6d4b3; }}
        .tier-medium {{ background: #ffd7a3; color: #8b5a00; border: 1px solid #e6c08a; }}
        .tier-bad {{ background: #ff9999; color: #8b0000; border: 1px solid #e68080; }}
        .tier-worst {{ background: #ff6666; color: #fff; border: 1px solid #e64d4d; }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }}
        
        /* Clickable PR rows */
        .pr-row {{
            cursor: pointer;
            transition: background-color 0.2s;
        }}
        
        .pr-row:hover {{
            background-color: #f5f8ff !important;
        }}
        
        /* Modal */
        .modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            overflow: auto;
            background-color: rgba(0,0,0,0.6);
        }}
        
        .modal-content {{
            background-color: #fefefe;
            margin: 2% auto;
            padding: 0;
            border: 1px solid #888;
            border-radius: 12px;
            width: 90%;
            max-width: 1200px;
            max-height: 90vh;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
        }}
        
        .modal-header {{
            padding: 20px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 12px 12px 0 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .modal-header h2 {{
            margin: 0;
            font-size: 1.5em;
        }}
        
        .close {{
            color: white;
            font-size: 32px;
            font-weight: bold;
            cursor: pointer;
            line-height: 1;
        }}
        
        .close:hover {{
            opacity: 0.8;
        }}
        
        .modal-body {{
            padding: 30px;
            overflow-y: auto;
            flex: 1;
        }}
        
        .category-section {{
            margin-bottom: 30px;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            overflow: hidden;
        }}
        
        .category-header {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 15px 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: background 0.3s;
        }}
        
        .category-header:hover {{
            background: linear-gradient(135deg, #e3e7ec 0%, #b3bfd2 100%);
        }}
        
        .category-title {{
            font-size: 1.1em;
            font-weight: 600;
            color: #333;
        }}
        
        .category-count {{
            background: #667eea;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
        }}
        
        .category-comments {{
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease-out;
        }}
        
        .category-comments.expanded {{
            max-height: 5000px;
        }}
        
        .comment-item {{
            padding: 15px 20px;
            border-bottom: 1px solid #f0f0f0;
            background: #fafbfc;
        }}
        
        .comment-item:last-child {{
            border-bottom: none;
        }}
        
        .comment-meta {{
            font-size: 0.85em;
            color: #666;
            margin-bottom: 8px;
        }}
        
        .comment-link {{
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }}
        
        .comment-link:hover {{
            text-decoration: underline;
        }}
        
        .comment-body {{
            padding: 10px;
            background: white;
            border-left: 3px solid #667eea;
            border-radius: 4px;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .summary {{
                grid-template-columns: 1fr;
            }}
            
            .controls {{
                flex-direction: column;
                align-items: stretch;
            }}
            
            .search-box {{
                min-width: auto;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1 style="font-size: 2.5em; font-weight: 600; margin-bottom: 25px;">{username}</h1>
            <div style="display: flex; gap: 15px; justify-content: center; align-items: center;">
                <a href="#" 
                   style="display: inline-block; padding: 10px 20px; background: rgba(255,255,255,0.9); 
                          color: #667eea; text-decoration: none; border-radius: 8px; font-weight: 600;
                          transition: all 0.3s ease;">
                    📊 View PRs Analysis
                </a>
                <span style="color: rgba(255,255,255,0.6); font-size: 1.2em;">|</span>
                <a href="../analysis/{username}_code_review_analysis.html" 
                   style="display: inline-block; padding: 10px 20px; background: rgba(255,255,255,0.2); 
                          color: white; text-decoration: none; border-radius: 8px; font-weight: 500;
                          border: 2px solid rgba(255,255,255,0.3); transition: all 0.3s ease;">
                    📚 View Code Review Analysis →
                </a>
            </div>
        </div>
        
        <div class="summary">
            <div class="stat-card">
                <div class="label">Total PRs</div>
                <div class="value">{pr_count}</div>
            </div>
            <div class="stat-card">
                <div class="label">Valid</div>
                <div class="value">{valid_count}</div>
            </div>
            <div class="stat-card">
                <div class="label">comments/PR</div>
                <div class="value">{avg_valid:.1f} {avg_tier_emoji}</div>
            </div>
            <div class="stat-card gray">
                <div class="label">Original</div>
                <div class="value">{original_count}</div>
            </div>
            <div class="stat-card gray">
                <div class="label">Ignored</div>
                <div class="value">{ignored_count}</div>
            </div>
        </div>
        
        <div class="section-header" style="margin-top: 40px; margin-bottom: 15px; font-size: 18px; color: #333;">
            📊 PR Quality Distribution
        </div>
        
        <div class="summary" style="grid-template-columns: 1fr 1fr;">
            <div class="stat-card" style="background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); border-left: 4px solid #4caf50;">
                <div class="label">✅ Acceptable (0-7)</div>
                <div class="value" style="color: #2e7d32;">{acceptable_pct:.1f}% <span style="font-size: 0.5em; color: #666;">({acceptable_count}/{pr_count})</span></div>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%); border-left: 4px solid #f44336;">
                <div class="label">❌ Unacceptable (8+)</div>
                <div class="value" style="color: #c62828;">{unacceptable_pct:.1f}% <span style="font-size: 0.5em; color: #666;">({unacceptable_count}/{pr_count})</span></div>
            </div>
        </div>
        
        <div class="summary" style="grid-template-columns: repeat(8, 1fr); overflow-x: auto;">
            <div class="stat-card" style="background: #e8f4f8; border-left: 4px solid #b0d4de;">
                <div class="label">💎 Diamond (0)</div>
                <div class="value">{tier_percentages['diamond']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #fff8dc; border-left: 4px solid #e6d7a3;">
                <div class="label">🥇 Gold (1-2)</div>
                <div class="value">{tier_percentages['gold']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #f0f0f0; border-left: 4px solid #d0d0d0;">
                <div class="label">🥈 Silver (3-4)</div>
                <div class="value">{tier_percentages['silver']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #ffe4c4; border-left: 4px solid #e6c9a3;">
                <div class="label">🥉 Copper (5-7)</div>
                <div class="value">{tier_percentages['copper']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #ffebcd; border-left: 4px solid #e6d4b3;">
                <div class="label">📊 Average (8-10)</div>
                <div class="value">{tier_percentages['low']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #ffd7a3; border-left: 4px solid #e6c08a;">
                <div class="label">⚠️ Below Avg (11-14)</div>
                <div class="value">{tier_percentages['medium']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #ff9999; border-left: 4px solid #e68080;">
                <div class="label">⛔ Bad (15-20)</div>
                <div class="value">{tier_percentages['bad']:.1f}%</div>
            </div>
            <div class="stat-card" style="background: #ff6666; border-left: 4px solid #e64d4d;">
                <div class="label">🚨 Worst (21+)</div>
                <div class="value">{tier_percentages['worst']:.1f}%</div>
            </div>
        </div>
        
        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="🔍 Search PRs by number or title...">
            </div>
            <div class="filter-buttons">
                <button class="filter-btn active" onclick="filterPRs('all')">All PRs</button>
                <button class="filter-btn" onclick="filterPRs('excellent')">Excellent (Diamond-Silver)</button>
                <button class="filter-btn" onclick="filterPRs('concerning')">Concerning (Medium+)</button>
            </div>
        </div>
        
        <div class="table-container">
            <table id="prTable">
                <thead>
                    <tr>
                        <th onclick="sortTable(0)">PR No</th>
                        <th onclick="sortTable(1)">Summary</th>
                        <th onclick="sortTable(2)">Original</th>
                        <th onclick="sortTable(3)">Valid</th>
                        <th onclick="sortTable(4)">Ignored</th>
                        <th onclick="sortTable(5)">% Valid</th>
                    </tr>
                </thead>
                <tbody>
"""
        
        # Add table rows
        for pr_num in all_prs:
            original = len(raw_by_pr[pr_num])
            valid = len(valid_by_pr[pr_num])
            ignored = len(ignored_by_pr[pr_num])
            percentage = round((valid / original * 100), 1) if original > 0 else 0
            
            title = raw_by_pr[pr_num][0].get('pr_title', 'N/A')
            pr_url = raw_by_pr[pr_num][0].get('pr_url', f'https://github.com/duolingo/duolingo-android/pull/{pr_num}')
            
            html += f"""                    <tr data-original="{original}" data-valid="{valid}" data-pr="{pr_num}" class="pr-row" onclick="openPRAnalysis({pr_num})">
                        <td class="pr-number"><a href="{pr_url}" target="_blank" onclick="event.stopPropagation()">#{pr_num}</a></td>
                        <td>{title}</td>
                        <td class="comment-count">{original}</td>
                        <td class="valid-count">{valid}</td>
                        <td class="ignored-count">{ignored}</td>
                        <td class="percentage">{percentage}% <span style="color:#667eea;font-weight:bold;float:right;margin-right:10px;">›</span></td>
                    </tr>
"""
        
        html += f"""                </tbody>
            </table>
        </div>
        
        <div class="footer">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Valid: {valid_count} | Avg: {avg_valid:.1f}/PR
        </div>
    </div>
    
    <!-- PR Review Analysis Modal -->
    <div id="prAnalysisModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2 id="modalTitle">PR Review Analysis</h2>
                <span class="close" onclick="closeModal()">&times;</span>
            </div>
            <div id="modalBody" class="modal-body">
                Loading...
            </div>
        </div>
    </div>
    
    <script>
        // Search functionality
        document.getElementById('searchInput').addEventListener('keyup', function() {{
            const searchValue = this.value.toLowerCase();
            const rows = document.querySelectorAll('#prTable tbody tr');
            
            rows.forEach(row => {{
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(searchValue) ? '' : 'none';
            }});
        }});
        
        // Filter functionality
        function filterPRs(filter) {{
            const rows = document.querySelectorAll('#prTable tbody tr');
            const buttons = document.querySelectorAll('.filter-btn');
            
            // Update active button
            buttons.forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            rows.forEach(row => {{
                const valid = parseInt(row.dataset.valid);
                
                let show = true;
                
                if (filter === 'excellent') {{
                    // Diamond (0), Gold (1-2), Silver (3-4)
                    show = valid <= 4;
                }} else if (filter === 'concerning') {{
                    // Medium (11-15), Bad (15-20), Worst (21+)
                    show = valid >= 11;
                }}
                // 'all' shows everything by default
                
                row.style.display = show ? '' : 'none';
            }});
        }}
        
        // Sort functionality
        let sortDirection = {{}};
        
        function sortTable(columnIndex) {{
            const table = document.getElementById('prTable');
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            
            // Toggle sort direction
            sortDirection[columnIndex] = !sortDirection[columnIndex];
            const ascending = sortDirection[columnIndex];
            
            rows.sort((a, b) => {{
                let aValue, bValue;
                
                if (columnIndex === 0) {{
                    // PR number
                    aValue = parseInt(a.cells[0].textContent.replace('#', ''));
                    bValue = parseInt(b.cells[0].textContent.replace('#', ''));
                }} else if (columnIndex >= 2 && columnIndex <= 5) {{
                    // Numeric columns
                    aValue = parseFloat(a.cells[columnIndex].textContent);
                    bValue = parseFloat(b.cells[columnIndex].textContent);
                }} else {{
                    // Text column
                    aValue = a.cells[columnIndex].textContent.toLowerCase();
                    bValue = b.cells[columnIndex].textContent.toLowerCase();
                }}
                
                if (aValue < bValue) return ascending ? -1 : 1;
                if (aValue > bValue) return ascending ? 1 : -1;
                return 0;
            }});
            
            // Rebuild table
            rows.forEach(row => tbody.appendChild(row));
        }}
        
        // PR Comments Data
        const prCommentsData = {pr_comments_json};
        
        // Enhanced categorization logic with confidence scoring
        const CATEGORY_DEFINITIONS = {{
            'RxJava & Reactive Patterns': {{
                strong: [
                    /\\b(observable|flowable|single|completable|maybe)\\b/i,
                    /\\b(subscribe|disposable|dispose|subscription)\\b/i,
                    /\\b(switchmap|flatmap|map|filter|combinelatest)\\b/i,
                    /\\brxjava\\b/i,
                    /\\breactive\\s+stream/i
                ],
                weak: [/\\basync\\b/i, /\\bstream\\b/i, /\\bemit\\b/i]
            }},
            'Coroutines & Flow': {{
                strong: [
                    /\\bcoroutine/i,
                    /\\bsuspend\\s+fun/i,
                    /\\bflow\\b.*\\bcollect/i,
                    /\\blaunch\\b.*\\bscope/i,
                    /\\bwithcontext/i,
                    /\\bviewmodelscope/i,
                    /\\blifecyclescope/i
                ],
                weak: [/\\basync/i, /\\bawait/i]
            }},
            'Experiments & A/B Testing': {{
                strong: [
                    /\\bexperiment/i,
                    /\\b(treatment|control|variant)/i,
                    /\\bgettreatment/i,
                    /\\bcondition\\s+and\\s+treat/i,
                    /\\bab\\s+test/i,
                    /\\bfeature\\s+flag/i
                ],
                weak: [/\\btest\\s+group/i, /\\benable.*feature/i]
            }},
            'Naming & Code Clarity': {{
                strong: [
                    /\\b(rename|renaming|name|naming)\\b/i,
                    /\\bshould\\s+be\\s+(called|named)/i,
                    /\\b(confusing|unclear|misleading)\\s+(name|variable|function)/i,
                    /\\bbetter\\s+name/i,
                    /\\bmore\\s+(descriptive|clear|explicit)/i
                ],
                weak: [/\\bclarify/i, /\\bwhat\\s+is\\s+this/i]
            }},
            'Architecture & Code Structure': {{
                strong: [
                    /\\b(refactor|refactoring)\\b/i,
                    /\\b(extract|move|separate)\\s+(to|into|from)/i,
                    /\\barchitecture/i,
                    /\\bdesign\\s+pattern/i,
                    /\\bseparation\\s+of\\s+concerns/i,
                    /\\b(viewmodel|repository|usecase)\\s+pattern/i
                ],
                weak: [/\\borganize/i, /\\bstructure/i, /\\bmodularize/i]
            }},
            'Logic & Correctness': {{
                strong: [
                    /\\b(bug|incorrect|wrong|error|issue)\\b/i,
                    /\\bshould\\s+(not\\s+)?be\\b/i,
                    /\\b(edge\\s+case|corner\\s+case)/i,
                    /\\b(npe|nullpointerexception|crash|fail)/i,
                    /\\bmissing\\s+(check|validation|handling)/i
                ],
                weak: [/\\bproblem/i, /\\bwhy\\s+(is|are|do|does)/i]
            }},
            'Testing Strategy': {{
                strong: [
                    /\\bunit\\s+test/i,
                    /\\btest\\s+(case|coverage|strategy)/i,
                    /\\b(mock|mockk|verify|assert)/i,
                    /\\b@test\\b/i,
                    /\\bintegration\\s+test/i,
                    /\\bshould\\s+add\\s+test/i
                ],
                weak: [/\\btest\\b/i, /\\bverify/i]
            }},
            'Documentation & Comments': {{
                strong: [
                    /\\b(kdoc|javadoc|documentation)\\b/i,
                    /\\badd\\s+(comment|doc)/i,
                    /\\b@(param|return|throws|see)/i,
                    /\\bexplain\\s+(this|why|what)/i,
                    /\\bcomment\\s+should/i
                ],
                weak: [/\\bdocument/i, /\\bdescribe/i]
            }},
            'Performance & Optimization': {{
                strong: [
                    /\\b(performance|optimize|optimization)\\b/i,
                    /\\bmemory\\s+(leak|usage|allocation)/i,
                    /\\bslow|inefficient/i,
                    /\\bcache|caching/i,
                    /\\blazy\\s+(init|load)/i
                ],
                weak: [/\\bfaster/i, /\\befficient/i]
            }},
            'Android & Lifecycle': {{
                strong: [
                    /\\b(activity|fragment)\\s+(lifecycle|state)/i,
                    /\\b(oncreate|onstart|onresume|onpause|onstop|ondestroy)\\b/i,
                    /\\blifecycle\\s+(owner|observer)/i,
                    /\\bcontext\\s+(leak|reference)/i,
                    /\\bconfiguration\\s+change/i
                ],
                weak: [/\\bactivity\\b/i, /\\bfragment\\b/i, /\\bcontext\\b/i]
            }},
            'Jetpack Compose': {{
                strong: [
                    /\\b@composable\\b/i,
                    /\\bremember\\s*\\{{/i,
                    /\\bcompose\\s+(state|effect)/i,
                    /\\blaunchedeffect/i,
                    /\\bderivedstateof/i,
                    /\\brecomposition/i
                ],
                weak: [/\\bcompose\\b/i, /\\bmodifier\\b/i]
            }},
            'Kotlin Idioms': {{
                strong: [
                    /\\bidiomatic\\s+kotlin/i,
                    /\\b(let|apply|also|run|with)\\s*\\{{/i,
                    /\\bdata\\s+class/i,
                    /\\bsealed\\s+class/i,
                    /\\bwhen\\s+expression/i,
                    /\\bextension\\s+function/i
                ],
                weak: [/\\bkotlin/i, /\\bscope\\s+function/i]
            }},
            'Code Style & Formatting': {{
                strong: [
                    /\\blint\\s+(error|warning)/i,
                    /\\bcode\\s+style/i,
                    /\\bformat|formatting/i,
                    /\\bindentation/i,
                    /\\bunused\\s+(import|variable|parameter)/i,
                    /\\bdeprecated/i
                ],
                weak: [/\\bstyle/i, /\\bspacing/i]
            }},
            'Null Safety': {{
                strong: [
                    /\\bnull\\s+(safety|check|handling)/i,
                    /\\bnullable\\s+type/i,
                    /\\belvis\\s+operator/i,
                    /\\bsafe\\s+call/i,
                    /\\bnon-null/i,
                    /!!\\./,
                    /\\?\\./
                ],
                weak: [/\\bnull\\b/i, /\\bnullable/i]
            }},
            'Resource & Memory Management': {{
                strong: [
                    /\\bresource\\s+(leak|management)/i,
                    /\\b(close|dispose|cleanup|release)\\b.*\\bresource/i,
                    /\\bmemory\\s+leak/i,
                    /\\bfinalize/i
                ],
                weak: [/\\brelease/i, /\\bcleanup/i]
            }},
            'UI/UX & Design': {{
                strong: [
                    /\\buser\\s+(experience|interface)/i,
                    /\\blayout\\s+(issue|problem)/i,
                    /\\bdesign\\s+(spec|requirement)/i,
                    /\\banimation|transition/i,
                    /\\bscreen\\s+(flow|navigation)/i
                ],
                weak: [/\\bui\\b/i, /\\bux\\b/i, /\\bdesign\\b/i]
            }}
        }};
        
        function categorizeComment(commentBody) {{
            let scores = {{}};
            
            // Calculate scores for each category
            for (const [category, patterns] of Object.entries(CATEGORY_DEFINITIONS)) {{
                let score = 0;
                let matchCount = 0;
                
                // Check strong indicators (weight: 15)
                for (const pattern of patterns.strong) {{
                    if (pattern.test(commentBody)) {{
                        score += 15;
                        matchCount++;
                    }}
                }}
                
                // Check weak indicators (weight: 3)
                for (const pattern of patterns.weak) {{
                    if (pattern.test(commentBody)) {{
                        score += 3;
                        matchCount++;
                    }}
                }}
                
                if (score > 0) {{
                    scores[category] = {{
                        score: score,
                        confidence: score >= 15 ? 'HIGH' : (score >= 8 ? 'MEDIUM' : 'LOW'),
                        matches: matchCount
                    }};
                }}
            }}
            
            // Return category with highest score, or 'Needs Manual Review' if none
            if (Object.keys(scores).length === 0) {{
                return {{ category: 'Needs Manual Review', confidence: 'NONE', score: 0 }};
            }}
            
            const sorted = Object.entries(scores).sort((a, b) => b[1].score - a[1].score);
            const best = sorted[0];
            
            return {{
                category: best[0],
                confidence: best[1].confidence,
                score: best[1].score,
                alternateCategories: sorted.slice(1, 3).map(([cat, data]) => ({{
                    category: cat,
                    score: data.score
                }}))
            }};
        }}
        
        // Open PR analysis modal
        function openPRAnalysis(prNumber) {{
            const modal = document.getElementById('prAnalysisModal');
            const modalTitle = document.getElementById('modalTitle');
            const modalBody = document.getElementById('modalBody');
            
            const prData = prCommentsData[prNumber];
            if (!prData) {{
                modalBody.innerHTML = '<p>No data available for this PR.</p>';
                return;
            }}
            
            // Categorize comments with confidence
            const categorized = {{}};
            const commentDetails = [];
            
            prData.comments.forEach(comment => {{
                const result = categorizeComment(comment.body);
                const category = result.category;
                
                if (!categorized[category]) {{
                    categorized[category] = {{
                        comments: [],
                        highConf: 0,
                        mediumConf: 0,
                        lowConf: 0,
                        noneConf: 0
                    }};
                }}
                
                categorized[category].comments.push({{
                    ...comment,
                    confidence: result.confidence,
                    score: result.score,
                    alternates: result.alternateCategories || []
                }});
                
                // Track confidence distribution
                if (result.confidence === 'HIGH') categorized[category].highConf++;
                else if (result.confidence === 'MEDIUM') categorized[category].mediumConf++;
                else if (result.confidence === 'LOW') categorized[category].lowConf++;
                else categorized[category].noneConf++;
            }});
            
            // Sort categories by count (descending)
            const sortedCategories = Object.entries(categorized)
                .sort((a, b) => b[1].comments.length - a[1].comments.length);
            
            // Build HTML
            modalTitle.innerHTML = `PR #${{prNumber}} Review Analysis <small style="font-size:0.6em; opacity:0.8;">(${{prData.comments.length}} comments)</small>`;
            
            let bodyHTML = `
                <div style="margin-bottom: 20px;">
                    <strong>Title:</strong> ${{prData.title}}<br>
                    <strong>Link:</strong> <a href="${{prData.url}}" target="_blank" style="color: #667eea;">View on GitHub →</a>
                </div>
                <div style="margin-bottom: 20px; padding: 15px; background: #f0f4ff; border-left: 4px solid #667eea; border-radius: 4px;">
                    <strong>💡 Tip:</strong> Click on any category to expand and view comments
                </div>
            `;
            
            sortedCategories.forEach(([category, data]) => {{
                const categoryId = category.replace(/[^a-z0-9]/gi, '_');
                const comments = data.comments;
                
                // Confidence badge
                let confBadge = '';
                if (data.highConf > 0) {{
                    confBadge += `<span style="background:#4caf50;color:white;padding:2px 8px;border-radius:10px;font-size:0.75em;margin-left:8px;">HIGH: ${{data.highConf}}</span>`;
                }}
                if (data.mediumConf > 0) {{
                    confBadge += `<span style="background:#ff9800;color:white;padding:2px 8px;border-radius:10px;font-size:0.75em;margin-left:8px;">MED: ${{data.mediumConf}}</span>`;
                }}
                if (data.lowConf > 0) {{
                    confBadge += `<span style="background:#9e9e9e;color:white;padding:2px 8px;border-radius:10px;font-size:0.75em;margin-left:8px;">LOW: ${{data.lowConf}}</span>`;
                }}
                
                bodyHTML += `
                    <div class="category-section">
                        <div class="category-header" onclick="toggleCategory('${{categoryId}}')">
                            <div>
                                <span class="category-title">${{category}}</span>
                                ${{confBadge}}
                            </div>
                            <span class="category-count">${{comments.length}}</span>
                        </div>
                        <div id="${{categoryId}}" class="category-comments">
                `;
                
                comments.forEach((comment, idx) => {{
                    const date = comment.created_at ? new Date(comment.created_at).toLocaleDateString() : 'Unknown';
                    
                    // Confidence badge for individual comment
                    const confColors = {{
                        'HIGH': '#4caf50',
                        'MEDIUM': '#ff9800',
                        'LOW': '#9e9e9e',
                        'NONE': '#757575'
                    }};
                    const confColor = confColors[comment.confidence] || '#757575';
                    
                    // Alternate categories
                    let alternates = '';
                    if (comment.alternates && comment.alternates.length > 0) {{
                        const altText = comment.alternates.map(alt => `${{alt.category}} (${{alt.score}})`).join(', ');
                        alternates = `<span style="font-size:0.85em;color:#888;margin-left:10px;">Also matches: ${{altText}}</span>`;
                    }}
                    
                    bodyHTML += `
                        <div class="comment-item">
                            <div class="comment-meta">
                                <strong>${{comment.author}}</strong> • ${{date}} • 
                                <span style="background:${{confColor}};color:white;padding:2px 6px;border-radius:3px;font-size:0.75em;margin:0 8px;">${{comment.confidence}}</span>
                                <a href="${{comment.url}}" target="_blank" class="comment-link">View in GitHub</a>
                                ${{alternates}}
                            </div>
                            <div class="comment-body">${{comment.body.replace(/</g, '&lt;').replace(/>/g, '&gt;')}}</div>
                        </div>
                    `;
                }});
                
                bodyHTML += `
                        </div>
                    </div>
                `;
            }});
            
            modalBody.innerHTML = bodyHTML;
            modal.style.display = 'block';
        }}
        
        // Toggle category expansion
        function toggleCategory(categoryId) {{
            const element = document.getElementById(categoryId);
            if (element.classList.contains('expanded')) {{
                element.classList.remove('expanded');
            }} else {{
                element.classList.add('expanded');
            }}
        }}
        
        // Close modal
        function closeModal() {{
            document.getElementById('prAnalysisModal').style.display = 'none';
        }}
        
        // Close modal when clicking outside
        window.onclick = function(event) {{
            const modal = document.getElementById('prAnalysisModal');
            if (event.target === modal) {{
                closeModal();
            }}
        }}
    </script>
</body>
</html>
"""
        
        return html

