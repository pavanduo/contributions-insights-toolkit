"""Unified diff parsing utilities (≤100 lines)."""
from typing import Any, Dict


def _process_line(line, diffs_by_file, current_file, current_diff) -> Any:
    """Process single diff line."""
    if line.startswith('diff --git'):
        _save_previous_diff(diffs_by_file, current_file, current_diff)
        return _extract_filepath_from_diff_header(line), []
    if current_file:
        current_diff.append(line)
    return current_file, current_diff

def parse_unified_diff(diff_text) -> Any:
    """Parse unified diff into {file_path: diff_content}."""
    diffs_by_file, current_file, current_diff = {}, None, []
    for line in diff_text.split('\n'):
        current_file, current_diff = _process_line(line, diffs_by_file, current_file, current_diff)
    _save_previous_diff(diffs_by_file, current_file, current_diff)
    return diffs_by_file


def _extract_filepath_from_diff_header(line) -> Any:
    """Extract filepath from diff header line."""
    parts = line.split(' ')
    if len(parts) >= 4:
        return parts[2][2:]  # Remove 'a/' prefix
    return None


def _save_previous_diff(diffs_by_file, current_file, current_diff) -> Any:
    """Save accumulated diff for previous file."""
    if current_file:
        diffs_by_file[current_file] = '\n'.join(current_diff)
