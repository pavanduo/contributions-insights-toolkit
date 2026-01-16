#!/usr/bin/env python3
"""
Generate the final high-quality pre-commit checklist HTML.

This script loads advice items from JSON (created by Claude in Cursor) and generates HTML.

WORKFLOW (Cursor-native):
1. Run: python prepare_comments_100_percent_real_code.py
2. Run: python claude_deep_analysis.py
3. Ask Claude in Cursor: "Analyze output/<username>/items_for_claude_analysis.txt 
   and save results to output/<username>/advice_items.json"
4. Run: python generate_final_checklist_html.py <username>

This approach is 100% deterministic:
- Claude analyzes ONCE and saves to JSON
- JSON is the source of truth (cached results)
- Same JSON → same HTML/Markdown every time
- No API calls, no randomness, fully reproducible
"""

import sys
import json
from pathlib import Path
from datetime import datetime


def load_advice_items(username):
    """
    Load advice items from JSON created by Claude in Cursor.
    
    Returns: List of advice item dictionaries
    """
    json_file = Path(f"output/{username}/advice_items.json")
    
    if not json_file.exists():
        print("\n" + "="*80)
        print("❌ ERROR: advice_items.json not found")
        print("="*80)
        print(f"\nExpected location: {json_file}")
        print("\n📋 WORKFLOW: Generate advice items with Claude in Cursor")
        print("-" * 80)
        print("1. Prepare data:")
        print("   python prepare_comments_100_percent_real_code.py")
        print("   python claude_deep_analysis.py")
        print("\n2. Open Cursor Chat and ask Claude:")
        print(f"   'Read output/{username}/items_for_claude_analysis.txt")
        print("    Analyze all items systematically and save results to")
        print(f"    output/{username}/advice_items.json with format:")
        print("    [{{category, title, what, where, why, how, confidence, code_example}}]'")
        print("\n3. After Claude saves JSON, run this script again")
        print("="*80 + "\n")
        sys.exit(1)
    
    with open(json_file, 'r') as f:
        return json.load(f)


def group_by_category(advice_items):
    """Group advice items by category."""
    from collections import defaultdict
    
    by_category = defaultdict(list)
    for item in advice_items:
        by_category[item['category']].append(item)
    
    # Sort by item count (descending) - deterministic
    return sorted(by_category.items(), key=lambda x: (-len(x[1]), x[0]))


