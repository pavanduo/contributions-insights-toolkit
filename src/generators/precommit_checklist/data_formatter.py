#!/usr/bin/env python3
"""
Claude Deep Analysis - Every forest/path analyzed by Claude intelligence
NO pattern matching, only deep semantic understanding
"""
import json
from pathlib import Path
from collections import defaultdict

def load_data():
    """Load all comments grouped by forest/path."""
    with open('output/pavanduo/comments_with_full_code.json', 'r') as f:
        comments = json.load(f)
    
    # Group by (PR, File)
    by_pr_file = defaultdict(list)
    for c in comments:
        key = (c['pr_number'], c['file_path'])
        by_pr_file[key].append(c)
    
    forests = [(k, v) for k, v in by_pr_file.items() if len(v) > 1]
    single_paths = [(k, v) for k, v in by_pr_file.items() if len(v) == 1]
    
    # Sort forests by size (largest first for better analysis)
    forests.sort(key=lambda x: -len(x[1]))
    
    return forests, single_paths


def format_for_analysis(item_type, key, comments):
    """Format a forest/path for Claude analysis."""
    pr_num, file_path = key
    
    output = []
    output.append("="*100)
    if item_type == "forest":
        output.append(f"🌳 FOREST: PR #{pr_num} - {file_path}")
        output.append(f"   {len(comments)} comments discussing the same code/file")
    else:
        output.append(f"📍 SINGLE PATH: PR #{pr_num} - {file_path}")
        output.append(f"   1 standalone comment")
    output.append("="*100)
    
    # PR Title
    output.append(f"\n📋 PR TITLE: {comments[0]['pr_title']}")
    
    # All comments
    output.append(f"\n💬 COMMENT(S):")
    for i, c in enumerate(comments, 1):
        output.append(f"\n{i}. {c['comment_text']}")
    
    # Code context
    code_snippet = comments[0]['code_snippet']
    output.append(f"\n💻 CODE CONTEXT ({len(code_snippet)} chars):")
    output.append("-"*100)
    # Truncate to 2000 chars for readability
    output.append(code_snippet[:2000])
    if len(code_snippet) > 2000:
        output.append(f"\n... (truncated, {len(code_snippet) - 2000} more chars)")
    output.append("-"*100)
    
    return "\n".join(output)


def main():
    """Display items in batches for Claude to analyze."""
    forests, single_paths = load_data()
    
    print("="*100)
    print("CLAUDE DEEP ANALYSIS - All 172 items")
    print("="*100)
    print(f"\nTotal items: {len(forests) + len(single_paths)}")
    print(f"  - Forests (discussions): {len(forests)}")
    print(f"  - Single paths: {len(single_paths)}")
    print("\nStarting with FORESTS (largest first)...\n")
    
    # Save all formatted items to a file for batch processing
    output_file = Path("output/pavanduo/items_for_claude_analysis.txt")
    
    with open(output_file, 'w') as f:
        # Process forests
        f.write("\n\n")
        f.write("█"*100 + "\n")
        f.write("PART 1: FORESTS (84 items - discussions with multiple comments)\n")
        f.write("█"*100 + "\n\n")
        
        for i, (key, comments) in enumerate(forests, 1):
            f.write(f"\n\nFOREST #{i}/{len(forests)}\n")
            f.write(format_for_analysis("forest", key, comments))
            f.write("\n\n")
        
        # Process single paths
        f.write("\n\n")
        f.write("█"*100 + "\n")
        f.write("PART 2: SINGLE PATHS (88 items - standalone comments)\n")
        f.write("█"*100 + "\n\n")
        
        for i, (key, comments) in enumerate(single_paths, 1):
            f.write(f"\n\nSINGLE PATH #{i}/{len(single_paths)}\n")
            f.write(format_for_analysis("path", key, comments))
            f.write("\n\n")
    
    print(f"✅ All 172 items formatted for analysis")
    print(f"📄 Saved to: {output_file}")
    print(f"\nNow I (Claude) will read this file and analyze each item deeply...")
    
    # Show first 3 for preview
    print("\n" + "="*100)
    print("PREVIEW: First 3 forests")
    print("="*100)
    for i, (key, comments) in enumerate(forests[:3], 1):
        print(f"\n\nFOREST #{i}:")
        print(format_for_analysis("forest", key, comments)[:800])
        print("\n... (truncated for preview)")


if __name__ == '__main__':
    main()
