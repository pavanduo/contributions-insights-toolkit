"""Unified diff parsing utilities (≤100 lines)."""
from typing import Dict


def parse_unified_diff(diff_text):
    """Parse unified diff into {file_path: diff_content}."""
    diffs_by_file = {}
    current_file = None
    current_diff = []
    
    for line in diff_text.split('\n'):
        if line.startswith('diff --git'):
            _save_previous_diff(diffs_by_file, current_file, current_diff)
            current_file = _extract_filepath_from_diff_header(line)
            current_diff = []
        elif current_file:
            current_diff.append(line)
    
    _save_previous_diff(diffs_by_file, current_file, current_diff)
    return diffs_by_file


def _extract_filepath_from_diff_header(line):
    """Extract filepath from diff header line."""
    parts = line.split(' ')
    if len(parts) >= 4:
        return parts[2][2:]  # Remove 'a/' prefix
    return None


def _save_previous_diff(diffs_by_file, current_file, current_diff):
    """Save accumulated diff for previous file."""
    if current_file:
        diffs_by_file[current_file] = '\n'.join(current_diff)