def generate_html(username, advice_items):
    """Generate beautiful HTML checklist."""
    
    categories = group_by_category(advice_items)
    total_items = len(advice_items)
    
    # Count by confidence
    from collections import Counter
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    
    # Build category sections
    category_html = ""
    for category, items in categories:
        category_html += build_category_section(category, items)
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pre-Commit Checklist - {username}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        header {{
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .subtitle {{ font-size: 1.2em; opacity: 0.9; margin-top: 10px; }}
        .stats {{
            margin-top: 20px;
            display: flex;
            justify-content: center;
            gap: 30px;
            font-size: 1.1em;
        }}
        .stat {{ background: rgba(255,255,255,0.1); padding: 10px 20px; border-radius: 8px; }}
        .content {{ padding: 40px; }}
        .category {{
            margin-bottom: 40px;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            overflow: hidden;
        }}
        .category-header {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .category-header:hover {{
            background: linear-gradient(135deg, #e0e5ec 0%, #b8c6db 100%);
        }}
        .category-title {{ font-size: 1.5em; font-weight: 600; color: #1e3c72; }}
        .category-count {{
            background: #1e3c72;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 600;
        }}
        .items-list {{ padding: 20px; background: #fafafa; display: none; }}
        .items-list.active {{ display: block; }}
        .advice-item {{
            background: white;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .advice-item:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            transform: translateX(5px);
        }}
        .advice-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        .advice-title {{
            font-weight: 600;
            font-size: 1.1em;
            color: #1e3c72;
            flex: 1;
        }}
        .confidence {{
            padding: 3px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
        }}
        .confidence-HIGH {{ background: #ffebee; color: #c62828; }}
        .confidence-MEDIUM {{ background: #fff8e1; color: #f57c00; }}
        .confidence-LOW {{ background: #e8f5e9; color: #2e7d32; }}
        .advice-details {{ display: none; margin-top: 15px; padding-top: 15px; border-top: 1px solid #e0e0e0; }}
        .advice-details.active {{ display: block; }}
        .detail-section {{ margin-bottom: 12px; }}
        .detail-label {{ font-weight: 600; color: #666; margin-bottom: 5px; }}
        .detail-content {{ color: #333; line-height: 1.6; }}
        pre {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 6px;
            overflow-x: auto;
            margin: 10px 0;
            font-size: 0.9em;
        }}
        .footer {{
            text-align: center;
            padding: 30px;
            background: #f5f5f5;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 Pre-Commit Checklist</h1>
            <div class="subtitle">Generated from Code Review Analysis</div>
            <div class="stats">
                <div class="stat">📊 {total_items} Items</div>
                <div class="stat">🔴 {confidence_counts.get('HIGH', 0)} High</div>
                <div class="stat">🟡 {confidence_counts.get('MEDIUM', 0)} Medium</div>
                <div class="stat">🟢 {confidence_counts.get('LOW', 0)} Low</div>
            </div>
        </header>
        
        <div class="content">
            {category_html}
        </div>
        
        <div class="footer">
            <p><strong>Analyzed by Claude in Cursor</strong></p>
            <p>Generated: {datetime.now().strftime("%B %d, %Y at %H:%M")}</p>
            <p>100% Deterministic • Cached from advice_items.json</p>
        </div>
    </div>
    
    <script>
        // Toggle category
        document.querySelectorAll('.category-header').forEach(header => {{
            header.addEventListener('click', () => {{
                const list = header.nextElementSibling;
                list.classList.toggle('active');
            }});
        }});
        
        // Toggle advice details
        document.querySelectorAll('.advice-item').forEach(item => {{
            item.addEventListener('click', () => {{
                const details = item.querySelector('.advice-details');
                details.classList.toggle('active');
            }});
        }});
        
        // Open first category by default
        document.querySelector('.items-list')?.classList.add('active');
    </script>
</body>
</html>"""


def build_category_section(category, items):
    """Build HTML for a single category."""
    items_html = ""
    
    for item in items:
        confidence_class = f"confidence-{item['confidence']}"
        
        details_html = f"""
            <div class="detail-section">
                <div class="detail-label">WHAT:</div>
                <div class="detail-content">{item['what']}</div>
            </div>
            <div class="detail-section">
                <div class="detail-label">WHERE:</div>
                <div class="detail-content">{item['where']}</div>
            </div>
            <div class="detail-section">
                <div class="detail-label">WHY:</div>
                <div class="detail-content">{item['why']}</div>
            </div>
            <div class="detail-section">
                <div class="detail-label">HOW:</div>
                <div class="detail-content">{item['how']}</div>
            </div>
        """
        
        if item.get('code_example'):
            details_html += f"""
            <div class="detail-section">
                <div class="detail-label">CODE EXAMPLE:</div>
                <pre>{item['code_example']}</pre>
            </div>
            """
        
        items_html += f"""
        <div class="advice-item">
            <div class="advice-header">
                <div class="advice-title">{item['title']}</div>
                <span class="confidence {confidence_class}">{item['confidence']}</span>
            </div>
            <div class="advice-details">
                {details_html}
            </div>
        </div>
        """
    
    return f"""
    <div class="category">
        <div class="category-header">
            <div class="category-title">{category}</div>
            <div class="category-count">{len(items)}</div>
        </div>
        <div class="items-list">
            {items_html}
        </div>
    </div>
    """


def main():
    """Generate HTML checklist from cached JSON."""
    username = sys.argv[1] if len(sys.argv) > 1 else 'pavanduo'
    
    print(f"\n{'='*80}")
    print(f"📋 GENERATING HTML CHECKLIST FOR {username}")
    print(f"{'='*80}\n")
    
    # Load advice items from JSON (created by Claude in Cursor)
    print("📂 Loading advice items from JSON...")
    advice_items = load_advice_items(username)
    print(f"✅ Loaded {len(advice_items)} advice items\n")
    
    # Generate HTML
    print("🎨 Generating HTML...")
    html = generate_html(username, advice_items)
    
    # Save to output
    output_dir = Path(f"output/{username}")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "claude_deep_analysis_checklist.html"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ HTML generated!\n")
    print(f"{'='*80}")
    print(f"📄 Saved to: {output_file}")
    print(f"📊 Total items: {len(advice_items)}")
    
    # Count by confidence
    from collections import Counter
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    print(f"   - 🔴 HIGH: {confidence_counts.get('HIGH', 0)}")
    print(f"   - 🟡 MEDIUM: {confidence_counts.get('MEDIUM', 0)}")
    print(f"   - 🟢 LOW: {confidence_counts.get('LOW', 0)}")
    print(f"{'='*80}\n")
    
    print("📝 Next step:")
    print(f"   python generate_markdown_checklist.py {username}")
    print()


if __name__ == '__main__':
    main()
