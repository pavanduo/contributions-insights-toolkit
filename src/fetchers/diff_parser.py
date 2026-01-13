"""Unified diff parser."""
from typing import Dict

def parse_unified_diff(diff_text: str) -> Dict[str, str]:
    """Parse unified diff into {file_path: diff_content}."""
    diffs, file, lines = {}, None, []
    for line in diff_text.split('\n'):
        if line.startswith('diff --git'):
            if file:
                diffs[file] = '\n'.join(lines)
            parts = line.split(' ')
            file = parts[2][2:] if len(parts) >= 4 else None
            lines = []
        elif file:
            lines.append(line)
    if file:
        diffs[file] = '\n'.join(lines)
    return diffs
