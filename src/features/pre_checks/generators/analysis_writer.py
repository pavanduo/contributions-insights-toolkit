"""File writing utilities for Claude analysis."""

from pathlib import Path
from .analysis_formatter import format_for_analysis


def _write_forests(file, forests: list) -> None:
    """Write forests section to file."""
    file.write("\n\n")
    file.write("█"*100 + "\n")
    file.write("PART 1: FORESTS (84 items - discussions with multiple comments)\n")
    file.write("█"*100 + "\n\n")
    for i, (key, comments) in enumerate(forests, 1):
        file.write(f"\n\nFOREST #{i}/{len(forests)}\n")
        file.write(format_for_analysis("forest", key, comments))
        file.write("\n\n")


def _write_single_paths(file, single_paths: list) -> None:
    """Write single paths section to file."""
    file.write("\n\n")
    file.write("█"*100 + "\n")
    file.write("PART 2: SINGLE PATHS (88 items - standalone comments)\n")
    file.write("█"*100 + "\n\n")
    for i, (key, comments) in enumerate(single_paths, 1):
        file.write(f"\n\nSINGLE PATH #{i}/{len(single_paths)}\n")
        file.write(format_for_analysis("path", key, comments))
        file.write("\n\n")


def write_analysis_file(forests: list, single_paths: list) -> Path:
    """Write all items to analysis file."""
    output_file = Path("output/pavanduo/items_for_claude_analysis.txt")
    with open(output_file, 'w') as f:
        _write_forests(f, forests)
        _write_single_paths(f, single_paths)
    return output_file
