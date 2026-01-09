"""PR Breakdown HTML Builder - Uses Jinja2 templates (restored functionality)"""
import json
from datetime import datetime
from typing import Dict, List
from src.services.template_renderer import TemplateRenderer
from src.domain.models.html_builder_context import HTMLBuilderContext
from .tier_config import get_tier

class HTMLBuilder:
    """Builds PR breakdown HTML using Jinja2 templates."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
        self.renderer = TemplateRenderer()
    
    def build(self, context: HTMLBuilderContext) -> str:
        """Build HTML using Jinja2 template."""
        template_data = self._prepare_template_data(context)
        return self.renderer.render('pr/breakdown.html', template_data)
    
    def _prepare_template_data(self, ctx: HTMLBuilderContext) -> Dict:
        """Prepare data for Jinja2 template."""
        pr_count = len(ctx.all_prs)
        valid_count = len(ctx.analyzed_data['valid'])
        ignored_count = len(ctx.analyzed_data['ignored'])
        original_count = sum(len(ctx.raw_by_pr.get(pr, [])) for pr in ctx.all_prs)
        avg_valid = valid_count / pr_count if pr_count > 0 else 0
        
        # Calculate tier percentages
        tier_percentages = {}
        for tier, count in ctx.tier_dist.items():
            percentage = (count / pr_count * 100) if pr_count > 0 else 0
            tier_percentages[tier] = percentage
        
        # Get tier emoji for average
        avg_tier_info = get_tier(int(avg_valid))
        tier_emoji_map = {
            'diamond': '💎', 'gold': '🥇', 'silver': '🥈', 'copper': '🥉',
            'low': '📊', 'medium': '⚠️', 'bad': '⛔', 'worst': '🚨'
        }
        avg_tier_emoji = tier_emoji_map.get(avg_tier_info['tier'], '📊')
        
        # Calculate acceptable/unacceptable percentages
        acceptable_pct = (ctx.acceptable / pr_count * 100) if pr_count > 0 else 0
        unacceptable_pct = (ctx.unacceptable / pr_count * 100) if pr_count > 0 else 0
        
        # Prepare PR data for table
        pr_data = []
        
        # Create a lookup dict for pr_list data
        pr_list_lookup = {}
        if ctx.pr_list:
            pr_list_lookup = {pr['number']: pr for pr in ctx.pr_list}
        
        for pr_num in ctx.all_prs:
            original = len(ctx.raw_by_pr.get(pr_num, []))
            valid = len(ctx.valid_by_pr.get(pr_num, []))
            ignored = len(ctx.ignored_by_pr.get(pr_num, []))
            percentage = round((valid / original * 100), 1) if original > 0 else 0
            
            # Get PR title and URL
            title = 'N/A'
            url = f'https://github.com/{self.repo}/pull/{pr_num}'
            
            # First try to get from comments (has pr_title, pr_url)
            if ctx.raw_by_pr.get(pr_num):
                first_comment = ctx.raw_by_pr[pr_num][0]
                title = first_comment.get('pr_title', 'N/A')
                url = first_comment.get('pr_url', url)
            # Fall back to pr_list data (has title, url)
            elif pr_num in pr_list_lookup:
                pr_info = pr_list_lookup[pr_num]
                title = pr_info.get('title', 'N/A')
                url = pr_info.get('url', url)
            
            pr_data.append({
                'number': pr_num,
                'title': title,
                'url': url,
                'original': original,
                'valid': valid,
                'ignored': ignored,
                'percentage': percentage
            })
        
        # Prepare PR comments data for JavaScript
        pr_comments_data = {}
        for pr_num in ctx.all_prs:
            # Get PR URL - try comments first, then pr_list, then generate
            pr_url = f'https://github.com/{self.repo}/pull/{pr_num}'
            pr_title = 'N/A'
            
            if ctx.raw_by_pr.get(pr_num):
                pr_url = ctx.raw_by_pr[pr_num][0].get('pr_url', pr_url)
                pr_title = ctx.raw_by_pr[pr_num][0].get('pr_title', 'N/A')
            elif pr_num in pr_list_lookup:
                pr_url = pr_list_lookup[pr_num].get('url', pr_url)
                pr_title = pr_list_lookup[pr_num].get('title', 'N/A')
            
            pr_comments_data[str(pr_num)] = {
                'title': pr_title,
                'url': pr_url,
                'comments': [
                    {
                        'author': c.get('author') or c.get('comment_author', ''),
                        'body': c.get('body') or c.get('comment_body', ''),
                        # Fallback to PR URL if comment URL is missing
                        'url': c.get('url') or c.get('comment_url', '') or pr_url,
                        'created_at': c.get('created_at', '')
                    }
                    for c in ctx.valid_by_pr.get(pr_num, [])
                ]
            }
        
        return {
            'username': ctx.username,
            'pr_count': pr_count,
            'valid_count': valid_count,
            'ignored_count': ignored_count,
            'original_count': original_count,
            'avg_valid': avg_valid,
            'avg_tier_emoji': avg_tier_emoji,
            'acceptable_count': ctx.acceptable,
            'unacceptable_count': ctx.unacceptable,
            'acceptable_pct': acceptable_pct,
            'unacceptable_pct': unacceptable_pct,
            'tier_percentages': tier_percentages,
            'pr_data': pr_data,
            'pr_comments_json': json.dumps(pr_comments_data),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
