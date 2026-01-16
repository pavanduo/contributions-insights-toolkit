"""Unified diff parser."""
from typing import Dict


def _save_file_diff(diffs: dict, file: str, lines: list) -> None:
    """Save accumulated diff for file."""
    if file:
        diffs[file] = '\n'.join(lines)


def _extract_filepath(line: str) -> str:
    """Extract filepath from diff header."""
    parts = line.split(' ')
    return parts[2][2:] if len(parts) >= 4 else None


def parse_unified_diff(diff_text: str) -> Dict[str, str]:
    """Parse unified diff. SLAP: iterate → accumulate → save."""
    diffs, file, lines = {}, None, []
    for line in diff_text.split('\n'):
        if line.startswith('diff --git'):
            _save_file_diff(diffs, file, lines)
            file = _extract_filepath(line)
            lines = []
        elif file:
            lines.append(line)
    _save_file_diff(diffs, file, lines)
    return diffs
