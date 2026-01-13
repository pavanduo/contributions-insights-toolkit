#!/usr/bin/env python3
"""
Generate pre-commit checklist from code review analysis data
This creates a markdown checklist based on actual review patterns
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

def load_analyzed_comments(username):
    """Load analyzed comments for user."""
    data_file = Path(f"data/{username}/analyzed_comments.json")
    if not data_file.exists():
        print(f"❌ Error: {data_file} not found")
        sys.exit(1)
    
    with open(data_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def extract_patterns_by_category(analyzed_data):
    """Extract common patterns grouped by category."""
    patterns = defaultdict(list)
    
    for category, comments_list in analyzed_data.get('categorized', {}).items():
        for item in comments_list[:10]:  # Top 10 per category
            comment = item.get('comment', {})
            body = comment.get('body', '')
            
            if body and len(body) > 20:
                # Extract key phrases
                patterns[category].append({
                    'text': body[:200],  # First 200 chars
                    'pr': comment.get('pr_number'),
                    'author': comment.get('author')
                })
    
    return patterns

def generate_checklist_markdown(patterns, username):
    """Generate markdown checklist."""
    md = f"""# Code Review Pre-Commit Checklist
    
**Generated from:** {username}'s code review analysis  
**Purpose:** Check your code against these common review patterns before committing

---

## How to Use

1. **Before committing**, review this checklist
2. **Check each category** relevant to your changes
3. **Fix any issues** before pushing

---

"""
    
    # Sort categories by number of patterns
    sorted_categories = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
    
    for category, items in sorted_categories:
        if not items:
            continue
            
        md += f"## {category} ({len(items)} patterns)\n\n"
        
        for idx, item in enumerate(items, 1):
            text = item['text'].replace('\n', ' ').strip()
            if len(text) > 150:
                text = text[:147] + "..."
            
            md += f"- [ ] **{idx}.** {text}\n"
            md += f"  - _From PR #{item['pr']} by {item['author']}_\n\n"
        
        md += "---\n\n"
    
    return md

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 generate_precommit_checklist.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    
    print(f"📋 Generating pre-commit checklist for {username}...")
    
    # Load data
    analyzed_data = load_analyzed_comments(username)
    
    # Extract patterns
    patterns = extract_patterns_by_category(analyzed_data)
    
    # Generate markdown
    checklist_md = generate_checklist_markdown(patterns, username)
    
    # Save
    output_file = Path(f"output/{username}_precommit_checklist.md")
    output_file.write_text(checklist_md, encoding='utf-8')
    
    print(f"✅ Checklist generated: {output_file}")
    print(f"   Total categories: {len(patterns)}")
    print(f"   Total patterns: {sum(len(items) for items in patterns.values())}")
    print()
    print("📝 Next steps:")
    print("   1. Review the checklist")
    print("   2. Copy to duolingo-android/.github/PULL_REQUEST_CHECKLIST.md")
    print("   3. Reference in PR template")

if __name__ == "__main__":
    main()
