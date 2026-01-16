"""Unified diff parser."""
from typing import Any, Dict


def _save_file_diff(diffs: dict, file: str, lines: list) -> None:
    """Save accumulated diff for file."""
    if file:
        diffs[file] = '\n'.join(lines)


def _extract_filepath(line: str) -> str:
    """Extract filepath from diff header."""
    parts = line.split(' ')
    return parts[2][2:] if len(parts) >= 4 else None


def _process_diff_line(line, diffs, file, lines) -> Any:
    """Process single diff line."""
    if line.startswith('diff --git'):
        _save_file_diff(diffs, file, lines)
        return _extract_filepath(line), []
    if file:
        lines.append(line)
    return file, lines

def parse_unified_diff(diff_text) -> Any:
    """Parse unified diff into file dictionary."""
    diffs, file, lines = {}, None, []
    for line in diff_text.split('\n'):
        file, lines = _process_diff_line(line, diffs, file, lines)
    _save_file_diff(diffs, file, lines)
    return diffs
