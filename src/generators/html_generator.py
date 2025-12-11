"""
HTML dashboard generator for PR analysis toolkit.
Generates interactive HTML reports.
"""

from typing import List, Dict
from datetime import datetime


class HTMLGenerator:
    """Generates HTML dashboards and reports."""
    
    @staticmethod
    def generate_comment_browser(
        user_name: str,
        user_email: str,
        github_username: str,
        comments: List[Dict],
        stats: Dict,
        output_path: str
    ):
        """
        Generate an interactive comment browser HTML page.
        
        Args:
            user_name: Full name of the user
            user_email: Email address
            github_username: GitHub username
            comments: List of comment dictionaries
            stats: Statistics dictionary
            output_path: Path to save the HTML file
        """
        # Sort comments by date
        comments_sorted = sorted(comments, key=lambda x: x.get('created_at', ''))
        
        # Get unique authors
        authors = sorted(set(c['author'] for c in comments))
        
        # Generate comment cards HTML
        comment_cards_html = ""
        for comment in comments_sorted:
            author = comment['author']
            body = comment['body'].replace('<', '&lt;').replace('>', '&gt;')
            created_at = comment.get('created_at', '')
            pr_number = comment.get('pr_number', '')
            comment_url = comment.get('url', '')
            
            # Format date
            try:
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                date_str = dt.strftime('%b %d, %Y %I:%M %p')
            except:
                date_str = created_at
            
            comment_cards_html += f'''
            <div class="comment-card" data-pr="{pr_number}" data-author="{author}">
                <div class="comment-header">
                    <div>
                        <span class="comment-author">{author}</span>
                    </div>
                    <div class="comment-meta">
                        <a href="https://github.com/duolingo/duolingo-android/pull/{pr_number}" class="pr-link" target="_blank">PR #{pr_number}</a>
                        <span>|</span>
                        <a href="{comment_url}" class="pr-link" target="_blank">View In Github</a>
                        <span class="comment-date">{date_str}</span>
                    </div>
                </div>
                <div class="comment-body">{body}</div>
            </div>
            '''
        
        # Generate HTML
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{user_name} - Comment Browser</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
        .header h1 {{ font-size: 2.2em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.1em; opacity: 0.9; }}
        .stats {{ padding: 30px 40px; background: #f8f9fa; border-bottom: 2px solid #e9ecef; display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 20px; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 10px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .stat-number {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        .stat-label {{ color: #666; font-size: 0.9em; margin-top: 5px; }}
        .content {{ padding: 40px; }}
        .comment-card {{ background: #f8f9fa; padding: 20px; border-radius: 10px; margin-bottom: 15px; border-left: 4px solid #667eea; }}
        .comment-header {{ display: flex; justify-content: space-between; align-items: start; margin-bottom: 10px; flex-wrap: wrap; gap: 10px; }}
        .comment-author {{ font-weight: 600; color: #333; font-size: 1.1em; }}
        .comment-meta {{ display: flex; gap: 15px; align-items: center; flex-wrap: wrap; }}
        .comment-date {{ color: #666; font-size: 0.9em; }}
        .pr-link {{ color: #667eea; text-decoration: none; font-weight: 600; }}
        .pr-link:hover {{ text-decoration: underline; }}
        .comment-body {{ color: #444; line-height: 1.6; white-space: pre-wrap; word-wrap: break-word; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💬 {user_name}</h1>
            <p>@{github_username} • {user_email}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{stats.get('pr_count', 0)}</div>
                <div class="stat-label">PRs Authored</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{stats.get('total_comments', 0)}</div>
                <div class="stat-label">Valid Comments</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{stats.get('unique_reviewers', 0)}</div>
                <div class="stat-label">Reviewers</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{stats.get('avg_per_pr', 0)}</div>
                <div class="stat-label">Avg/PR</div>
            </div>
        </div>
        
        <div class="content">
            {comment_cards_html}
        </div>
    </div>
</body>
</html>'''
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"✅ Generated: {output_path}")

