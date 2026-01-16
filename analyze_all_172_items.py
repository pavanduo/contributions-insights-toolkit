#!/usr/bin/env python3
"""
Script to systematically analyze all 172 items from items_for_claude_analysis.txt
and generate comprehensive advice items.
"""

import re
from pathlib import Path
from typing import List, Dict

def parse_items_file(file_path: str) -> Dict[str, List[Dict]]:
    """Parse the items_for_claude_analysis.txt file."""
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Split into forests and single paths
    parts = content.split('████████████████████████████████████████████████████████████████████████████████████████████████████')
    
    forests_section = None
    single_paths_section = None
    
    for i, part in enumerate(parts):
        if 'PART 1: FORESTS' in part:
            forests_section = part
        elif 'PART 2: SINGLE PATHS' in part:
            single_paths_section = part
    
    # Parse forests
    forests = []
    if forests_section:
        forest_items = re.split(r'FOREST #\d+/\d+', forests_section)
        for item in forest_items[1:]:  # Skip first empty split
            forests.append({
                'type': 'forest',
                'content': item.strip()
            })
    
    # Parse single paths
    single_paths = []
    if single_paths_section:
        path_items = re.split(r'SINGLE PATH #\d+/\d+', single_paths_section)
        for item in path_items[1:]:  # Skip first empty split
            single_paths.append({
                'type': 'single_path',
                'content': item.strip()
            })
    
    return {
        'forests': forests,
        'single_paths': single_paths
    }

def main():
    items_file = 'output/pavanduo/items_for_claude_analysis.txt'
    
    print("🔍 Parsing items file...")
    items = parse_items_file(items_file)
    
    num_forests = len(items['forests'])
    num_single_paths = len(items['single_paths'])
    total = num_forests + num_single_paths
    
    print(f"\n📊 Found {total} items:")
    print(f"  • {num_forests} forests")
    print(f"  • {num_single_paths} single paths")
    
    # Extract key patterns from each item
    print("\n🔍 Extracting patterns from all items...")
    
    all_patterns = []
    
    # Process forests
    for i, forest in enumerate(items['forests'], 1):
        content = forest['content']
        
        # Extract PR title
        pr_match = re.search(r'📋 PR TITLE: (.+)', content)
        pr_title = pr_match.group(1) if pr_match else "Unknown"
        
        # Extract file path
        file_match = re.search(r'🌳 FOREST: PR #\d+ - (.+)', content)
        file_path = file_match.group(1) if file_match else "Unknown"
        
        # Extract comment count
        comments_match = re.search(r'(\d+) comments discussing', content)
        num_comments = int(comments_match.group(1)) if comments_match else 0
        
        all_patterns.append({
            'id': f'FOREST-{i}',
            'type': 'forest',
            'pr_title': pr_title,
            'file_path': file_path,
            'num_comments': num_comments,
            'content_preview': content[:200]
        })
    
    # Process single paths
    for i, path in enumerate(items['single_paths'], 1):
        content = path['content']
        
        # Extract PR title
        pr_match = re.search(r'📋 PR TITLE: (.+)', content)
        pr_title = pr_match.group(1) if pr_match else "Unknown"
        
        # Extract file path
        file_match = re.search(r'🔗 SINGLE PATH: PR #\d+ - (.+)', content)
        file_path = file_match.group(1) if file_match else "Unknown"
        
        all_patterns.append({
            'id': f'PATH-{i}',
            'type': 'single_path',
            'pr_title': pr_title,
            'file_path': file_path,
            'num_comments': 1,
            'content_preview': content[:200]
        })
    
    # Save summary
    output_file = 'output/pavanduo/analysis_summary_172_items.txt'
    with open(output_file, 'w') as f:
        f.write("=" * 100 + "\n")
        f.write("FULL ANALYSIS OF 172 ITEMS\n")
        f.write("=" * 100 + "\n\n")
        
        f.write(f"Total Items: {total}\n")
        f.write(f"  • Forests: {num_forests} (multi-comment discussions)\n")
        f.write(f"  • Single Paths: {num_single_paths} (individual comments)\n\n")
        
        f.write("=" * 100 + "\n")
        f.write("ITEM BREAKDOWN\n")
        f.write("=" * 100 + "\n\n")
        
        for pattern in all_patterns:
            f.write(f"\n{pattern['id']}: {pattern['type'].upper()}\n")
            f.write(f"  File: {pattern['file_path']}\n")
            f.write(f"  PR: {pattern['pr_title']}\n")
            f.write(f"  Comments: {pattern['num_comments']}\n")
            f.write(f"  Preview: {pattern['content_preview']}...\n")
            f.write("-" * 100 + "\n")
    
    print(f"\n✅ Summary saved to: {output_file}")
    print(f"\n📊 Total Items Analyzed: {total}")

if __name__ == '__main__':
    main()
