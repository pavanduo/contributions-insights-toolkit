"""Diff parsing and code extraction utilities."""
import re


def _is_within_context(current_line: int, target_line: int, context_lines: int) -> bool:
    """Check if current line is within context range of target."""
    return current_line and abs(current_line - target_line) <= context_lines


def _process_diff_line(diff_line: str, current_line: int, target_line: int, context_lines: int) -> tuple:
    """Process single diff line. Returns (code_line, new_current_line)."""
    if diff_line.startswith('+'):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line + 1
    elif diff_line.startswith('-'):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line
    elif diff_line.startswith(' '):
        code = diff_line[1:] if _is_within_context(current_line, target_line, context_lines) else None
        return code, current_line + 1
    return None, current_line


def _extract_hunk_line_number(diff_line: str) -> int:
    """Extract starting line number from hunk header."""
    hunk_match = re.match(r'@@ -\d+,?\d* \+(\d+),?\d* @@', diff_line)
    return int(hunk_match.group(1)) if hunk_match else None


def _parse_diff_lines(lines: list, target_line: int, context_lines: int) -> list:
    """Parse diff lines and collect code within context. SLAP: iterate → extract → collect."""
    current_line = 0
    code_lines = []
    
    for diff_line in lines:
        hunk_line = _extract_hunk_line_number(diff_line)
        if hunk_line is not None:
            current_line = hunk_line
            continue
        code, current_line = _process_diff_line(diff_line, current_line, target_line, context_lines)
        if code is not None:
            code_lines.append(code)
    
    return code_lines


def extract_code_from_diff(diff_content, line_number, context_lines=10):
    """Extract code from diff. SLAP: validate → parse → join."""
    if not diff_content or not line_number:
        return ""
    lines = diff_content.split('\n')
    code_lines = _parse_diff_lines(lines, line_number, context_lines)
    return '\n'.join(code_lines) if code_lines else ""
