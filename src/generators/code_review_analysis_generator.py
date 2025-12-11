"""
Code Review Analysis Generator for contributions-insights-toolkit.
Generates comprehensive categorized code review analysis from all PR comments.
"""

from datetime import datetime
from collections import defaultdict
from pathlib import Path
from typing import Dict, List
import re


class CodeReviewAnalysisGenerator:
    """Generates comprehensive code review analysis from all comments."""
    
    # Category definitions with strong and weak indicators
    CATEGORY_DEFINITIONS = {
        'RxJava & Reactive Patterns': {
            'strong': [
                r'\b(observable|flowable|single|completable|maybe)\b',
                r'\b(subscribe|disposable|dispose|subscription)\b',
                r'\b(switchmap|flatmap|map|filter|combinelatest)\b',
                r'\brxjava\b',
                r'\breactive\s+stream'
            ],
            'weak': [r'\basync\b', r'\bstream\b', r'\bemit\b'],
            'description': 'RxJava/reactive programming patterns, observables, subscriptions'
        },
        'Coroutines & Flow': {
            'strong': [
                r'\bcoroutine',
                r'\bsuspend\s+fun',
                r'\bflow\b.*\bcollect',
                r'\blaunch\b.*\bscope',
                r'\bwithcontext',
                r'\bviewmodelscope',
                r'\blifecyclescope'
            ],
            'weak': [r'\basync', r'\bawait'],
            'description': 'Kotlin coroutines, Flow, suspend functions, scopes'
        },
        'Experiments & A/B Testing': {
            'strong': [
                r'\bexperiment',
                r'\b(treatment|control|variant)',
                r'\bgettreatment',
                r'\bcondition\s+and\s+treat',
                r'\bab\s+test',
                r'\bfeature\s+flag'
            ],
            'weak': [r'\btest\s+group', r'\benable.*feature'],
            'description': 'Experiment setup, treatment/control groups, feature flags'
        },
        'Naming & Code Clarity': {
            'strong': [
                r'\b(rename|renaming|name|naming)\b',
                r'\bshould\s+be\s+(called|named)',
                r'\b(confusing|unclear|misleading)\s+(name|variable|function)',
                r'\bbetter\s+name',
                r'\bmore\s+(descriptive|clear|explicit)'
            ],
            'weak': [r'\bclarify', r'\bwhat\s+is\s+this'],
            'description': 'Variable/function/class naming, code readability'
        },
        'Architecture & Code Structure': {
            'strong': [
                r'\b(refactor|refactoring)\b',
                r'\b(extract|move|separate)\s+(to|into|from)',
                r'\barchitecture',
                r'\bdesign\s+pattern',
                r'\bseparation\s+of\s+concerns',
                r'\b(viewmodel|repository|usecase)\s+pattern'
            ],
            'weak': [r'\borganize', r'\bstructure', r'\bmodularize'],
            'description': 'Code architecture, design patterns, refactoring'
        },
        'Logic & Correctness': {
            'strong': [
                r'\b(bug|incorrect|wrong|error|issue)\b',
                r'\bshould\s+(not\s+)?be\b',
                r'\b(edge\s+case|corner\s+case)',
                r'\b(npe|nullpointerexception|crash|fail)',
                r'\bmissing\s+(check|validation|handling)'
            ],
            'weak': [r'\bproblem', r'\bwhy\s+(is|are|do|does)'],
            'description': 'Bugs, logical errors, edge cases, crash fixes'
        },
        'Testing Strategy': {
            'strong': [
                r'\bunit\s+test',
                r'\btest\s+(case|coverage|strategy)',
                r'\b(mock|mockk|verify|assert)',
                r'\b@test\b',
                r'\bintegration\s+test'
            ],
            'weak': [r'\btest\b', r'\bverify'],
            'description': 'Unit tests, test coverage, mocking, assertions'
        },
        'Documentation & Comments': {
            'strong': [
                r'\b(kdoc|javadoc|documentation)\b',
                r'\badd\s+(comment|doc)',
                r'\b@(param|return|throws|see)',
                r'\bexplain\s+(this|why|what)',
                r'\bcomment\s+should'
            ],
            'weak': [r'\bdocument', r'\bdescribe'],
            'description': 'Code documentation, KDoc/JavaDoc, inline comments'
        },
        'Performance & Optimization': {
            'strong': [
                r'\b(performance|optimize|optimization)\b',
                r'\bmemory\s+(leak|usage|allocation)',
                r'\bslow|inefficient',
                r'\bcache|caching',
                r'\blazy\s+(init|load)'
            ],
            'weak': [r'\bfaster', r'\befficient'],
            'description': 'Performance issues, memory leaks, optimization'
        },
        'Android & Lifecycle': {
            'strong': [
                r'\b(activity|fragment)\s+(lifecycle|state)',
                r'\b(oncreate|onstart|onresume|onpause|onstop|ondestroy)\b',
                r'\blifecycle\s+(owner|observer)',
                r'\bcontext\s+(leak|reference)',
                r'\bconfiguration\s+change'
            ],
            'weak': [r'\bactivity\b', r'\bfragment\b', r'\bcontext\b'],
            'description': 'Android lifecycle, Activity/Fragment management'
        },
        'Jetpack Compose': {
            'strong': [
                r'\b@composable\b',
                r'\bremember\s*\{',
                r'\bcompose\s+(state|effect)',
                r'\blaunchedeffect',
                r'\bderivedstateof',
                r'\brecomposition'
            ],
            'weak': [r'\bcompose\b', r'\bmodifier\b'],
            'description': 'Jetpack Compose UI, composables, state management'
        },
        'Kotlin Idioms': {
            'strong': [
                r'\bidiomatic\s+kotlin',
                r'\b(let|apply|also|run|with)\s*\{',
                r'\bdata\s+class',
                r'\bsealed\s+class',
                r'\bwhen\s+expression',
                r'\bextension\s+function'
            ],
            'weak': [r'\bkotlin', r'\bscope\s+function'],
            'description': 'Kotlin-specific patterns, scope functions'
        },
        'Code Style & Formatting': {
            'strong': [
                r'\blint\s+(error|warning)',
                r'\bcode\s+style',
                r'\bformat|formatting',
                r'\bindentation',
                r'\bunused\s+(import|variable|parameter)',
                r'\bdeprecated'
            ],
            'weak': [r'\bstyle', r'\bspacing'],
            'description': 'Lint issues, code formatting, unused code'
        },
        'Null Safety': {
            'strong': [
                r'\bnull\s+(safety|check|handling)',
                r'\bnullable\s+type',
                r'\belvis\s+operator',
                r'\bsafe\s+call',
                r'\bnon-null',
                r'!!\.', 
                r'\?\.'
            ],
            'weak': [r'\bnull\b', r'\bnullable'],
            'description': 'Null safety, nullable types, safe calls'
        },
        'Resource & Memory Management': {
            'strong': [
                r'\bresource\s+(leak|management)',
                r'\b(close|dispose|cleanup|release)\b.*\bresource',
                r'\bmemory\s+leak',
                r'\bfinalize'
            ],
            'weak': [r'\brelease', r'\bcleanup'],
            'description': 'Resource management, cleanup, memory leaks'
        },
        'UI/UX & Design': {
            'strong': [
                r'\buser\s+(experience|interface)',
                r'\blayout\s+(issue|problem)',
                r'\bdesign\s+(spec|requirement)',
                r'\banimation|transition',
                r'\bscreen\s+(flow|navigation)'
            ],
            'weak': [r'\bui\b', r'\bux\b', r'\bdesign\b'],
            'description': 'User interface, user experience, layouts'
        }
    }
    
    def __init__(self):
        """Initialize the generator."""
        pass
    
    @staticmethod
    def calculate_confidence_score(comment_body: str, category_def: Dict) -> tuple:
        """Calculate confidence score for a comment against a category."""
        body_lower = comment_body.lower()
        score = 0
        matched_patterns = []
        
        # Check strong indicators (weight: 15)
        for pattern in category_def['strong']:
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 15
                matched_patterns.append((pattern, 15, 'strong'))
        
        # Check weak indicators (weight: 3)
        for pattern in category_def['weak']:
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 3
                matched_patterns.append((pattern, 3, 'weak'))
        
        confidence = 'NONE'
        if score >= 15:
            confidence = 'HIGH'
        elif score >= 8:
            confidence = 'MEDIUM'
        elif score > 0:
            confidence = 'LOW'
            
        return score, confidence, matched_patterns
    
    def generate_analysis(
        self,
        username: str,
        cleaned_comments: List[Dict],
        output_dir: str
    ) -> str:
        """
        Generate comprehensive code review analysis from cleaned comments.
        
        This uses ALL comments (including self-comments, bots, etc.) because
        the goal is to learn from ALL feedback, not just measure PR quality.
        
        Args:
            username: GitHub username
            cleaned_comments: List of cleaned comments (includes self-comments, bots)
            output_dir: Directory to save HTML files
            
        Returns:
            Path to main index HTML file
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        print(f"\n📊 Categorizing {len(cleaned_comments)} comments...")
        print(f"   Note: Using cleaned comments (includes self-comments, bots) for learning")
        
        # Categorize all comments
        categorized = defaultdict(list)
        category_stats = defaultdict(lambda: {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
        
        for comment in cleaned_comments:
            body = comment.get('body') or comment.get('comment_body', '')
            
            if not body or len(body.strip()) < 10:
                continue
            
            # Calculate scores for all categories
            best_category = 'Needs Manual Review'
            best_score = 0
            best_confidence = 'NONE'
            best_patterns = []
            all_matches = []
            
            for category, definition in self.CATEGORY_DEFINITIONS.items():
                score, confidence, patterns = self.calculate_confidence_score(body, definition)
                
                if score > 0:
                    all_matches.append({
                        'category': category,
                        'score': score,
                        'confidence': confidence
                    })
                
                if score > best_score:
                    best_score = score
                    best_category = category
                    best_confidence = confidence
                    best_patterns = patterns
            
            # Sort alternate matches
            all_matches.sort(key=lambda x: x['score'], reverse=True)
            alternate_matches = all_matches[1:3] if len(all_matches) > 1 else []
            
            categorized[best_category].append({
                'comment': comment,
                'score': best_score,
                'confidence': best_confidence,
                'patterns': best_patterns,
                'alternates': alternate_matches
            })
            
            category_stats[best_category][best_confidence.lower()] += 1
        
        # Generate index page
        index_html = self._generate_index_page(
            username,
            categorized,
            category_stats,
            len(cleaned_comments)
        )
        
        index_file = output_path / f'{username}_code_review_analysis.html'
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(index_html)
        
        print(f"\n✅ Code review analysis generated:")
        print(f"   Main file: {index_file}")
        print(f"   Categories: {len(categorized)}")
        print(f"   Total comments: {len(cleaned_comments)}")
        
        return str(index_file)
    
    def _generate_index_page(
        self,
        username: str,
        categorized: Dict,
        category_stats: Dict,
        total_comments: int
    ) -> str:
        """Generate the main index HTML page with master-detail layout."""
        import json
        
        # Sort categories by count
        sorted_categories = sorted(
            categorized.items(),
            key=lambda x: len(x[1]),
            reverse=True
        )
        
        # Prepare categories data for JavaScript
        categories_js_data = []
        for category, items in sorted_categories:
            stats = category_stats[category]
            description = self.CATEGORY_DEFINITIONS.get(category, {}).get('description', 'No description')
            
            categories_js_data.append({
                'name': category,
                'count': len(items),
                'description': description,
                'stats': {
                    'high': stats['high'],
                    'medium': stats['medium'],
                    'low': stats['low']
                },
                'comments': items
            })
        
        categories_json = json.dumps(categories_js_data)
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"="width=device-width, initial-scale=1.0">
    <title>Code Review Analysis - {username}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a0e27;
            height: 100vh;
            overflow: hidden;
        }}
        
        .app-container {{
            height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }}
        
        .header h1 {{
            font-size: 1.5em;
            margin-bottom: 5px;
        }}
        
        .header .subtitle {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        
        .main-content {{
            flex: 1;
            display: flex;
            overflow: hidden;
            background: #f0f2f5;
        }}
        
        /* Master Panel (Left) */
        .master-panel {{
            width: 380px;
            background: white;
            border-right: 1px solid #e0e0e0;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }}
        
        .master-header {{
            padding: 15px 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .master-header h2 {{
            font-size: 1em;
            color: #333;
            margin-bottom: 8px;
        }}
        
        .stats-mini {{
            display: flex;
            gap: 15px;
            font-size: 0.85em;
            color: #666;
        }}
        
        .stats-mini span {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        
        .category-list {{
            flex: 1;
            overflow-y: auto;
        }}
        
        .category-item {{
            padding: 15px 20px;
            border-bottom: 1px solid #f0f0f0;
            cursor: pointer;
            transition: all 0.2s ease;
            background: white;
        }}
        
        .category-item:hover {{
            background: #f8f9fa;
        }}
        
        .category-item.active {{
            background: #e8f4f8;
            border-left: 4px solid #667eea;
        }}
        
        .category-item-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 5px;
        }}
        
        .category-name {{
            font-weight: 600;
            color: #333;
            font-size: 0.95em;
        }}
        
        .category-count {{
            background: #667eea;
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 600;
        }}
        
        .category-item.active .category-count {{
            background: #764ba2;
        }}
        
        .category-meta {{
            display: flex;
            gap: 8px;
            font-size: 0.75em;
        }}
        
        .conf-badge {{
            padding: 2px 6px;
            border-radius: 4px;
            font-weight: 500;
        }}
        
        .conf-high {{
            background: #e8f5e9;
            color: #2e7d32;
        }}
        
        .conf-medium {{
            background: #fff3e0;
            color: #ef6c00;
        }}
        
        .conf-low {{
            background: #f5f5f5;
            color: #666;
        }}
        
        /* Detail Panel (Right) */
        .detail-panel {{
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            background: #e8e8e8;
        }}
        
        .detail-header {{
            padding: 20px 30px;
            background: white;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .detail-header h2 {{
            font-size: 1.3em;
            color: #333;
            margin-bottom: 8px;
        }}
        
        .detail-header .description {{
            font-size: 0.9em;
            color: #666;
            line-height: 1.5;
        }}
        
        .detail-content {{
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }}
        
        .empty-state {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: #999;
        }}
        
        .empty-state-icon {{
            font-size: 4em;
            margin-bottom: 20px;
            opacity: 0.3;
        }}
        
        .empty-state-text {{
            font-size: 1.1em;
        }}
        
        .comment-card {{
            background: white;
            padding: 15px 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .comment-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        
        .comment-meta {{
            display: flex;
            gap: 10px;
            font-size: 0.85em;
            color: #666;
        }}
        
        .comment-author {{
            font-weight: 400;
            color: #999;
            font-size: 0.9em;
        }}
        
        .comment-pr {{
            color: #999;
        }}
        
        .comment-body {{
            line-height: 1.6;
            color: #333;
            margin-bottom: 10px;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        
        .comment-footer {{
            display: flex;
            gap: 8px;
            align-items: center;
        }}
        
        .github-link {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 4px 10px;
            background: #f6f8fa;
            border: 1px solid #d0d7de;
            border-radius: 6px;
            color: #24292f;
            text-decoration: none;
            font-size: 0.8em;
            transition: all 0.2s ease;
        }}
        
        .github-link:hover {{
            background: #667eea;
            color: white;
            border-color: #667eea;
        }}
        
        .alternate-matches {{
            font-size: 0.75em;
            color: #999;
            font-style: italic;
        }}
        
        /* Scrollbar styling */
        .category-list::-webkit-scrollbar,
        .detail-content::-webkit-scrollbar {{
            width: 8px;
        }}
        
        .category-list::-webkit-scrollbar-track,
        .detail-content::-webkit-scrollbar-track {{
            background: #f1f1f1;
        }}
        
        .category-list::-webkit-scrollbar-thumb,
        .detail-content::-webkit-scrollbar-thumb {{
            background: #c1c1c1;
            border-radius: 4px;
        }}
        
        .category-list::-webkit-scrollbar-thumb:hover,
        .detail-content::-webkit-scrollbar-thumb:hover {{
            background: #a8a8a8;
        }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <style>
        /* Markdown styling */
        .comment-body pre {{
            background: #f6f8fa;
            border: 1px solid #e1e4e8;
            border-radius: 6px;
            padding: 12px;
            overflow-x: auto;
            margin: 10px 0;
        }}
        
        .comment-body code {{
            background: #f6f8fa;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.9em;
            font-family: 'Monaco', 'Menlo', 'Courier New', monospace;
        }}
        
        .comment-body pre code {{
            background: transparent;
            padding: 0;
        }}
        
        .comment-body a {{
            color: #667eea;
            text-decoration: none;
        }}
        
        .comment-body a:hover {{
            text-decoration: underline;
        }}
        
        .comment-body ul, .comment-body ol {{
            margin: 10px 0;
            padding-left: 25px;
        }}
        
        .comment-body blockquote {{
            border-left: 4px solid #ddd;
            padding-left: 12px;
            margin: 10px 0;
            color: #666;
        }}
        
        .comment-body strong {{
            font-weight: 600;
        }}
        
        .comment-body em {{
            font-style: italic;
        }}
        
        .comment-score {{
            display: inline-flex;
            align-items: center;
            gap: 0px;
            font-size: 0.85em;
            margin-left: 8px;
            background: #f0f0f0;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 500;
            color: #333;
        }}
        
        .score-value {{
            font-weight: 600;
            color: #333;
            margin-left: 4px;
        }}
        
        .alternate-matches {{
            font-size: 0.8em;
            color: #666;
            margin-top: 8px;
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            align-items: center;
            font-style: normal;
        }}
        
        .alternate-label {{
            font-weight: 400;
            color: #888;
            font-style: normal;
        }}
        
        .alternate-badge {{
            display: inline-flex;
            align-items: center;
            gap: 4px;
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 0.85em;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        
        .alternate-badge:hover {{
            background: #e8f4f8;
            border-color: #667eea;
            transform: translateY(-1px);
            box-shadow: 0 2px 4px rgba(102, 126, 234, 0.2);
        }}
        
        .alternate-badge:active {{
            transform: translateY(0);
        }}
        
        .alternate-category {{
            font-weight: 500;
            color: #667eea;
        }}
        
        .alternate-score {{
            color: #999;
            font-size: 0.9em;
        }}
        
        .comment-pr a {{
            color: inherit;
            text-decoration: none;
            transition: all 0.2s ease;
        }}
        
        .comment-pr a:hover {{
            color: #667eea;
            text-decoration: underline;
        }}
        
        /* Image and video support in comments */
        .comment-body img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            margin: 10px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border: 1px solid #e0e0e0;
        }}
        
        .comment-body video {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            margin: 10px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border: 1px solid #e0e0e0;
        }}
        
        .comment-body p:has(img) {{
            margin: 10px 0;
        }}
        
        /* GitHub-style image links */
        .comment-body a img {{
            cursor: pointer;
        }}
        
        .comment-body a img:hover {{
            opacity: 0.9;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }}
    </style>
</head>
<body>
    <div class="app-container">
        <div class="header">
            <h1>📊 Code Review Analysis</h1>
            <p class="subtitle">@{username} | Comprehensive Review Feedback Analysis</p>
        </div>
        
        <div class="main-content">
            <!-- Master Panel -->
            <div class="master-panel">
                <div class="master-header">
                    <h2>Categories</h2>
                    <div class="stats-mini">
                        <span>📊 {total_comments} comments</span>
                        <span>🏷️ {len(categorized)} categories</span>
                    </div>
                </div>
                
                <div class="category-list" id="categoryList">
                    <!-- Categories will be inserted here -->
                </div>
            </div>
            
            <!-- Detail Panel -->
            <div class="detail-panel">
                <div class="detail-header" id="detailHeader">
                    <div class="empty-state">
                        <div class="empty-state-icon">💬</div>
                        <div class="empty-state-text">Select a category to view comments</div>
                    </div>
                </div>
                
                <div class="detail-content" id="detailContent">
                    <div class="empty-state">
                        <div class="empty-state-icon">📂</div>
                        <div class="empty-state-text">Click on a category from the left panel</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // Categories data
        const categoriesData = {categories_json};
        
        let currentCategory = null;
        
        // Render categories in master panel
        function renderCategories() {{
            const categoryList = document.getElementById('categoryList');
            categoryList.innerHTML = '';
            
            categoriesData.forEach((cat, index) => {{
                const item = document.createElement('div');
                item.className = 'category-item';
                item.onclick = () => selectCategory(cat.name, index);
                
                let confidenceBadges = '';
                if (cat.stats.high > 0) {{
                    confidenceBadges += `<span class="conf-badge conf-high">HIGH: ${{cat.stats.high}}</span>`;
                }}
                if (cat.stats.medium > 0) {{
                    confidenceBadges += `<span class="conf-badge conf-medium">MED: ${{cat.stats.medium}}</span>`;
                }}
                if (cat.stats.low > 0) {{
                    confidenceBadges += `<span class="conf-badge conf-low">LOW: ${{cat.stats.low}}</span>`;
                }}
                // NONE badges are hidden intentionally
                
                item.innerHTML = `
                    <div class="category-item-header">
                        <div class="category-name">${{cat.name}}</div>
                        <div class="category-count">${{cat.count}}</div>
                    </div>
                    <div class="category-meta">
                        ${{confidenceBadges}}
                    </div>
                `;
                
                categoryList.appendChild(item);
            }});
        }}
        
        // Select a category and show details
        function selectCategory(categoryName, index) {{
            currentCategory = categoryName;
            
            // Update active state
            const items = document.querySelectorAll('.category-item');
            items.forEach((item, i) => {{
                if (i === index) {{
                    item.classList.add('active');
                }} else {{
                    item.classList.remove('active');
                }}
            }});
            
            // Find category data
            const cat = categoriesData.find(c => c.name === categoryName);
            if (!cat) return;
            
            // Update detail header
            const detailHeader = document.getElementById('detailHeader');
            detailHeader.innerHTML = `
                <h2>${{cat.name}}</h2>
                <div class="description">${{cat.description}}</div>
            `;
            
            // Update detail content
            const detailContent = document.getElementById('detailContent');
            detailContent.innerHTML = '';
            
            cat.comments.forEach(commentData => {{
                const card = document.createElement('div');
                card.className = 'comment-card';
                
                const author = commentData.comment.author || commentData.comment.comment_author || 'Unknown';
                const prNum = commentData.comment.pr_number || 'N/A';
                const prUrl = prNum !== 'N/A' ? `https://github.com/duolingo/duolingo-android/pull/${{prNum}}` : '#';
                const url = commentData.comment.url || commentData.comment.comment_url || '#';
                const body = commentData.comment.body || commentData.comment.comment_body || '';
                
                let alternatesText = '';
                if (commentData.alternates && commentData.alternates.length > 0) {{
                    const altBadges = commentData.alternates.map(a => 
                        `<span class="alternate-badge" onclick="navigateToCategory('${{a.category}}')">
                            <span class="alternate-category">${{a.category}}</span>
                            <span class="alternate-score">${{a.score}}</span>
                        </span>`
                    ).join('');
                    alternatesText = `<div class="alternate-matches">
                        <span class="alternate-label">Also matches:</span>
                        ${{altBadges}}
                    </div>`;
                }}
                
                card.innerHTML = `
                    <div class="comment-header">
                        <div class="comment-meta">
                            <span class="comment-author">@${{author}}</span>
                            <span class="comment-pr"><a href="${{prUrl}}" target="_blank" onclick="event.stopPropagation()">PR #${{prNum}}</a></span>
                        </div>
                        <div class="comment-badges">
                            ${{commentData.confidence !== "NONE" ? `<span class="conf-badge conf-${{commentData.confidence.toLowerCase()}}">${{commentData.confidence}}</span>` : ""}}
                            <span class="comment-score">Score: <span class="score-value">${{commentData.score}}</span></span>
                        </div>
                    </div>
                    <div class="comment-body">${{parseMarkdown(body)}}</div>
                    <div class="comment-footer">
                        <a href="${{url}}" target="_blank" class="github-link">
                            🔗 View on GitHub
                        </a>
                        ${{alternatesText}}
                    </div>
                `;
                
                detailContent.appendChild(card);
            }});
        }}
        
        function parseMarkdown(text) {{
            if (!text) return '';
            
            // Configure marked for GitHub-flavored markdown
            marked.setOptions({{
                breaks: true,
                gfm: true,
                headerIds: false,
                mangle: false,
                sanitize: false  // Allow images and HTML
            }});
            
            try {{
                return marked.parse(text);
            }} catch (e) {{
                console.error('Markdown parsing error:', e);
                // Fallback to escaped HTML if markdown parsing fails
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }}
        }}
        
        // Navigate to a category by name (from alternate matches)
        function navigateToCategory(categoryName) {{
            const index = categoriesData.findIndex(cat => cat.name === categoryName);
            if (index !== -1) {{
                // Select the category
                selectCategory(categoryName, index);
                
                // Scroll to it in the master panel
                const categoryList = document.getElementById('categoryList');
                const categoryItems = categoryList.querySelectorAll('.category-item');
                if (categoryItems[index]) {{
                    categoryItems[index].scrollIntoView({{ 
                        behavior: 'smooth', 
                        block: 'center' 
                    }});
                }}
                
                // Scroll detail panel to top
                const detailContent = document.getElementById('detailContent');
                detailContent.scrollTo({{ top: 0, behavior: 'smooth' }});
            }}
        }}
        
        // Initialize
        renderCategories();
        
        // Auto-select first category
        if (categoriesData.length > 0) {{
            selectCategory(categoriesData[0].name, 0);
        }}
    </script>
</body>
</html>

"""
        
        return html

