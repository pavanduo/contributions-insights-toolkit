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
    
    def build(self, username, all_prs, raw_comments, analyzed_data, raw_by_pr, valid_by_pr, ignored_by_pr, ai_count, tier_dist, acceptable, unacceptable) -> str:
        """Build complete HTML."""
        context = self._prepare_context(username, all_prs, analyzed_data, raw_by_pr, valid_by_pr, ignored_by_pr, tier_dist, acceptable, unacceptable)
        return self._assemble_html(context)
    
    def _prepare_context(self, username: str, all_prs: List, analyzed_data: Dict, raw_by_pr: Dict, valid_by_pr: Dict, ignored_by_pr: Dict, tier_dist: Dict, acceptable: int, unacceptable: int) -> Dict:
        """Prepare template context. SLAP: calculate, build context."""
        pr_count, valid_count, avg_valid = self._calc_pr_metrics(all_prs, analyzed_data)
        return self._build_context_dict(username, pr_count, valid_count, avg_valid, all_prs, raw_by_pr, valid_by_pr, ignored_by_pr, acceptable, unacceptable)
    
    def _calc_pr_metrics(self, all_prs: List, analyzed_data: Dict) -> tuple:
        """Calculate PR metrics."""
        pr_count = len(all_prs)
        valid_count = len(analyzed_data['valid'])
        avg_valid = valid_count / pr_count if pr_count > 0 else 0
        return pr_count, valid_count, avg_valid
    
    def _build_context_dict(self, username: str, pr_count: int, valid_count: int, avg_valid: float, all_prs: List, raw_by_pr: Dict, valid_by_pr: Dict, ignored_by_pr: Dict, acceptable: int, unacceptable: int) -> Dict:
        """Build context dictionary."""
        return {
            'username': username, 'pr_count': pr_count, 'valid_count': valid_count, 'avg_valid': avg_valid,
            'tier_emoji': self._get_tier_emoji(int(avg_valid)),
            'prs_data_json': self._build_pr_data_json(all_prs, raw_by_pr, valid_by_pr, ignored_by_pr),
            'acceptable': acceptable, 'unacceptable': unacceptable,
            'acceptable_pct': self._calc_pct(acceptable, pr_count),
            'unacceptable_pct': self._calc_pct(unacceptable, pr_count),
            'pr_rows': self._build_pr_rows(all_prs, valid_by_pr)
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
    
    def _build_pr_data_json(self, all_prs, raw_by_pr, valid_by_pr, ignored_by_pr) -> str:
        """Build PR data JSON."""
        pr_data = []
        for pr_num in all_prs:
            pr_data.append({
                'pr': pr_num,
                'raw': len(raw_by_pr.get(pr_num, [])),
                'valid': len(valid_by_pr.get(pr_num, [])),
                'ignored': len(ignored_by_pr.get(pr_num, []))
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
