"""Comment Browser HTML Builder"""

def build_comment_browser_html(username: str, comments: list) -> str:
    """Build comment browser HTML - simple implementation."""
    rows = []
    for i, comment in enumerate(comments, 1):
        pr = comment.get('pr_number', 'N/A')
        author = comment.get('author', 'Unknown')
        body = comment.get('body', '')[:100]
        rows.append(f"<tr><td>{i}</td><td>PR #{pr}</td><td>{author}</td><td>{body}</td></tr>")
    
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Comments - {username}</title>
<style>body{{font-family:sans-serif;padding:20px;}}table{{width:100%;border-collapse:collapse;}}th,td{{border:1px solid #ddd;padding:8px;text-align:left;}}th{{background:#667eea;color:white;}}</style>
</head><body><h1>Comments for {username}</h1>
<table><thead><tr><th>#</th><th>PR</th><th>Author</th><th>Comment</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></body></html>"""
