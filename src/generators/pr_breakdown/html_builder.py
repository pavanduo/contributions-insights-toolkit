"""PR Breakdown HTML Builder - All methods ≤ 15 lines"""
import json
from .tier_config import get_tier
from .styles import CSS_STYLES
from .scripts import JAVASCRIPT

class HTMLBuilder:
    """Builds PR breakdown HTML."""
    
    def __init__(self, repo: str):
        """Initialize with repository."""
        self.repo = repo
    
    def build(self, context: HTMLBuilderContext) -> str:
        """Build HTML. Uncle Bob: context object groups 11 params → 1."""
        ctx = self._prepare_context(context)
        return self._assemble_html(ctx)
    
    def _prepare_context(self, ctx: HTMLBuilderContext) -> Dict:
        """Prepare context. Uncle Bob: context object."""
        return self._build_context_dict(ctx)
    
    def _calc_pr_metrics(self, all_prs: List, analyzed_data: Dict) -> tuple:
        """Calculate PR metrics."""
        pr_count = len(all_prs)
        valid_count = len(analyzed_data['valid'])
        avg_valid = valid_count / pr_count if pr_count > 0 else 0
        return pr_count, valid_count, avg_valid
    
    def _build_context_dict(self, ctx: HTMLBuilderContext) -> Dict:
        """Build context dict. Uncle Bob: ≤10 lines, SLAP: calc, build."""
        pr_count, valid_count, avg_valid = self._calc_pr_metrics(ctx.all_prs, ctx.analyzed_data)
        collections = PRDataCollections(ctx.all_prs, ctx.raw_by_pr, ctx.valid_by_pr, ctx.ignored_by_pr)
        return self._assemble_dict(ctx, pr_count, valid_count, avg_valid, collections)
    
    def _assemble_dict(self, ctx: HTMLBuilderContext, pr_count: int, valid_count: int, avg_valid: float, collections: PRDataCollections) -> Dict:
        """Assemble template dict from components."""
        return {
            'username': ctx.username, 'pr_count': pr_count, 'valid_count': valid_count, 'avg_valid': avg_valid,
            'tier_emoji': self._get_tier_emoji(int(avg_valid)), 'prs_data_json': self._build_pr_data_json(collections),
            'tier_dist': ctx.tier_dist, 'acceptable': ctx.acceptable, 'unacceptable': ctx.unacceptable,
            'acceptable_pct': self._calc_pct(ctx.acceptable, pr_count), 'unacceptable_pct': self._calc_pct(ctx.unacceptable, pr_count),
            'pr_rows': self._build_pr_rows(ctx.all_prs, ctx.valid_by_pr)
        }
    
    def _calc_pct(self, count: int, total: int) -> float:
        """Calculate percentage."""
        return (count / total * 100) if total > 0 else 0
    
    def _assemble_html(self, ctx: Dict) -> str:
        """Assemble final HTML."""
        return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>PR Breakdown - {ctx['username']}</title>{CSS_STYLES}</head>
<body><div class="container"><div class="header"><h1>{ctx['username']}</h1></div>
<div class="content"><div class="stats-grid">
<div class="stat-card primary"><div class="stat-value">{ctx['pr_count']}</div><div class="stat-label">Total PRs</div></div>
<div class="stat-card success"><div class="stat-value">{ctx['valid_count']}</div><div class="stat-label">Valid</div></div>
<div class="stat-card"><div class="stat-value">{ctx['tier_emoji']} {ctx['avg_valid']:.2f}</div><div class="stat-label">comments/PR</div></div>
</div><table class="pr-table"><thead><tr><th>PR</th><th>Valid</th></tr></thead><tbody>{ctx['pr_rows']}</tbody></table></div></div>
{JAVASCRIPT.replace('{{ prs_data_json|safe }}', ctx['prs_data_json'])}</body></html>"""
    
    def _get_tier_emoji(self, avg: int) -> str:
        """Get tier emoji."""
        tier_info = get_tier(avg)
        return tier_info['emoji']
    
    def _build_pr_data_json(self, collections: PRDataCollections) -> str:
        """Build PR data JSON. Uncle Bob: collections object groups 4 params."""
        pr_data = []
        for pr_num in collections.all_prs:
            pr_data.append({
                'pr': pr_num,
                'raw': len(collections.raw_by_pr.get(pr_num, [])),
                'valid': len(collections.valid_by_pr.get(pr_num, [])),
                'ignored': len(collections.ignored_by_pr.get(pr_num, []))
            })
        return json.dumps(pr_data)
    
    def _build_pr_rows(self, all_prs, valid_by_pr) -> str:
        """Build PR table rows."""
        rows = []
        for pr_num in all_prs:
            valid_count = len(valid_by_pr.get(pr_num, []))
            tier_info = get_tier(valid_count)
            rows.append(f'<tr class="tier-{tier_info["tier"].lower()}"><td>PR #{pr_num}</td><td>{tier_info["emoji"]} {valid_count}</td></tr>')
        return ''.join(rows)
