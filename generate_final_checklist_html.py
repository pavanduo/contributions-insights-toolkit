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
    """Generate beautiful HTML checklist with master-detail design."""
    import html as html_module
    
    categories = group_by_category(advice_items)
    total_items = len(advice_items)
    
    # Count by confidence
    from collections import Counter
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    
    # Build category list for master panel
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
    
    # Build detail content for each category (backup HTML style)
    detail_content_html = ""
    for i, (category, items) in enumerate(categories):
        display_style = "block" if i == 0 else "none"
        
        items_html = ""
        for item in items:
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
            
            code_example_html = ""
            if item.get('code_example'):
                # Clean up code example: remove markdown code fences and escape HTML
                code_example = item['code_example']
                # Remove ```kotlin or ``` markers
                code_example = code_example.replace('```kotlin', '').replace('```', '').strip()
                # Remove emoji icons and clean up BAD/GOOD markers
                code_example = code_example.replace('❌ BAD:', 'BAD:').replace('✅ GOOD:', 'GOOD:')
                code_example = code_example.replace('// ❌ BAD:', '// BAD:').replace('// ✅ GOOD:', '// GOOD:')
                # Escape HTML entities
                code_example = html_module.escape(code_example)
                
                code_example_html = f"""
                <div class="code-example">
                    <pre><code>{code_example}</code></pre>
                </div>
                """
            
            # Escape HTML in text content and convert markdown inline code
            def format_text_with_code(text):
                """Convert markdown backticks to HTML code tags."""
                import re
                # First escape HTML entities
                text = html_module.escape(text)
                # Then convert `code` to <code>code</code>
                text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
                return text
            
            title_escaped = format_text_with_code(item['title'])
            what_escaped = format_text_with_code(item['what'])
            where_escaped = format_text_with_code(item['where'])
            why_escaped = format_text_with_code(item['why'])
            how_escaped = format_text_with_code(item['how'])
            
            items_html += f"""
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
        
        detail_content_html += f"""
        <div class="detail-category-content" data-category="{i}" style="display: {display_style};">
            <div class="detail-category-header">
                <h2>{category}</h2>
                <p class="detail-category-count">{len(items)} items</p>
            </div>
            {items_html}
        </div>
        """
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Duolingo Android Pre-Commit Checklist - {username}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: 'Google Sans', 'Roboto', -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background: #f8f9fa;
            height: 100vh;
            overflow: hidden;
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
        
        /* Advice Item - Clean Material Design */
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
            width: 6px;
        }}
        
        .category-list::-webkit-scrollbar-track,
        .detail-content::-webkit-scrollbar-track {{
            background: transparent;
        }}
        
        .category-list::-webkit-scrollbar-thumb,
        .detail-content::-webkit-scrollbar-thumb {{
            background: #dadce0;
            border-radius: 3px;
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
            
            <!-- Detail Panel (Right) - Rich backup style -->
            <div class="detail-panel">
                <div class="detail-content">
                    {detail_content_html}
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // Category navigation
        document.querySelectorAll('.category-item').forEach(item => {{
            item.addEventListener('click', () => {{
                // Update active state
                document.querySelectorAll('.category-item').forEach(i => i.classList.remove('active'));
                item.classList.add('active');
                
                // Show corresponding detail content
                const categoryIndex = item.dataset.category;
                document.querySelectorAll('.detail-category-content').forEach(content => {{
                    content.style.display = content.dataset.category === categoryIndex ? 'block' : 'none';
                }});
                
                // Scroll to top of detail panel
                document.querySelector('.detail-content').scrollTop = 0;
            }});
        }});
    </script>
</body>
</html>"""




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
