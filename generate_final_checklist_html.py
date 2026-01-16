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


def _format_text_with_markdown(text):
    """Convert markdown backticks to HTML code tags."""
    import html as html_module
    import re
    # First escape HTML entities
    text = html_module.escape(text)
    # Then convert `code` to <code>code</code>
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return text


def _build_category_list_html(categories):
    """Generate HTML for category list in master panel."""
    category_list_html = ""
    for i, (category, items) in enumerate(categories):
        high_count = sum(1 for item in items if item['confidence'] == 'HIGH')
        medium_count = sum(1 for item in items if item['confidence'] == 'MEDIUM')
        low_count = sum(1 for item in items if item['confidence'] == 'LOW')
        
        active_class = "active" if i == 0 else ""
        
        category_list_html += f"""
        <div class="category-item {active_class}" data-category="{i}">
            <div class="category-item-header">
                <div class="category-name">{category}</div>
                <div class="category-count">{len(items)}</div>
            </div>
            <div class="category-meta">
                <span class="conf-badge conf-high">{high_count} high</span>
                <span class="conf-badge conf-medium">{medium_count} med</span>
                <span class="conf-badge conf-low">{low_count} low</span>
            </div>
        </div>
        """
    return category_list_html


def _build_advice_item_html(item):
    """Generate HTML for a single advice item."""
    import html as html_module
    
    confidence_class = {
        'HIGH': 'confidence-high',
        'MEDIUM': 'confidence-medium',
        'LOW': 'confidence-low'
    }.get(item['confidence'], 'confidence-low')
    
    confidence_label = {
        'HIGH': 'High',
        'MEDIUM': 'Medium',
        'LOW': 'Low'
    }.get(item['confidence'], 'Low')
    
    # Handle code example
    code_example_html = ""
    if item.get('code_example'):
        code_example = item['code_example']
        code_example = code_example.replace('```kotlin', '').replace('```', '').strip()
        code_example = code_example.replace('❌ BAD:', 'BAD:').replace('✅ GOOD:', 'GOOD:')
        code_example = code_example.replace('// ❌ BAD:', '// BAD:').replace('// ✅ GOOD:', '// GOOD:')
        code_example = html_module.escape(code_example)
        
        code_example_html = f"""
        <div class="code-example">
            <pre><code>{code_example}</code></pre>
        </div>
        """
    
    # Format text with markdown
    title_escaped = _format_text_with_markdown(item['title'])
    what_escaped = _format_text_with_markdown(item['what'])
    where_escaped = _format_text_with_markdown(item['where'])
    why_escaped = _format_text_with_markdown(item['why'])
    how_escaped = _format_text_with_markdown(item['how'])
    
    return f"""
    <div class="advice-item">
        <div class="advice-title">
            <div class="advice-title-text">{title_escaped}</div>
            <span class="confidence {confidence_class}">{confidence_label}</span>
        </div>
        <div class="advice-section">
            <span class="advice-label">WHAT</span>
            <span class="advice-text">{what_escaped}</span>
        </div>
        <div class="advice-section">
            <span class="advice-label">WHERE</span>
            <span class="advice-text">{where_escaped}</span>
        </div>
        <div class="advice-section">
            <span class="advice-label">WHY</span>
            <span class="advice-text">{why_escaped}</span>
        </div>
        <div class="advice-section">
            <span class="advice-label">HOW</span>
            <span class="advice-text">{how_escaped}</span>
        </div>
        {code_example_html}
    </div>
    """


def _build_detail_content_html(categories):
    """Generate HTML for detail panel content."""
    detail_content_html = ""
    for i, (category, items) in enumerate(categories):
        display_style = "block" if i == 0 else "none"
        
        items_html = ""
        for item in items:
            items_html += _build_advice_item_html(item)
        
        detail_content_html += f"""
        <div class="category-detail" id="category-{i}" style="display: {display_style};">
            <div class="detail-category-header">
                <h2>{category}</h2>
                <div class="detail-category-count">{len(items)} items</div>
            </div>
            <div class="category-content">
                {items_html}
            </div>
        </div>
        """
    return detail_content_html


