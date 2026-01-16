#!/usr/bin/env python3
"""
Claude Deep Analysis - Every forest/path analyzed by Claude intelligence
NO pattern matching, only deep semantic understanding
"""
import json
from pathlib import Path
from collections import defaultdict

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


def load_data():
    """Load all comments grouped by forest/path. SLAP: load → group → separate."""
    with open('output/pavanduo/comments_with_full_code.json', 'r') as f:
        comments = json.load(f)
    by_pr_file = _group_comments_by_pr_file(comments)
    return _separate_forests_and_paths(by_pr_file)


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


def format_for_analysis(item_type, key, comments):
    """Format a forest/path for Claude analysis. SLAP: assembly only."""
    pr_num, file_path = key
    output = _format_header(item_type, pr_num, file_path, len(comments))
    output.append(f"\n📋 PR TITLE: {comments[0]['pr_title']}")
    output.extend(_format_comments(comments))
    output.extend(_format_code_snippet(comments[0]['code_snippet']))
    return "\n".join(output)


def _print_stats(forests: list, single_paths: list) -> None:
    """Print analysis statistics."""
    print("="*100)
    print("CLAUDE DEEP ANALYSIS - All 172 items")
    print("="*100)
    print(f"\nTotal items: {len(forests) + len(single_paths)}")
    print(f"  - Forests (discussions): {len(forests)}")
    print(f"  - Single paths: {len(single_paths)}")
    print("\nStarting with FORESTS (largest first)...\n")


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


def _print_preview(forests: list) -> None:
    """Print preview of first 3 forests."""
    print("\n" + "="*100)
    print("PREVIEW: First 3 forests")
    print("="*100)
    for i, (key, comments) in enumerate(forests[:3], 1):
        print(f"\n\nFOREST #{i}:")
        print(format_for_analysis("forest", key, comments)[:800])
        print("\n... (truncated for preview)")


def main():
    """Display items in batches for Claude to analyze. SLAP: orchestration only."""
    forests, single_paths = load_data()
    _print_stats(forests, single_paths)
    
    output_file = Path("output/pavanduo/items_for_claude_analysis.txt")
    with open(output_file, 'w') as f:
        _write_forests(f, forests)
        _write_single_paths(f, single_paths)
    
    print(f"✅ All 172 items formatted for analysis")
    print(f"📄 Saved to: {output_file}")
    print(f"\nNow I (Claude) will read this file and analyze each item deeply...")
    _print_preview(forests)


if __name__ == '__main__':
    main()
