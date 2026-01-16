"""Markdown formatting utilities for advice items."""


def truncate_text(text: str, max_len: int) -> str:
    """Truncate text to max length."""
    if len(text) > max_len:
        return text[:max_len - 3] + "..."
    return text


def get_confidence_badge(confidence: str) -> str:
    """Get emoji badge for confidence level."""
    return {
        'HIGH': '🔴',
        'MEDIUM': '🟡',
        'LOW': '🟢'
    }.get(confidence, '⚪')


def format_field(field_name: str, value: str) -> str:
    """Format WHAT/WHY field with truncation."""
    if not value:
        return ""
    truncated = truncate_text(value, 150)
    return f"  - **{field_name}**: {truncated}\n"


def _build_checklist_line(badge, title, item) -> Any:
    """Build checklist markdown line with fields."""
    md = f"- [ ] {badge} **{title}**\n"
    md += format_field("What", item.get('what', ''))
    md += format_field("Why", item.get('why', ''))
    return md + "\n"

def format_advice_as_checklist_item(item, idx) -> Any:
    """Format advice item as markdown."""
    title = truncate_text(item['title'], 80)
    badge = get_confidence_badge(item['confidence'])
    return _build_checklist_line(badge, title, item)
