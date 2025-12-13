#!/usr/bin/env python3
"""
Generate Android pre-commit checklist from code review analysis data
This creates a checklist for duolingo-android based on real review patterns
"""

import re
import sys
from pathlib import Path

def extract_categories_from_html(username):
    """Extract categorized comments from HTML."""
    html_file = Path(f"output/analysis/{username}_code_review_analysis.html")
    
    if not html_file.exists():
        print(f"❌ Error: {html_file} not found")
        sys.exit(1)
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Extract the categoriesData array
    match = re.search(r'const categoriesData\s*=\s*(\[.*?\]);', html_content, re.DOTALL)
    
    if not match:
        print("❌ Could not find categories data in HTML")
        sys.exit(1)
    
    # Parse the data (it's embedded as JavaScript)
    import json
    categories_json = match.group(1)
    categories = json.loads(categories_json)
    
    return categories

def generate_android_checklist(categories, username):
    """Generate Android-specific pre-commit checklist."""
    
    md = f"""# Android Pre-Commit Checklist (duolingo-android)

**Generated from:** {username}'s code review analysis ({len(categories)} categories, {sum(cat['count'] for cat in categories)} total patterns)

**Purpose:** Check your Android PR against common review patterns before committing

---

## How to Use

1. **Before creating a PR**, review this checklist
2. **Check items relevant to your changes**
3. **Fix any issues** before requesting review

---

"""
    
    # Sort by count (most common first)
    sorted_categories = sorted(categories, key=lambda x: x['count'], reverse=True)
    
    # Generate checklist by category
    for cat in sorted_categories:
        name = cat['name']
        count = cat['count']
        desc = cat['description']
        stats = cat['stats']
        
        md += f"## {name}\n\n"
        md += f"_{desc}_ • **{count} patterns found**\n\n"
        md += f"**Confidence:** "
        if stats['high'] > 0:
            md += f"{stats['high']} High "
        if stats['medium'] > 0:
            md += f"{stats['medium']} Medium "
        if stats['low'] > 0:
            md += f"{stats['low']} Low"
        md += "\n\n"
        
        # Extract top patterns from comments
        comments = cat.get('comments', [])[:5]  # Top 5
        
        for idx, item in enumerate(comments, 1):
            comment = item['comment']
            body = comment['body']
            
            # Clean up body
            body = body.replace('\r\n', ' ').replace('\n', ' ')
            body = re.sub(r'<[^>]+>', '', body)  # Remove HTML
            body = re.sub(r'\s+', ' ', body).strip()
            
            if len(body) > 150:
                body = body[:147] + "..."
            
            md += f"- [ ] {body}\n"
            if 'comment_url' in comment:
                md += f"  - _From PR #{comment['pr_number']}_\n"
            md += "\n"
        
        md += "---\n\n"
    
    return md

def generate_bash_hook(checklist_file):
    """Generate pre-commit hook script."""
    hook = f"""#!/bin/bash
# Pre-commit hook for duolingo-android
# Reminds engineer to check against code review patterns

CHECKLIST_FILE="{checklist_file}"

if [ -f "$CHECKLIST_FILE" ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📋 PRE-COMMIT CHECKLIST REMINDER"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Please review the checklist before pushing:"
    echo "  $CHECKLIST_FILE"
    echo ""
    echo "Common review patterns:"
    grep "^## " "$CHECKLIST_FILE" | sed 's/^## /  ✓ /'
    echo ""
    read -p "Have you checked relevant items? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Commit cancelled. Please review the checklist."
        exit 1
    fi
fi

exit 0
"""
    return hook

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 generate_android_checklist.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    
    print(f"📋 Generating Android pre-commit checklist for {username}...")
    
    # Extract categories
    categories = extract_categories_from_html(username)
    
    # Generate checklist
    checklist_md = generate_android_checklist(categories, username)
    
    # Save checklist
    output_file = Path("ANDROID_PRECOMMIT_CHECKLIST.md")
    output_file.write_text(checklist_md, encoding='utf-8')
    
    # Generate pre-commit hook
    hook_script = generate_bash_hook(str(output_file))
    hook_file = Path("pre-commit-hook.sh")
    hook_file.write_text(hook_script, encoding='utf-8')
    hook_file.chmod(0o755)
    
    print(f"✅ Checklist generated: {output_file}")
    print(f"   Total categories: {len(categories)}")
    print(f"   Total patterns: {sum(cat['count'] for cat in categories)}")
    print()
    print(f"✅ Pre-commit hook generated: {hook_file}")
    print()
    print("📝 Next steps:")
    print("   1. Review ANDROID_PRECOMMIT_CHECKLIST.md")
    print("   2. Copy to duolingo-android root directory")
    print("   3. Install hook: cp pre-commit-hook.sh .git/hooks/pre-commit")
    print("   4. Reference in PR template")

if __name__ == "__main__":
    main()
