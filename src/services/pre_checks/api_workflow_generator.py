# @deprecated - Use AI workflow instead
#!/usr/bin/env python3
"""
Automated Checklist Generator - Fully automated AI-powered checklist generation.

This module orchestrates the entire checklist generation pipeline:
1. Load comments with code context
2. Group into forests and single paths
3. Analyze each with Claude AI
4. Deduplicate and consolidate
5. Generate beautiful HTML output
"""

import json
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
from dataclasses import asdict

from src.services.pre_checks.api_analyzer import ClaudeAnalyzer, AnalyzedAdvice, deduplicate_advice


class AutomatedChecklistGenerator:
    """
    Fully automated checklist generator using Claude AI.
    
    This replaces the manual analysis workflow with a fully automated pipeline.
    """
    
    def __init__(self, username: str, api_key: str = None):
        """
        Initialize automated generator.
        
        Args:
            username: GitHub username for data paths
            api_key: Anthropic API key (optional, uses env var if not provided)
        """
        self.username = username
        self.data_dir = Path(f"output/{username}")
        self.analyzer = ClaudeAnalyzer(api_key)
    
    def generate_checklist(self, output_html_path: str = None) -> Tuple[List[AnalyzedAdvice], str]:
        """
        Generate complete checklist automatically.
        
        Args:
            output_html_path: Optional custom output path
            
        Returns:
            (advice_items, html_path) tuple
        """
        print("🚀 Starting Automated Checklist Generation")
        print("=" * 80)
        
        # Step 1: Load data
        print("\n📂 Step 1: Loading comments with code context...")
        comments = self._load_comments()
        print(f"   ✅ Loaded {len(comments)} comments")
        
        # Step 2: Group into forests and single paths
        print("\n🌳 Step 2: Grouping into forests and single paths...")
        forests, single_paths = self._group_comments(comments)
        print(f"   ✅ {len(forests)} forests (discussions)")
        print(f"   ✅ {len(single_paths)} single paths")
        
        # Step 3: Analyze forests
        print(f"\n🤖 Step 3: Analyzing {len(forests)} forests with Claude AI...")
        forest_advice = self._analyze_forests(forests)
        print(f"   ✅ Extracted {len(forest_advice)} advice items from forests")
        
        # Step 4: Analyze single paths
        print(f"\n🤖 Step 4: Analyzing {len(single_paths)} single paths with Claude AI...")
        path_advice = self._analyze_single_paths(single_paths)
        print(f"   ✅ Extracted {len(path_advice)} advice items from single paths")
        
        # Step 5: Deduplicate
        print(f"\n🔄 Step 5: Deduplicating and consolidating...")
        all_advice = forest_advice + path_advice
        final_advice = deduplicate_advice(all_advice)
        print(f"   ✅ Consolidated to {len(final_advice)} unique advice items")
        
        # Step 6: Save results
        print(f"\n💾 Step 6: Saving results...")
        self._save_advice_json(final_advice)
        
        # Step 7: Generate HTML
        print(f"\n🎨 Step 7: Generating HTML checklist...")
        html_path = output_html_path or str(self.data_dir / "automated_checklist.html")
        self._generate_html(final_advice, html_path)
        print(f"   ✅ HTML saved to: {html_path}")
        
        print("\n" + "=" * 80)
        print("✅ CHECKLIST GENERATION COMPLETE!")
        print(f"📊 Total advice items: {len(final_advice)}")
        print(f"📄 Output: {html_path}")
        
        return final_advice, html_path
    
    def _load_comments(self) -> List[Dict]:
        """Load comments with full code context."""
        comments_file = self.data_dir / "comments_with_full_code.json"
        
        if not comments_file.exists():
            raise FileNotFoundError(
                f"Comments file not found: {comments_file}\n"
                "Run prepare_comments_100_percent_real_code.py first."
            )
        
        with open(comments_file, 'r') as f:
            return json.load(f)
    
    def _group_comments(self, comments: List[Dict]) -> Tuple[List[Tuple], List[Tuple]]:
        """
        Group comments into forests (discussions) and single paths.
        
        Returns:
            (forests, single_paths) where each is list of ((pr, file), comments) tuples
        """
        by_pr_file = defaultdict(list)
        
        for comment in comments:
            key = (comment['pr_number'], comment['file_path'])
            by_pr_file[key].append(comment)
        
        forests = [(k, v) for k, v in by_pr_file.items() if len(v) > 1]
        single_paths = [(k, v) for k, v in by_pr_file.items() if len(v) == 1]
        
        # Sort deterministically: by (pr_number, file_path) for consistent ordering
        forests.sort(key=lambda x: x[0])  # x[0] is (pr_number, file_path) tuple
        single_paths.sort(key=lambda x: x[0])
        
        return forests, single_paths
    
    def _analyze_forests(self, forests: List[Tuple]) -> List[AnalyzedAdvice]:
        """Analyze all forests using Claude AI."""
        all_advice = []
        
        for i, (key, comments) in enumerate(forests, 1):
            pr_number, file_path = key
            
            print(f"   🌳 Analyzing forest {i}/{len(forests)}: PR #{pr_number} - {file_path} ({len(comments)} comments)")
            
            # Get code context (use first comment's code)
            code_context = comments[0].get('code_snippet', '')
            
            try:
                advice_items = self.analyzer.analyze_forest(
                    pr_number=pr_number,
                    file_path=file_path,
                    comments=comments,
                    code_context=code_context
                )
                
                all_advice.extend(advice_items)
                print(f"      → Extracted {len(advice_items)} advice items")
            
            except Exception as e:
                print(f"      ⚠️  Error analyzing forest: {e}")
        
        return all_advice
    
    def _analyze_single_paths(self, single_paths: List[Tuple]) -> List[AnalyzedAdvice]:
        """Analyze all single paths using Claude AI."""
        all_advice = []
        
        for i, (key, comments) in enumerate(single_paths, 1):
            pr_number, file_path = key
            comment = comments[0]
            
            if i % 10 == 0:
                print(f"   📍 Analyzing single paths: {i}/{len(single_paths)}")
            
            code_context = comment.get('code_snippet', '')
            
            try:
                advice_item = self.analyzer.analyze_single_path(
                    pr_number=pr_number,
                    file_path=file_path,
                    comment=comment,
                    code_context=code_context
                )
                
                if advice_item:
                    all_advice.append(advice_item)
            
            except Exception as e:
                if i % 10 == 0:
                    print(f"      ⚠️  Error analyzing path: {e}")
        
        print(f"   📍 Completed all {len(single_paths)} single paths")
        return all_advice
    
    def _save_advice_json(self, advice_items: List[AnalyzedAdvice]):
        """Save advice items to JSON for inspection."""
        output_file = self.data_dir / "automated_advice.json"
        
        with open(output_file, 'w') as f:
            json.dump(
                [asdict(item) for item in advice_items],
                f,
                indent=2
            )
        
        print(f"   💾 Saved JSON to: {output_file}")
    
    def _generate_html(self, advice_items: List[AnalyzedAdvice], output_path: str):
        """Generate beautiful HTML checklist from advice items."""
        # Group by category
        by_category = defaultdict(list)
        for item in advice_items:
            by_category[item.category].append(item)
        
        # Sort categories by item count
        categories = sorted(by_category.items(), key=lambda x: -len(x[1]))
        
        # Generate HTML
        html = self._build_html_template(advice_items, categories)
        
        with open(output_path, 'w') as f:
            f.write(html)
    
    def _build_html_template(self, advice_items: List[AnalyzedAdvice], categories: List[Tuple]) -> str:
        """Build complete HTML template."""
        total_items = len(advice_items)
        total_prs = len(set(pr for item in advice_items for pr in item.source_prs))
        
        # Build category sections
        category_html = ""
        for category, items in categories:
            category_html += self._build_category_section(category, items)
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Automated Pre-Commit Checklist - {self.username}</title>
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
        h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .stats {{
            margin-top: 20px;
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .content {{
            padding: 40px;
        }}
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
        .category-title {{
            font-size: 1.5em;
            font-weight: 600;
            color: #1e3c72;
        }}
        .category-count {{
            background: #1e3c72;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 600;
        }}
        .items-list {{
            padding: 20px;
            background: #fafafa;
        }}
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
        .confidence-high {{ background: #ffebee; color: #c62828; }}
        .confidence-medium {{ background: #fff8e1; color: #f57c00; }}
        .confidence-low {{ background: #e8f5e9; color: #2e7d32; }}
        .advice-details {{
            display: none;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e0e0e0;
        }}
        .advice-details.active {{
            display: block;
        }}
        .detail-section {{
            margin-bottom: 12px;
        }}
        .detail-label {{
            font-weight: 600;
            color: #666;
            margin-bottom: 5px;
        }}
        .detail-content {{
            color: #333;
            line-height: 1.6;
        }}
        code {{
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
        pre {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 6px;
            overflow-x: auto;
            margin: 10px 0;
        }}
        .source-info {{
            margin-top: 10px;
            padding: 10px;
            background: #f0f4ff;
            border-radius: 4px;
            font-size: 0.9em;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 Automated Pre-Commit Checklist</h1>
            <div class="stats">
                <strong>{total_items}</strong> High-Quality Advice Items<br>
                Extracted from <strong>{total_prs}</strong> PRs using Claude AI<br>
                <em>Generated automatically - No manual curation</em>
            </div>
        </header>
        
        <div class="content">
            {category_html}
        </div>
    </div>
    
    <script>
        // Toggle category visibility
        document.querySelectorAll('.category-header').forEach(header => {{
            header.addEventListener('click', () => {{
                const itemsList = header.nextElementSibling;
                itemsList.style.display = itemsList.style.display === 'none' ? 'block' : 'none';
            }});
        }});
        
        // Toggle advice details
        document.querySelectorAll('.advice-item').forEach(item => {{
            item.addEventListener('click', () => {{
                const details = item.querySelector('.advice-details');
                details.classList.toggle('active');
            }});
        }});
    </script>
</body>
</html>"""
    
    def _build_category_section(self, category: str, items: List[AnalyzedAdvice]) -> str:
        """Build HTML for a single category."""
        items_html = ""
        
        for item in items:
            confidence_class = f"confidence-{item.confidence.lower()}"
            
            # Build details HTML
            details_html = f"""
                <div class="detail-section">
                    <div class="detail-label">WHAT:</div>
                    <div class="detail-content">{item.what}</div>
                </div>
                <div class="detail-section">
                    <div class="detail-label">WHERE:</div>
                    <div class="detail-content">{item.where}</div>
                </div>
                <div class="detail-section">
                    <div class="detail-label">WHY:</div>
                    <div class="detail-content">{item.why}</div>
                </div>
                <div class="detail-section">
                    <div class="detail-label">HOW:</div>
                    <div class="detail-content">{item.how}</div>
                </div>
            """
            
            if item.code_example:
                details_html += f"""
                <div class="detail-section">
                    <div class="detail-label">CODE EXAMPLE:</div>
                    <pre><code>{item.code_example}</code></pre>
                </div>
                """
            
            # Add source info
            pr_list = ", ".join([f"#{pr}" for pr in sorted(item.source_prs)])
            source_html = f"""
                <div class="source-info">
                    📍 Found in: {pr_list} 
                    {f'({item.occurrence_count} occurrences)' if item.occurrence_count > 1 else ''}
                </div>
            """
            
            items_html += f"""
            <div class="advice-item">
                <div class="advice-header">
                    <div class="advice-title">{item.title}</div>
                    <span class="confidence {confidence_class}">{item.confidence}</span>
                </div>
                <div class="advice-details">
                    {details_html}
                    {source_html}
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
