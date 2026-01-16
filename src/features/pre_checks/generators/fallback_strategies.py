"""Fallback code extraction strategies."""
from typing import Any
import re


def _extract_code_blocks_from_comment(body: str) -> str:
    """Strategy 4: Extract code blocks from comment."""
    code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
    if code_blocks:
        return '\n\n'.join(code_blocks)[:1500]
    return ""


def _get_top_changed_files(pr_diff: dict) -> str:
    """Strategy 5: Get samples from top changed files."""
    sorted_files = sorted(pr_diff.items(), key=lambda x: len(x[1]), reverse=True)[:3]
    samples = [f"=== {fname} ===\n{fcontent[:600]}" for fname, fcontent in sorted_files]
    return '\n\n'.join(samples) if samples else ""


def _extract_inline_code(body: str) -> str:
    """Strategy 6: Extract substantial inline code snippets."""
    inline_codes = re.findall(r'`([^`]+)`', body)
    if inline_codes and any(len(c) > 10 for c in inline_codes):
        substantial = [c for c in inline_codes if len(c) > 10][:10]
        return '\n'.join(substantial) if substantial else ""
    return ""


class _FallbackContext:
    """Context for fallback strategies (≤3 params via Parameter Object)."""
    def __init__(self, file_path, line_number, body):
        self.file_path = file_path
        self.line_number = line_number
        self.body = body


def _final_fallback(ctx) -> Any:
    """Final fallback: use comment text or generate error message."""
    if ctx.body and len(ctx.body) > 10:
        return f"[CONTEXT FROM COMMENT]\n{ctx.body}"
    return f"[NO CODE AVAILABLE] File: {ctx.file_path}, Line: {ctx.line_number}, Comment: {ctx.body}"


def _try_code_blocks(body) -> Any:
    """Try extracting code blocks from comment."""
    return _extract_code_blocks_from_comment(body)

def try_fallback_strategies(file_path, line_number, body) -> Any:
    """Try fallback strategies: code blocks → inline → comment."""
    result = _try_code_blocks(body) or _extract_inline_code(body)
    return result if result else _final_fallback(_FallbackContext(file_path, line_number, body))
