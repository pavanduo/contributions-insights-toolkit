#!/usr/bin/env python3
"""
Claude Deep Analysis - Every forest/path analyzed by Claude intelligence.
NO pattern matching, only deep semantic understanding.
"""
from typing import Any
import json
from pathlib import Path
from collections import defaultdict

from .analysis_formatter import format_for_analysis
from .analysis_writer import write_analysis_file


def _group_comments_by_pr_file(comments: list) -> defaultdict:
    """Group comments by (PR, File) key."""
    by_pr_file = defaultdict(list)
    for c in comments:
        key = (c['pr_number'], c['file_path'])
        by_pr_file[key].append(c)
    return by_pr_file


def _separate_forests_and_paths(by_pr_file: defaultdict) -> tuple:
    """Separate grouped comments into forests (>1) and single paths (=1)."""
    forests = [(k, v) for k, v in by_pr_file.items() if len(v) > 1]
    single_paths = [(k, v) for k, v in by_pr_file.items() if len(v) == 1]
    forests.sort(key=lambda x: -len(x[1]))  # Largest first
    return forests, single_paths


def load_data() -> Any:
    """Load all comments grouped by forest/path. SLAP: load → group → separate."""
    with open('output/pavanduo/comments_with_full_code.json', 'r') as f:
        comments = json.load(f)
    by_pr_file = _group_comments_by_pr_file(comments)
    return _separate_forests_and_paths(by_pr_file)


def _print_stats(forests: list, single_paths: list) -> None:
    """Print analysis statistics."""
    print("="*100)
    print("CLAUDE DEEP ANALYSIS - All 172 items")
    print("="*100)
    print(f"\nTotal items: {len(forests) + len(single_paths)}")
    print(f"  - Forests (discussions): {len(forests)}")
    print(f"  - Single paths: {len(single_paths)}")
    print("\nStarting with FORESTS (largest first)...\n")


def _print_preview(forests: list) -> None:
    """Print preview of first 3 forests."""
    print("\n" + "="*100)
    print("PREVIEW: First 3 forests")
    print("="*100)
    for i, (key, comments) in enumerate(forests[:3], 1):
        print(f"\n\nFOREST #{i}:")
        print(format_for_analysis("forest", key, comments)[:800])
        print("\n... (truncated for preview)")


def _print_summary(output_file: Path, forests: list) -> None:
    """Print completion summary."""
    print(f"✅ All 172 items formatted for analysis")
    print(f"📄 Saved to: {output_file}")
    print(f"\nNow I (Claude) will read this file and analyze each item deeply...")
    _print_preview(forests)


def main() -> Any:
    """Display items in batches for Claude to analyze. SLAP: load → write → summarize."""
    forests, single_paths = load_data()
    _print_stats(forests, single_paths)
    output_file = write_analysis_file(forests, single_paths)
    _print_summary(output_file, forests)


if __name__ == '__main__':
    main()
