"""Comment Browser HTML Builder"""
from typing import Any, Dict, List, Optional, Tuple

def build_comment_browser_html(username: str, comments: list) -> str:
    """Build comment browser HTML. SLAP: build rows, build page."""
    rows = _build_comment_rows(comments)
    return _build_html_page(username, rows)

def _build_comment_rows(comments: List[Dict]) -> str:
    """Build table rows for all comments."""
    rows = []
    for i, comment in enumerate(comments, 1):
        rows.append(_build_single_row(i, comment))
    return ''.join(rows)

def _build_single_row(index: int, comment: Dict) -> str:
    """Build single table row."""
    pr = comment.get('pr_number', 'N/A')
    author = comment.get('author', 'Unknown')
    body = comment.get('body', '')[:100]
    return f"<tr><td>{index}</td><td>PR #{pr}</td><td>{author}</td><td>{body}</td></tr>"

def _build_html_page(username: str, rows: str) -> str:
    """Build complete HTML page."""
    style = (
        "body{font-family:sans-serif;padding:20px;}"
        "table{width:100%;border-collapse:collapse;}"
        "th,td{border:1px solid #ddd;padding:8px;text-align:left;}"
        "th{background:#667eea;color:white;}"
    )
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Comments - {username}</title>
<style>{style}</style>
</head><body><h1>Comments for {username}</h1>
<table><thead><tr><th>#</th><th>PR</th><th>Author</th><th>Comment</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""
