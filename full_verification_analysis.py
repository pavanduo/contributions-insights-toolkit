#!/usr/bin/env python3
"""
Full 172-item verification - Claude analyzes ALL items.

This script will process the full items_for_claude_analysis.txt
and I (Claude) will analyze each item to generate advice.
"""

import json
import re
from pathlib import Path

def extract_all_items(input_file):
    """Extract all 172 forests and single paths from the file."""
    content = Path(input_file).read_text()
    
    # Split into forests and single paths
    parts = content.split("████████████████████████████████████████████████████████████████████████████████████████████████████")
    
    forests_section = parts[1] if len(parts) > 1 else ""
    single_paths_section = parts[2] if len(parts) > 2 else ""
    
    # Extract individual forests
    forest_pattern = r"FOREST #(\d+)/\d+\n={100}\n🌳 FOREST: PR #(\d+) - (.*?)\n.*?\n={100}\n\n📋 PR TITLE: (.*?)\n\n💬 COMMENT\(S\):(.*?)💻 CODE CONTEXT"
    forests = re.findall(forest_pattern, forests_section, re.DOTALL)
    
    # Extract individual single paths
    path_pattern = r"SINGLE PATH #(\d+)/\d+\n={100}\n📍 SINGLE PATH: PR #(\d+) - (.*?)\n={100}\n\n📋 PR TITLE: (.*?)\n\n💬 COMMENT:(.*?)💻 CODE CONTEXT"
    single_paths = re.findall(path_pattern, single_paths_section, re.DOTALL)
    
    print(f"Extracted {len(forests)} forests")
    print(f"Extracted {len(single_paths)} single paths")
    print(f"Total: {len(forests) + len(single_paths)} items")
    
    return forests, single_paths


if __name__ == "__main__":
    input_file = "output/pavanduo/items_for_claude_analysis.txt"
    forests, single_paths = extract_all_items(input_file)
    
    print("\n" + "="*80)
    print("READY FOR CLAUDE ANALYSIS")
    print("="*80)
    print(f"\nClaude will now analyze all {len(forests) + len(single_paths)} items")
    print("and generate advice for each one.")
    print("\nThis will be saved to: full_verification_results.json")
