"""PR Listing HTML Builder - Uses Jinja2 templates (restored functionality)"""
import json
from datetime import datetime
from typing import Any, Dict, List
from src.services.core.template_renderer import TemplateRenderer
from src.domain.models.html_builder_context import HTMLBuilderContext
from .tier_config import get_tier
from .data_builder import (
    build_basic_stats,
    build_tier_data,
    build_acceptability_data,
    build_pr_table_data,
    build_pr_comments_data
)

class HTMLBuilder:
    """Builds PR listing HTML using Jinja2 templates."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
        self.renderer = TemplateRenderer()
    
    def build(self, context: HTMLBuilderContext) -> str:
        """Build HTML using Jinja2 template."""
        template_data = self._prepare_template_data(context)
        return self.renderer.render('pr_analyzer/listing.html', template_data)
    
    def _build_all_data_components(self, ctx, stats) -> Any:
        """Build all data components."""
        tier_data = build_tier_data(ctx, stats['pr_count'], stats['avg_valid'])
        accept_data = build_acceptability_data(ctx, stats['pr_count'])
        pr_data = build_pr_table_data(ctx, self.repo)
        pr_comments_data = build_pr_comments_data(ctx, self.repo)
        return tier_data, accept_data, pr_data, pr_comments_data

    def _prepare_template_data(self, ctx) -> Any:
        """Prepare data for Jinja2 template."""
        stats = build_basic_stats(ctx)
        tier_data, accept_data, pr_data, pr_comments_data = self._build_all_data_components(ctx, stats)
        return {'username': ctx.username, 'repo': self.repo, **stats, **tier_data, **accept_data, 'acceptable': ctx.acceptable, 'unacceptable': ctx.unacceptable, 'acceptable_count': ctx.acceptable, 'unacceptable_count': ctx.unacceptable, 'tier_dist': ctx.tier_dist, 'ai_count': ctx.ai_count, 'pr_data': pr_data, 'pr_comments_json': json.dumps(pr_comments_data), 'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M')}