def generate_html(username, advice_items):
    """Generate beautiful HTML checklist with master-detail design."""
    categories = group_by_category(advice_items)
    total_items = len(advice_items)
    
    # Count by confidence
    from collections import Counter
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    
    # Build HTML components using extracted methods
    category_list_html = _build_category_list_html(categories)
    detail_content_html = _build_detail_content_html(categories)
    
    # Generate complete HTML page
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pre-Commit Checklist - {username}</title>
    <style>
        /* Technical Minimalism Design (developer.android.com style) */
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Google Sans', 'Roboto', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #f8f9fa;
            color: #202124;
        }}
        
        .app-container {{
            height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        
        /* Header - Clean Material Design */
        .header {{
            background: #fff;
            color: #202124;
            padding: 20px 48px 20px 24px;
            border-bottom: 1px solid #dadce0;
        }}
        
        .header h1 {{
            font-size: 1.5rem;
            font-weight: 400;
            margin-bottom: 6px;
            color: #202124;
            letter-spacing: 0;
            line-height: 1.4;
        }}
        
        .header .subtitle {{
            font-size: 0.875rem;
            color: #5f6368;
            font-weight: 400;
            line-height: 1.5;
            margin-bottom: 8px;
        }}
        
        .traceability-line {{
            margin-bottom: 12px;
            font-size: 0.875rem;
            color: #5f6368;
            line-height: 1.6;
        }}
        
        .traceability-line strong {{
            color: #202124;
            font-weight: 500;
        }}
        
        .stats-header {{
            display: flex;
            gap: 8px;
            font-size: 0.875rem;
            color: #5f6368;
            align-items: center;
        }}
        
        .stats-header span {{
            font-weight: 400;
        }}
        
        .stats-separator {{
            color: #dadce0;
            margin: 0 4px;
        }}
        
        /* Main Content */
        .main-content {{
            flex: 1;
            display: flex;
            overflow: hidden;
            background: #f8f9fa;
        }}
        
        /* Master Panel */
        .master-panel {{
            width: 320px;
            background: #fff;
            border-right: 1px solid #e8eaed;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }}
        
        .master-header {{
            padding: 24px 24px 20px 24px;
            background: #fff;
            border-bottom: 1px solid #dadce0;
        }}
        
        .master-header h2 {{
            font-size: 0.6875rem;
            color: #5f6368;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 4px;
        }}
        
        .master-header .subtitle {{
            font-size: 0.8125rem;
            color: #80868b;
            font-weight: 400;
        }}
        
        .category-list {{
            flex: 1;
            overflow-y: auto;
        }}
        
        .category-item {{
            padding: 16px 24px;
            cursor: pointer;
            background: #fff;
            border-bottom: 1px solid #f1f3f4;
            transition: background-color 150ms ease;
        }}
        
        .category-item:hover {{
            background: #f8f9fa;
        }}
        
        .category-item.active {{
            background: #e8f0fe;
            border-left: 4px solid #1a73e8;
            padding-left: 20px;
        }}
        
        .category-item-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        
        .category-name {{
            font-weight: 400;
            color: #202124;
            font-size: 0.875rem;
            line-height: 1.4;
        }}
        
        .category-count {{
            background: #f1f3f4;
            color: #5f6368;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.6875rem;
            font-weight: 500;
        }}
        
        .category-item.active .category-count {{
            background: #1a73e8;
            color: #fff;
        }}
        
        .category-meta {{
            display: flex;
            gap: 6px;
            font-size: 0.6875rem;
            color: #80868b;
        }}
        
        .conf-badge {{
            font-weight: 400;
        }}
        
        /* Detail Panel */
        .detail-panel {{
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            background: #f8f9fa;
        }}
        
        .detail-content {{
            flex: 1;
            overflow-y: auto;
            padding: 24px 48px 24px 24px;
            background: #fff;
        }}
        
        .detail-category-header {{
            margin-bottom: 32px;
            padding-bottom: 20px;
            border-bottom: 2px solid #e8eaed;
        }}
        
        .detail-category-header h2 {{
            font-size: 1.375rem;
            color: #202124;
            margin-bottom: 8px;
            font-weight: 400;
            letter-spacing: 0;
        }}
        
        .detail-category-count {{
            font-size: 0.875rem;
            color: #5f6368;
            font-weight: 400;
        }}
        
        .category-detail {{
            display: none;
        }}
        
        .advice-item {{
            background: #fff;
            border: 1px solid #e8eaed;
            padding: 28px;
            margin-bottom: 20px;
            border-radius: 8px;
        }}
        
        .advice-title {{
            font-size: 1rem;
            color: #202124;
            margin-bottom: 16px;
            font-weight: 400;
            line-height: 1.6;
            padding-bottom: 12px;
            border-bottom: 1px solid #f1f3f4;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
        }}
        
        .advice-title-text {{
            flex: 1;
            padding-right: 16px;
        }}
        
        .advice-section {{
            margin: 12px 0;
            line-height: 1.7;
        }}
        
        .advice-label {{
            font-weight: 500;
            color: #5f7d95;
            display: inline;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            background: #f1f3f4;
            padding: 2px 8px;
            border-radius: 10px;
            margin-right: 8px;
        }}
        
        .advice-text {{
            color: #3c4043;
            font-size: 0.9375rem;
            line-height: 1.7;
            display: inline;
        }}
        
        .advice-text code, .advice-title-text code {{
            background: #f1f3f4;
            color: #3d6ba8;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Roboto Mono', 'SF Mono', Monaco, monospace;
            font-size: 0.875em;
        }}
        
        .confidence {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 0.6875rem;
            font-weight: 400;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            background: #f8f9fa;
            color: #5f6368;
            flex-shrink: 0;
        }}
        
        .code-example {{
            background: #f8f9fa;
            border-left: 3px solid #e8eaed;
            border-radius: 4px;
            overflow-x: auto;
            margin-top: 20px;
            padding: 20px;
        }}
        
        .code-example pre {{
            margin: 0;
            background: transparent;
            padding: 0;
        }}
        
        .code-example code {{
            font-family: 'Roboto Mono', 'SF Mono', Monaco, 'Cascadia Code', 'Courier New', monospace;
            font-size: 0.8125rem;
            line-height: 1.7;
            color: #202124;
            white-space: pre;
        }}
        
        /* Scrollbar styling - Subtle Material Design */
        .category-list::-webkit-scrollbar,
        .detail-content::-webkit-scrollbar {{
            width: 12px;
        }}
        
        .category-list::-webkit-scrollbar-track,
        .detail-content::-webkit-scrollbar-track {{
            background: #f1f3f4;
        }}
        
        .category-list::-webkit-scrollbar-thumb,
        .detail-content::-webkit-scrollbar-thumb {{
            background: #dadce0;
            border-radius: 6px;
        }}
        
        .category-list::-webkit-scrollbar-thumb:hover,
        .detail-content::-webkit-scrollbar-thumb:hover {{
            background: #bdc1c6;
        }}
    </style>
</head>
<body>
    <div class="app-container">
        <div class="header">
            <h1>{username}'s Duolingo android pre commit adviced checklist</h1>
            <div class="subtitle">Advice from code review analysis</div>
            <div class="traceability-line">
                Pipeline: <strong>458 comments</strong> → <strong>172 items</strong> (84 forests + 88 paths) → <strong>{total_items} unique advice</strong>
            </div>
            <div class="stats-header">
                <span>{confidence_counts.get('HIGH', 0)} High Priority</span>
                <span class="stats-separator">•</span>
                <span>{confidence_counts.get('MEDIUM', 0)} Medium</span>
                <span class="stats-separator">•</span>
                <span>{confidence_counts.get('LOW', 0)} Low</span>
                <span class="stats-separator">•</span>
                <span>3.3:1 compression</span>
            </div>
        </div>
        
        <div class="main-content">
            <!-- Master Panel (Left) -->
            <div class="master-panel">
                <div class="master-header">
                    <h2>Categories</h2>
                </div>
                <div class="category-list">
                    {category_list_html}
                </div>
            </div>
            
            <!-- Detail Panel (Right) -->
            <div class="detail-panel">
                <div class="detail-content">
                    {detail_content_html}
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // Category navigation
        const categoryItems = document.querySelectorAll('.category-item');
        const categoryDetails = document.querySelectorAll('.category-detail');
        
        categoryItems.forEach((item, index) => {{
            item.addEventListener('click', () => {{
                // Update active category
                categoryItems.forEach(c => c.classList.remove('active'));
                item.classList.add('active');
                
                // Show corresponding detail
                categoryDetails.forEach(d => d.style.display = 'none');
                document.getElementById(`category-${{index}}`).style.display = 'block';
            }});
        }});
    </script>
</body>
</html>
    """
    
    return html_content


def main():
    """Generate HTML checklist from cached JSON."""
    username = sys.argv[1] if len(sys.argv) > 1 else 'pavanduo'
    
    print(f"\n{'='*80}")
    print(f"📋 GENERATING HTML CHECKLIST FOR {username}")
    print(f"{'='*80}")
    
    advice_items = load_advice_items(username)
    
    if not advice_items:
        return
    
    print(f"\n📂 Loading advice items from JSON...")
    print(f"✅ Loaded {len(advice_items)} advice items")
    
    print(f"\n🎨 Generating HTML...")
    html_content = generate_html(username, advice_items)
    
    # Save HTML
    output_file = Path(f"output/{username}/claude_deep_analysis_checklist.html")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(html_content)
    
    print(f"✅ HTML generated!")
    
    # Show stats
    from collections import Counter
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    
    print(f"\n{'='*80}")
    print(f"📄 Saved to: {output_file}")
    print(f"📊 Total items: {len(advice_items)}")
    print(f"   - 🔴 HIGH: {confidence_counts.get('HIGH', 0)}")
    print(f"   - 🟡 MEDIUM: {confidence_counts.get('MEDIUM', 0)}")
    print(f"   - 🟢 LOW: {confidence_counts.get('LOW', 0)}")
    print(f"{'='*80}")
    print(f"\n📝 Next step:")
    print(f"   python generate_markdown_checklist.py {username}")
    print()


if __name__ == '__main__':
    main()
