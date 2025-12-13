#!/usr/bin/env python3
"""
Extract categorized comments from code review analysis HTML
"""

import json
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup

def extract_from_html(username):
    """Extract categorized comments from HTML."""
    html_file = Path(f"output/analysis/{username}_code_review_analysis.html")
    
    if not html_file.exists():
        print(f"❌ Error: {html_file} not found")
        sys.exit(1)
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Extract embedded JSON data
    # Look for: const categorizedData =
    match = re.search(r'const categorizedData\s*=\s*(\{.*?\});', html_content, re.DOTALL)
    
    if not match:
        print("❌ Could not find categorized data in HTML")
        sys.exit(1)
    
    json_str = match.group(1)
    categorized_data = json.loads(json_str)
    
    return categorized_data

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 extract_categorized_comments.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    
    print(f"📊 Extracting categorized comments for {username}...")
    
    # Extract from HTML
    categorized_data = extract_from_html(username)
    
    # Save to JSON
    output_file = Path(f"data/{username}/categorized_comments.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(categorized_data, f, indent=2, ensure_ascii=False)
    
    # Print summary
    total_comments = sum(len(comments) for comments in categorized_data.values())
    print(f"✅ Extracted {total_comments} comments across {len(categorized_data)} categories")
    print(f"   Saved to: {output_file}")

if __name__ == "__main__":
    main()
