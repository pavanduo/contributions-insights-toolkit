"""Orchestrator - Dependency Injection Pattern"""
from pathlib import Path
from typing import Optional, List, Dict, Any
from src.services.dependency_factory import DependencyFactory
from src.domain.models.fetch_options import FetchOptions
from src.domain.models.orchestrator_config import OrchestratorConfig
from src.domain.models.jira_credentials import JiraCredentials

class Orchestrator:
    """Orchestrates workflow with injected dependencies."""
    
    def __init__(self, config: OrchestratorConfig):
        """Initialize with config. Uncle Bob: 9 params → 1 object."""
        self.repo = config.repo
        self.data_dir = Path(config.data_dir)
        self.output_dir = Path(config.output_dir)
        self._init_data_manager(config.data_dir)
        self._init_all_generators(config)
    
    def _init_data_manager(self, data_dir: str) -> None:
        """Initialize data manager."""
        from src.storage.user_data_manager import UserDataManager
        self.data_manager = UserDataManager(data_dir)
    
    def _init_all_generators(self, config: OrchestratorConfig) -> None:
        """Initialize generators from config. Uncle Bob: config object."""
        factory = DependencyFactory()
        self._init_core_generators(factory, config.fetcher, config.analyzer)
        self._init_output_generators(factory, config)
    
    def _init_core_generators(self, factory: Any, fetcher: Any, analyzer: Any) -> None:
        """Initialize core generators (fetcher, analyzer)."""
        self.fetcher = fetcher or factory.create_fetcher(self.repo)
        self.analyzer = analyzer or factory.create_analyzer()
    
    def _init_output_generators(self, factory: DependencyFactory, config: OrchestratorConfig) -> None:
        """Initialize output generators. Uncle Bob: config object."""
        self.pr_gen = config.pr_gen or factory.create_pr_generator(self.repo)
        self.review_gen = config.review_gen or factory.create_review_generator()
        self.comparison_gen = config.comparison_gen or factory.create_comparison_generator(config.data_dir)
        self.home_gen = config.home_gen or factory.create_home_generator(config.output_dir)
    
    def run_pr_analysis(self, username: str, options: FetchOptions = None) -> None:
        """Run PR analysis workflow. Uncle Bob: options object groups fetch params."""
        print(f"\n{'='*60}\nAnalyzing PRs for {username}...\n{'='*60}")
        prs, all_comments = self._fetch_and_save(username, options)
        return self.analyzer.analyze(all_comments)
    
    def _fetch_and_save(self, username: str, options: FetchOptions) -> tuple:
        """Fetch PRs/comments and save data."""
        prs = self.fetcher.fetch_user_prs(username, options)
        all_comments = self.fetcher.fetch_all_comments(prs)
        self.data_manager.save_prs(username, prs)
        self.data_manager.save_comments(username, all_comments)
        return prs, all_comments
    
    def run_jira_analysis(self, credentials: JiraCredentials) -> List[Dict]:
        """Run Jira analysis. Uncle Bob: credentials object reduces 4 params to 1."""
        print(f"\n{'='*60}\nFetching Jira tickets for {credentials.username}...\n{'='*60}")
        jira_fetcher = DependencyFactory.create_jira_fetcher(credentials.email, credentials.api_token, credentials.base_url)
        tickets = jira_fetcher.fetch_tickets(credentials.username)
        self.data_manager.save_jira_tickets(credentials.username, tickets)
        return tickets
    
    def generate_pr_breakdown(self, username: str) -> None:
        """Generate PR breakdown dashboard."""
        raw_comments = self.data_manager.load_raw_comments(username)
        analyzed_data = self.data_manager.load_analyzed_comments(username)
        pr_list = self._load_pr_list(username)
        request = self._create_breakdown_request(username, raw_comments, analyzed_data, pr_list)
        self.pr_gen.generate_breakdown(request)
    
    def _load_pr_list(self, username: str) -> Optional[List]:
        """Load PR list if available."""
        try:
            pr_list_path = self.data_dir / username / "pr_list.json"
            from src.storage.json_handler import JSONHandler
            return JSONHandler().read(pr_list_path) if pr_list_path.exists() else None
        except:
            return None
    
    def _create_breakdown_request(self, username: str, raw_comments: List, analyzed_data: Dict, pr_list: Optional[List]):
        """Create breakdown request object."""
        from src.domain.models.breakdown_request import BreakdownRequest
        output_path = str(self.output_dir / username / "pr_breakdown.html")
        return BreakdownRequest(username, raw_comments, analyzed_data, output_path, pr_list)
    
    def generate_code_review_analysis(self, username: str) -> None:
        """Generate code review analysis."""
        analyzed_data = self.data_manager.load_analyzed_comments(username)
        cleaned_comments = analyzed_data.get('cleaned_comments', [])
        output_dir = str(self.output_dir / 'analysis')
        self.review_gen.generate_analysis(username, cleaned_comments, output_dir)
    
    def generate_pr_comparison(self, usernames: list) -> None:
        """Generate PR comparison dashboard."""
        self.comparison_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_jira_comparison(self, usernames: list) -> None:
        """Generate Jira comparison dashboard."""
        jira_gen = DependencyFactory.create_jira_comparison_generator(str(self.data_dir))
        jira_gen.generate_comparison(usernames, str(self.output_dir))
    
    def generate_multi_engineer_ranking(self, usernames: list, role_groups: dict) -> None:
        """Generate multi-engineer ranking."""
        ranking_gen = DependencyFactory.create_multi_engineer_generator(str(self.data_dir))
        ranking_gen.generate_comparison(usernames, role_groups, str(self.output_dir))
    
    def generate_home_page(self, primary_user: str) -> None:
        """Generate home page."""
        self.home_gen.generate(primary_user)
    
    def generate_checklist(self, username: str) -> str:
        """
        Generate pre-commit checklist using NEW Cursor-native workflow.
        
        This method guides users through the new high-quality AI-powered workflow
        instead of the old pattern-matching approach.
        """
        
        print(f"\n{'='*80}\n📋 GENERATING PRE-COMMIT CHECKLIST FOR {username}\n{'='*80}")
        print("\n🎯 NEW WORKFLOW: High-Quality AI Analysis with Claude in Cursor")
        print("=" * 80)
        
        # Check if data exists
        data_path = self.data_dir / username
        if not data_path.exists():
            print(f"\n❌ No data found for {username}")
            print(f"\n💡 First run: python fetch_fresh_data.py {username}")
            return ""
        
        print(f"\n📊 Step 1/3: Ensuring 100% code coverage...")
        print(f"   Run: python prepare_comments_100_percent_real_code.py")
        
        print(f"\n📝 Step 2/3: Formatting for Claude analysis...")
        print(f"   Run: python claude_deep_analysis.py")
        
        print(f"\n🤖 Step 3/3: AI Analysis with Claude in Cursor")
        print(f"   Open Cursor Chat and say:")
        print(f"   'Please read output/{username}/items_for_claude_analysis.txt")
        print(f"    and analyze all forests/paths. Extract high-quality advice")
        print(f"    with WHAT/WHERE/WHY/HOW and code into generate_final_checklist_html.py'")
        
        print(f"\n📄 Step 4/5: Generate HTML (for viewing)")
        print(f"   Run: python generate_final_checklist_html.py")
        
        print(f"\n📝 Step 5/5: Generate Markdown (for pre-commit hook)")
        print(f"   Run: python generate_markdown_checklist.py {username}")
        
        print(f"\n🪝 Step 6/5: Install pre-commit hook (optional)")
        print(f"   Run: TARGET_REPO=/path/to/duolingo-android USERNAME={username} ./scripts/install_private_hook.sh")
        print(f"   Or: toolkit checklist {username} --auto-install")
        
        output_path = self.output_dir / username / 'claude_deep_analysis_checklist.html'
        
        print(f"\n{'='*80}")
        print(f"📚 Full guide: docs/guides/team_workflow.md")
        print(f"🚀 Quick start: TEAM_QUICKSTART.md")
        print(f"{'='*80}\n")
        
        return str(output_path)
    
    def _generate_checklist_html(self, username: str, categorized: Dict, checklist_items: Dict[str, List[str]], total_comments: int) -> str:
        """Generate pre-commit checklist HTML from extracted advice."""
        from datetime import datetime
        
        # Sort categories by comment count
        sorted_categories = sorted(
            [(cat, len(comments), checklist_items.get(cat, []))
             for cat, comments in categorized.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        # Generic fallback for categories without extracted items
        generic_fallback = {
            'Testing & Test Coverage': [
                '✅ Have you added unit tests for new functionality?',
                '✅ Do tests cover edge cases and error scenarios?',
                '✅ Have you verified mocks are set up correctly?',
                '✅ Is test coverage adequate for this change?'
            ],
            'Naming Conventions': [
                '✅ Are variable and function names descriptive?',
                '✅ Do names follow Kotlin/Android conventions?',
                '✅ Are magic numbers replaced with named constants?',
                '✅ Are abbreviations avoided unless commonly understood?'
            ],
            'Code Documentation': [
                '✅ Have you added KDoc for public APIs?',
                '✅ Are complex logic blocks commented?',
                '✅ Have you updated documentation for changed behavior?',
                '✅ Are @param and @return tags present where needed?'
            ],
            'RxJava & Coroutines': [
                '✅ Are Observables/Flowables properly disposed?',
                '✅ Is back pressure handled correctly?',
                '✅ Are operators used correctly (distinctUntilChanged, defer, etc.)?',
                '✅ Are coroutine scopes appropriate (viewModelScope, lifecycleScope)?'
            ],
            'Experiments & A/B Testing': [
                '✅ Are experiment treatments properly logged?',
                '✅ Have you verified treatment/control groups?',
                '✅ Is getExperiment/getTreatment used correctly?',
                '✅ Are feature flags properly configured?'
            ],
            'Code Quality & Refactoring': [
                '✅ Have you removed duplicate code?',
                '✅ Can this be simplified or refactored?',
                '✅ Are methods under 15 lines (SLAP principle)?',
                '✅ Have you extracted complex logic into separate methods?'
            ],
            'Architecture & Design Patterns': [
                '✅ Does this follow MVVM/Clean Architecture?',
                '✅ Are dependencies properly injected?',
                '✅ Have you avoided constructor side-effects?',
                '✅ Is separation of concerns maintained?'
            ],
            'Null Safety & Error Handling': [
                '✅ Have you handled nullable types properly?',
                '✅ Are null checks in place where needed?',
                '✅ Have you avoided !! (non-null assertion)?',
                '✅ Are exceptions handled appropriately?'
            ],
            'Performance & Optimization': [
                '✅ Have you checked for memory leaks?',
                '✅ Are resources properly released/disposed?',
                '✅ Is caching used where appropriate?',
                '✅ Have you avoided unnecessary allocations?'
            ],
            'Thread Safety & Concurrency': [
                '✅ Are shared mutable states protected?',
                '✅ Have you avoided race conditions?',
                '✅ Are atomic operations used where needed?',
                '✅ Is work properly dispatched to background threads?'
            ],
            'UI/UX & Jetpack Compose': [
                '✅ Does the UI match design specs?',
                '✅ Are Compose recompositions optimized?',
                '✅ Have you tested different screen sizes?',
                '✅ Are animations smooth and appropriate?'
            ],
            'Resource Management': [
                '✅ Are string resources used instead of hardcoded strings?',
                '✅ Are colors/dimensions defined in resources?',
                '✅ Have you cleaned up unused resources?',
                '✅ Are resources properly released in lifecycle methods?'
            ],
            'Security & Permissions': [
                '✅ Are API keys and secrets not hardcoded?',
                '✅ Are permissions properly requested and checked?',
                '✅ Is sensitive data encrypted?',
                '✅ Have you followed security best practices?'
            ],
            'Code Style & Formatting': [
                '✅ Does code follow Kotlin style guide?',
                '✅ Have you run ktlint/detekt?',
                '✅ Are imports organized?',
                '✅ Is indentation consistent?'
            ],
            'Logical Correctness': [
                '✅ Have you tested edge cases?',
                '✅ Is the logic correct and bug-free?',
                '✅ Have you handled boundary conditions?',
                '✅ Does it work as expected in all scenarios?'
            ],
            'Dependency Management': [
                '✅ Are dependencies up to date?',
                '✅ Have you avoided dependency conflicts?',
                '✅ Are transitive dependencies checked?',
                '✅ Is the dependency version appropriate?'
            ]
        }
        
        # Build checklist HTML for top categories
        checklist_html = ""
        priority_count = 0
        
        for category, comment_count, items in sorted_categories:
            if comment_count < 2:  # Skip categories with <2 comments
                continue
            
            pct = (comment_count / total_comments * 100) if total_comments > 0 else 0
            
            # Determine priority
            priority_count += 1
            if priority_count <= 3:
                priority_class = 'high-priority'
                priority_label = '🔴 HIGH PRIORITY'
            elif priority_count <= 8:
                priority_class = 'medium-priority'
                priority_label = '🟡 MEDIUM PRIORITY'
            else:
                priority_class = 'low-priority'
                priority_label = '🟢 LOW PRIORITY'
            
            # Use extracted items or fallback
            if not items:
                items = generic_fallback.get(category, [f'❌ Review code for {category.lower()}'])
            
            items_html = ''.join([f'<div class="checklist-item"><label><input type="checkbox">{item}</label></div>' for item in items])
            
            checklist_html += f"""
                <div class="checklist-section {priority_class}">
                    <div class="section-header">
                        <div>
                            <h3>{category}</h3>
                            <span class="priority-label">{priority_label}</span>
                        </div>
                        <span class="feedback-badge">{comment_count} past mistakes ({pct:.1f}%)</span>
                    </div>
                    <div class="checklist-items">
                        {items_html}
                    </div>
                </div>
            """
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pre-Commit Checklist - {username}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; padding: 20px; }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 12px; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header h1 {{ font-size: 1.8em; margin-bottom: 10px; }}
        .header .subtitle {{ font-size: 0.95em; opacity: 0.9; line-height: 1.6; }}
        .intro {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 20px; margin-bottom: 30px; border-radius: 8px; }}
        .intro strong {{ color: #856404; }}
        .checklist-section {{ background: white; border-radius: 12px; padding: 25px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
        .checklist-section.high-priority {{ border-left: 5px solid #f44336; background: #fff5f5; }}
        .checklist-section.medium-priority {{ border-left: 5px solid #ff9800; background: #fffbf0; }}
        .checklist-section.low-priority {{ border-left: 5px solid #4caf50; background: #f5fff5; }}
        .section-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; padding-bottom: 15px; border-bottom: 2px solid #f0f0f0; }}
        .section-header h3 {{ font-size: 1.15em; color: #333; margin-bottom: 5px; }}
        .priority-label {{ font-size: 0.75em; font-weight: 600; color: #666; }}
        .feedback-badge {{ background: #e3f2fd; color: #1976d2; padding: 4px 12px; border-radius: 20px; font-weight: 600; font-size: 0.85em; }}
        .checklist-items {{ display: flex; flex-direction: column; gap: 12px; }}
        .checklist-item {{ padding: 8px 0; }}
        .checklist-item label {{ display: flex; align-items: flex-start; cursor: pointer; }}
        .checklist-item input[type="checkbox"] {{ margin-right: 12px; margin-top: 3px; width: 18px; height: 18px; cursor: pointer; }}
        .checklist-item label:hover {{ color: #667eea; }}
        .footer {{ text-align: center; margin-top: 40px; padding: 20px; color: #666; font-size: 0.9em; background: white; border-radius: 12px; }}
        .print-btn {{ background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-size: 1em; cursor: pointer; margin: 20px auto; display: block; }}
        .print-btn:hover {{ background: #5568d3; }}
        @media print {{
            .print-btn {{ display: none; }}
            body {{ background: white; }}
            .checklist-section {{ page-break-inside: avoid; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Pre-Commit Checklist for @{username}</h1>
            <div class="subtitle">
                Personalized checklist based on your code review feedback history.<br>
                Check these items BEFORE committing to catch issues early!
            </div>
        </div>
        
        <div class="intro">
            <strong>💡 How to use this checklist:</strong><br>
            This checklist is generated from {total_comments} code review comments you've received.
            Categories are prioritized by how often you get feedback in each area.
            Review relevant sections before committing your changes to catch issues early!
        </div>
        
        {checklist_html}
        
        <button class="print-btn" onclick="window.print()">🖨️ Print Checklist</button>
        
        <div class="footer">
            Generated on {timestamp} | Based on {total_comments} code review comments<br>
            <small>💡 Tip: Print this or keep it open while coding!</small>
        </div>
    </div>
</body>
</html>"""    
    def _write_checklist_to_file(self, analyses: List, output_path) -> None:
        """Write 458 individual analyses to text file."""
        from collections import defaultdict
        
        # Group by technical concept for organization
        by_concept = defaultdict(list)
        for analysis in analyses:
            by_concept[analysis.technical_concept].append(analysis)
        
        # Sort concepts by count
        sorted_concepts = sorted(by_concept.items(), key=lambda x: -len(x[1]))
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("="*100 + "\n")
            f.write(f"PRE-COMMIT CHECKLIST - ITERATION 1\n")
            f.write(f"Total Advice Items: {len(analyses)}\n")
            f.write(f"Technical Concepts: {len(by_concept)}\n")
            f.write("="*100 + "\n\n")
            
            item_num = 1
            for concept, items in sorted_concepts:
                f.write(f"\n{'='*100}\n")
                f.write(f"📌 {concept.upper()} ({len(items)} items)\n")
                f.write(f"{'='*100}\n\n")
                
                for analysis in items:
                    f.write(f"{item_num}. ")
                    f.write(f"✅ {analysis.actionable_advice}\n")
                    f.write(f"   PR #{analysis.pr_number}: {analysis.pr_title[:70]}\n")
                    f.write(f"   📁 {analysis.file_path}\n")
                    f.write(f"   WHAT: {analysis.what}\n")
                    f.write(f"   WHERE: {analysis.where}\n")
                    f.write(f"   WHY: {analysis.why}\n")
                    f.write(f"   HOW: {analysis.how}\n")
                    f.write(f"   Confidence: {analysis.confidence}\n")
                    f.write(f"\n   Original Comment:\n")
                    # Indent the comment
                    for line in analysis.comment_text.split('\n'):
                        f.write(f"   {line}\n")
                    f.write(f"\n{'-'*100}\n\n")
                    item_num += 1
            
            f.write(f"\n{'='*100}\n")
            f.write(f"END OF CHECKLIST - {len(analyses)} items\n")
            f.write(f"{'='*100}\n")
    
    def _generate_deep_checklist_html(self, username: str, checklist_by_concept: Dict, total_comments: int) -> str:
        """Generate HTML from deep context checklist analyses."""
        from datetime import datetime
        
        # Sort by number of items (priority)
        sorted_concepts = sorted(checklist_by_concept.items(), key=lambda x: -len(x[1]))
        
        # Build checklist HTML
        checklist_html = ""
        priority_num = 0
        
        for concept, analyses in sorted_concepts:
            priority_num += 1
            
            # Determine priority
            if priority_num <= 3:
                priority_class = 'high-priority'
                priority_label = '🔴 HIGH PRIORITY'
            elif priority_num <= 6:
                priority_class = 'medium-priority'
                priority_label = '🟡 MEDIUM PRIORITY'
            else:
                priority_class = 'low-priority'
                priority_label = '🟢 LOW PRIORITY'
            
            # Deduplicate advice
            advice_map = {}
            for analysis in analyses:
                advice = analysis.actionable_advice
                if advice not in advice_map:
                    advice_map[advice] = []
                advice_map[advice].append(analysis)
            
            # Build items HTML
            items_html = ""
            for advice, examples in advice_map.items():
                # Aggregate context from all examples
                example = examples[0]  # Use first as template
                
                # Collect all unique WHY reasons
                why_reasons = []
                for ex in examples:
                    if ex.why and ex.why not in why_reasons:
                        why_reasons.append(ex.why)
                
                context_parts = []
                if example.what:
                    context_parts.append(f"<strong>What:</strong> {example.what}")
                if example.where:
                    context_parts.append(f"<strong>Where:</strong> {example.where}")
                
                # Show aggregated WHY reasons
                if why_reasons:
                    if len(why_reasons) == 1:
                        context_parts.append(f"<strong>Why:</strong> {why_reasons[0]}")
                    else:
                        # Multiple reasons - show top 3
                        why_counts = {}
                        for ex in examples:
                            if ex.why:
                                why_counts[ex.why] = why_counts.get(ex.why, 0) + 1
                        
                        top_reasons = sorted(why_counts.items(), key=lambda x: -x[1])[:3]
                        why_text = "; ".join([f"{why}" for why, _ in top_reasons])
                        context_parts.append(f"<strong>Why:</strong> {why_text}")
                
                context_html = "<br>".join(context_parts) if context_parts else ""
                
                frequency = f"{len(examples)} occurrence{'s' if len(examples) > 1 else ''}"
                
                items_html += f"""
                    <div class="checklist-item">
                        <label>
                            <input type="checkbox">
                            <span class="advice-text">{advice}</span>
                        </label>
                        {f'<div class="context-info">{context_html}</div>' if context_html else ''}
                        <div class="frequency-info">{frequency} in {len(set(a.pr_number for a in examples))} PR{'s' if len(set(a.pr_number for a in examples)) > 1 else ''}</div>
                    </div>
                """
            
            checklist_html += f"""
                <div class="checklist-section {priority_class}">
                    <div class="section-header">
                        <div>
                            <h3>{concept.replace('_', ' ').title()}</h3>
                            <span class="priority-label">{priority_label}</span>
                        </div>
                        <span class="feedback-badge">{len(analyses)} past mistakes</span>
                    </div>
                    <div class="checklist-items">
                        {items_html}
                    </div>
                </div>
            """
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pre-Commit Checklist - {username}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; padding: 20px; }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 12px; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header h1 {{ font-size: 1.8em; margin-bottom: 10px; }}
        .header .subtitle {{ font-size: 0.95em; opacity: 0.9; line-height: 1.6; }}
        .intro {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 20px; margin-bottom: 30px; border-radius: 8px; }}
        .intro strong {{ color: #856404; }}
        .checklist-section {{ background: white; border-radius: 12px; padding: 25px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
        .checklist-section.high-priority {{ border-left: 5px solid #f44336; background: #fff5f5; }}
        .checklist-section.medium-priority {{ border-left: 5px solid #ff9800; background: #fffbf0; }}
        .checklist-section.low-priority {{ border-left: 5px solid #4caf50; background: #f5fff5; }}
        .section-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; padding-bottom: 15px; border-bottom: 2px solid #f0f0f0; }}
        .section-header h3 {{ font-size: 1.15em; color: #333; margin-bottom: 5px; }}
        .priority-label {{ font-size: 0.75em; font-weight: 600; color: #666; }}
        .feedback-badge {{ background: #e3f2fd; color: #1976d2; padding: 4px 12px; border-radius: 20px; font-weight: 600; font-size: 0.85em; }}
        .checklist-items {{ display: flex; flex-direction: column; gap: 15px; }}
        .checklist-item {{ padding: 12px; background: #fafafa; border-radius: 8px; }}
        .checklist-item label {{ display: flex; align-items: flex-start; cursor: pointer; }}
        .checklist-item input[type="checkbox"] {{ margin-right: 12px; margin-top: 3px; width: 18px; height: 18px; cursor: pointer; }}
        .advice-text {{ flex: 1; line-height: 1.5; }}
        .checklist-item label:hover .advice-text {{ color: #667eea; }}
        .context-info {{ margin: 8px 0 8px 30px; font-size: 0.85em; color: #666; line-height: 1.6; }}
        .frequency-info {{ margin: 5px 0 0 30px; font-size: 0.8em; color: #999; }}
        .footer {{ text-align: center; margin-top: 40px; padding: 20px; color: #666; font-size: 0.9em; background: white; border-radius: 12px; }}
        .print-btn {{ background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-size: 1em; cursor: pointer; margin: 20px auto; display: block; }}
        .print-btn:hover {{ background: #5568d3; }}
        @media print {{
            .print-btn {{ display: none; }}
            body {{ background: white; }}
            .checklist-section {{ page-break-inside: avoid; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Pre-Commit Checklist for @{username}</h1>
            <div class="subtitle">
                Personalized checklist based on your code review feedback history.<br>
                Each item includes deep context: WHAT, WHERE, WHY from actual reviews!
            </div>
        </div>
        
        <div class="intro">
            <strong>💡 How to use this checklist:</strong><br>
            This checklist is generated from {total_comments} code review comments using deep context analysis.
            Items are prioritized by frequency. Check these BEFORE committing to catch issues early!
        </div>
        
        {checklist_html}
        
        <button class="print-btn" onclick="window.print()">🖨️ Print Checklist</button>
        
        <div class="footer">
            Generated on {timestamp} | Based on {total_comments} code review comments<br>
            <small>🧠 Deep Context Analysis: Each item includes WHAT, WHERE, WHY</small>
        </div>
    </div>
</body>
</html>"""