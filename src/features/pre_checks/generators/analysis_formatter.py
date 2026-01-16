"""Formatting utilities for Claude analysis."""


def _format_header(item_type: str, pr_num: int, file_path: str, comment_count: int) -> list:
    """Format item header."""
    header = ["="*100]
    if item_type == "forest":
        header.append(f"🌳 FOREST: PR #{pr_num} - {file_path}")
        header.append(f"   {comment_count} comments discussing the same code/file")
    else:
        header.append(f"📍 SINGLE PATH: PR #{pr_num} - {file_path}")
        header.append(f"   1 standalone comment")
    header.append("="*100)
    return header


def _format_comments(comments: list) -> list:
    """Format comment texts."""
    lines = ["\n💬 COMMENT(S):"]
    for i, c in enumerate(comments, 1):
        lines.append(f"\n{i}. {c['comment_text']}")
    return lines


def _format_code_snippet(code_snippet: str) -> list:
    """Format code context with truncation."""
    lines = [f"\n💻 CODE CONTEXT ({len(code_snippet)} chars):", "-"*100]
    lines.append(code_snippet[:2000])
    if len(code_snippet) > 2000:
        lines.append(f"\n... (truncated, {len(code_snippet) - 2000} more chars)")
    lines.append("-"*100)
    return lines


def _assemble_sections(output, comments) -> Any:
    """Assemble all sections into output."""
    output.append(f"\n📋 PR TITLE: {comments[0]['pr_title']}")
    output.extend(_format_comments(comments))
    output.extend(_format_code_snippet(comments[0]['code_snippet']))

def format_for_analysis(item_type, key, comments) -> Any:
    """Format a forest/path for Claude analysis."""
    pr_num, file_path = key
    output = _format_header(item_type, pr_num, file_path, len(comments))
    _assemble_sections(output, comments)
    return "\n".join(output)
