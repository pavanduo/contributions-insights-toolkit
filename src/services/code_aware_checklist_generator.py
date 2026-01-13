"""
Code-Aware Checklist Generator - Understands CODE + COMMENTS together.

This generator:
1. Chains related comments together (same PR, file, topic)
2. Extracts and analyzes code snippets from comments
3. Understands the underlying code pattern/issue
4. Generates high-quality, actionable advice
"""
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple


@dataclass
class CodeContext:
    """Code context extracted from comment."""
    code_blocks: List[str]  # Full code blocks from ```
    inline_code: List[str]  # Inline code from `code`
    identifiers: List[str]  # Variables, methods, classes mentioned
    file_path: str
    

@dataclass
class CommentChain:
    """Chain of related comments (same PR, similar topic)."""
    pr_number: int
    pr_title: str
    file_path: str
    comments: List[Dict]  # Original comment objects
    combined_text: str  # All comments combined
    code_context: CodeContext


@dataclass
class ChecklistItem:
    """Final checklist item with deep understanding."""
    advice: str  # Clear, actionable advice
    what: str  # What code pattern/issue
    why: str  # Why it's a problem
    how: str  # How to fix it
    example_code: Optional[str]  # Code example if available
    
    # Metadata
    category: str
    pr_numbers: List[int]
    occurrences: int
    confidence: str


class CodeAwareChecklistGenerator:
    """Generates checklist by understanding code + comments together."""
    
    def __init__(self):
        pass
    
    def generate_checklist(self, comments: List[Dict]) -> List[ChecklistItem]:
        """
        Generate checklist items by analyzing code + comments.
        
        Process:
        1. Group comments by PR and file (for chaining)
        2. Extract code context from each comment
        3. Chain related comments together
        4. Analyze code patterns in each chain
        5. Generate high-quality advice
        """
        print(f"🔍 Analyzing {len(comments)} comments with code awareness...")
        
        # Step 1: Group by PR + file for potential chaining
        chains = self._create_comment_chains(comments)
        print(f"📦 Created {len(chains)} comment chains")
        
        # Step 2: Analyze each chain to extract advice
        checklist_items = []
        for i, chain in enumerate(chains, 1):
            if i % 50 == 0:
                print(f"   Processed {i}/{len(chains)} chains...")
            
            item = self._analyze_chain(chain)
            if item:
                checklist_items.append(item)
        
        print(f"✅ Generated {len(checklist_items)} high-quality checklist items")
        return checklist_items
    
    def _create_comment_chains(self, comments: List[Dict]) -> List[CommentChain]:
        """
        Group comments into chains.
        
        Strategy: Group by (PR number, file path) to find related comments.
        """
        # Group by PR + file
        groups = defaultdict(list)
        for comment in comments:
            pr_num = comment.get('pr_number', 0)
            file_path = comment.get('file_path', '')
            key = (pr_num, file_path)
            groups[key].append(comment)
        
        # Create chains
        chains = []
        for (pr_num, file_path), comment_list in groups.items():
            # Sort by position in file (if available)
            comment_list.sort(key=lambda c: c.get('line_number', 0))
            
            # Extract code context
            code_context = self._extract_code_context(comment_list, file_path)
            
            # Combine all comment text
            combined_text = "\n\n".join(c.get('body', '') for c in comment_list)
            
            chain = CommentChain(
                pr_number=pr_num,
                pr_title=comment_list[0].get('pr_title', ''),
                file_path=file_path,
                comments=comment_list,
                combined_text=combined_text,
                code_context=code_context
            )
            chains.append(chain)
        
        return chains
    
    def _extract_code_context(self, comments: List[Dict], file_path: str) -> CodeContext:
        """Extract all code context from comment chain."""
        code_blocks = []
        inline_code = []
        identifiers = []
        
        for comment in comments:
            body = comment.get('body', '')
            
            # Extract code blocks (```)
            blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
            code_blocks.extend(blocks)
            
            # Extract inline code (`)
            inline = re.findall(r'`([^`]+)`', body)
            inline_code.extend(inline)
            
            # Extract identifiers (camelCase, PascalCase, snake_case)
            ids = re.findall(r'\b[a-z][a-zA-Z0-9_]*\b|\b[A-Z][a-zA-Z0-9]*\b', body)
            identifiers.extend(ids)
        
        # Deduplicate identifiers
        identifiers = list(set(identifiers))
        
        return CodeContext(
            code_blocks=code_blocks,
            inline_code=inline_code,
            identifiers=identifiers,
            file_path=file_path
        )
    
    def _analyze_chain(self, chain: CommentChain) -> Optional[ChecklistItem]:
        """
        Analyze a comment chain to generate ONE high-quality checklist item.
        
        This is where the REAL intelligence happens:
        - Understand what code pattern is being discussed
        - Extract the reviewer's intent
        - Generate clear, actionable advice
        """
        # Analyze the combined comment text + code context
        analysis = self._deep_code_analysis(
            chain.combined_text,
            chain.code_context,
            chain.pr_title
        )
        
        if not analysis:
            return None
        
        what, why, how, category = analysis
        
        # Generate clear advice
        advice = self._generate_clear_advice(what, why, how, chain.code_context)
        
        # Assess confidence
        confidence = self._assess_confidence(chain, what, why, how)
        
        # Get example code
        example_code = chain.code_context.code_blocks[0] if chain.code_context.code_blocks else None
        
        return ChecklistItem(
            advice=advice,
            what=what,
            why=why,
            how=how,
            example_code=example_code,
            category=category,
            pr_numbers=[chain.pr_number],
            occurrences=len(chain.comments),
            confidence=confidence
        )
    
    def _deep_code_analysis(self, text: str, code: CodeContext, pr_title: str) -> Optional[Tuple[str, str, str, str]]:
        """
        Deep analysis of comment + code to understand the underlying issue.
        
        Returns: (what, why, how, category) or None
        """
        text_lower = text.lower()
        
        # Pattern matching for common code review patterns
        
        # ==================== RXJAVA PATTERNS ====================
        
        # Pattern: Flowable.defer for lazy evaluation
        if self._matches_defer_pattern(text_lower, code):
            what = "Observable chain calling dependency methods in constructor/field initialization"
            why = "Dependencies are invoked immediately during construction instead of waiting for subscription"
            how = "Wrap dependency calls in Flowable.defer {} to delay execution until subscription time"
            return what, why, how, "RxJava & Reactive Patterns"
        
        # Pattern: asConsumable for state observables
        if 'asconsumable' in text_lower or any('asconsumable' in ic.lower() for ic in code.inline_code):
            what = "State observable that should only emit current value to new subscribers"
            why = "Without asConsumable(), new subscribers receive entire event history, causing duplicate processing"
            how = "Call .asConsumable() on BehaviorProcessors to ensure new subscribers only get current state"
            return what, why, how, "RxJava & Reactive Patterns"
        
        # Pattern: CompositeDisposable for subscription management
        if self._matches_disposal_pattern(text_lower, code):
            what = "RxJava subscription without proper disposal"
            why = "Undisposed subscriptions cause memory leaks and continue executing after component destruction"
            how = "Add subscriptions to CompositeDisposable and dispose in onDestroy/onCleared lifecycle methods"
            return what, why, how, "RxJava & Reactive Patterns"
        
        # ==================== KOTLIN PATTERNS ====================
        
        # Pattern: val vs var immutability
        if self._matches_val_var_pattern(text_lower, code):
            what = "Variable declared as 'var' but never reassigned after initialization"
            why = "Using 'var' for immutable values makes code harder to reason about and may hide bugs"
            how = "Change 'var' to 'val' for variables that are only assigned once"
            return what, why, how, "Kotlin Idioms"
        
        # Pattern: JvmOverloads for default parameters
        if 'jvmoverloads' in text_lower or '@jvmoverloads' in text_lower:
            what = "Kotlin function with default parameters called from Java"
            why = "Java cannot see Kotlin default parameters without @JvmOverloads"
            how = "Add @JvmOverloads annotation to functions with default parameters that are called from Java"
            return what, why, how, "Kotlin Idioms"
        
        # ==================== TESTING PATTERNS ====================
        
        # Pattern: Missing test for new code
        if self._matches_missing_test_pattern(text_lower, code):
            what = "New testable code added without corresponding unit test"
            why = "Untested code is fragile and may break without detection in future changes"
            how = "Add unit test file with @Test methods covering new functionality and edge cases"
            return what, why, how, "Testing Strategy"
        
        # Pattern: Shared test dependencies
        if self._matches_shared_test_dependency_pattern(text_lower, code):
            what = "Test dependency (e.g., FakeRepository) instantiated separately in each test"
            why = "Duplicated initialization increases test maintenance burden and setup time"
            how = "Extract shared test dependencies to class-level lateinit var or companion object singleton"
            return what, why, how, "Testing Strategy"
        
        # Pattern: any() in mocks
        if self._matches_mock_any_pattern(text_lower, code):
            what = "Mock using Mockito.any() instead of specific type matcher"
            why = "Generic any() can match unintended arguments, making tests less precise"
            how = "Replace any() with specific type matchers like anyInt(), anyString(), or argument captors"
            return what, why, how, "Testing Strategy"
        
        # ==================== ARCHITECTURE PATTERNS ====================
        
        # Pattern: Remove unused code
        if self._matches_unused_code_pattern(text_lower, code):
            what = "Code that is no longer referenced or serves no purpose"
            why = "Dead code increases maintenance burden, confuses developers, and may hide bugs"
            how = "Remove unreferenced methods, unused parameters, empty blocks, and obsolete logic"
            return what, why, how, "Architecture & Code Structure"
        
        # Pattern: Remove unnecessary indirection
        if self._matches_unnecessary_indirection_pattern(text_lower, code):
            what = "Wrapper method or layer that only delegates without adding value"
            why = "Extra indirection makes code harder to trace and adds cognitive overhead"
            how = "Call target method directly instead of wrapping in intermediate layer"
            return what, why, how, "Architecture & Code Structure"
        
        # ==================== EXPERIMENTS PATTERNS ====================
        
        # Pattern: Hardcoded experiment values
        if self._matches_hardcoded_experiment_pattern(text_lower, code):
            what = "Hardcoded value bypassing experiment configuration"
            why = "Hardcoded values cannot be controlled via experiments, breaking A/B testing"
            how = "Get values from experiment system (getCondition/getTreat) instead of hardcoding"
            return what, why, how, "Experiments & A/B Testing"
        
        # ==================== LOGIC PATTERNS ====================
        
        # Pattern: Logic errors
        if self._matches_logic_error_pattern(text_lower, code):
            what = "Logic error in conditional, calculation, or state management"
            why = "Incorrect logic causes bugs, wrong behavior, or app crashes"
            how = "Review logic carefully, add null checks, fix conditionals, handle edge cases"
            return what, why, how, "Logic & Correctness"
        
        # ==================== NAMING PATTERNS ====================
        
        # Pattern: Unclear naming
        if self._matches_naming_issue_pattern(text_lower, code):
            what = "Variable, method, or class name that doesn't clearly express intent"
            why = "Poor names make code hard to understand and maintain"
            how = "Rename to descriptive name that clearly indicates purpose and type"
            return what, why, how, "Naming & Code Clarity"
        
        # ==================== DEFAULT: General Code Quality ====================
        
        # Extract advice from comment text directly
        what, why, how = self._extract_from_comment_text(text)
        return what, why, how, "General Code Quality"
    
    # ==================== PATTERN MATCHERS ====================
    
    def _matches_defer_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about Flowable.defer pattern."""
        defer_indicators = [
            'defer' in text and ('dependency' in text or 'dependencies' in text or 'call' in text),
            'defer' in text and 'subscription' in text,
            'wrap' in text and 'defer' in text,
        ]
        has_defer_code = any('defer' in cb.lower() for cb in code.code_blocks)
        return any(defer_indicators) or has_defer_code
    
    def _matches_disposal_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about RxJava disposal."""
        return (
            ('disposable' in text or 'composite' in text or 'dispose' in text) and
            ('memory' in text or 'leak' in text or 'disposed' in text or 'subscription' in text)
        )
    
    def _matches_val_var_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is REALLY about val vs var."""
        # Must have BOTH keywords and context about immutability/reassignment
        has_both = 'val' in text and 'var' in text
        has_change_action = 'change' in text or 'use val instead' in text or 'should be val' in text
        has_immutability_context = 'immutable' in text or 'reassign' in text or 'never modified' in text or 'only assigned once' in text
        
        return has_both and (has_change_action or has_immutability_context)
    
    def _matches_missing_test_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about missing tests."""
        test_indicators = [
            'test' in text and ('missing' in text or 'add' in text or 'without' in text),
            'unit test' in text and ('should' in text or 'need' in text),
            'testable' in text and 'without' in text,
            '@test' in text.lower()
        ]
        return any(test_indicators)
    
    def _matches_shared_test_dependency_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about shared test dependencies."""
        return (
            ('fake' in text or 'repository' in text or 'dependency' in text) and
            ('global' in text or 'shared' in text or 'same' in text or 'singleton' in text or 'every time' in text)
        )
    
    def _matches_mock_any_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about Mockito any()."""
        return 'any()' in text or ('any' in text and 'mock' in text)
    
    def _matches_unused_code_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about unused/dead code."""
        unused_indicators = [
            'no longer used' in text or 'not used' in text,
            'unused' in text,
            'remove' in text and ('it' in text or 'this' in text),
            'no longer exist' in text,
            'empty' in text and 'block' in text,
            'dead code' in text
        ]
        return any(unused_indicators)
    
    def _matches_unnecessary_indirection_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about unnecessary wrapper/indirection."""
        return (
            ('just' in text or 'directly' in text) and
            ('call' in text or 'invoke' in text or 'use' in text) and
            ('need' in text or 'necessary' in text or 'why' in text)
        )
    
    def _matches_hardcoded_experiment_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about hardcoded experiment values."""
        return (
            ('hardcoded' in text or 'hardcode' in text or 'bypass' in text) and
            ('experiment' in text or 'condition' in text or 'treat' in text or 'config' in text)
        )
    
    def _matches_logic_error_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about logic errors."""
        error_indicators = [
            'bug' in text or 'error' in text or 'wrong' in text,
            'crash' in text or 'fail' in text,
            'incorrect' in text or 'issue' in text,
            'null' in text and ('check' in text or 'safety' in text),
            'scope' in text and 'issue' in text
        ]
        return any(error_indicators)
    
    def _matches_naming_issue_pattern(self, text: str, code: CodeContext) -> bool:
        """Check if comment is about naming."""
        return (
            ('name' in text or 'rename' in text or 'call' in text) and
            ('better' in text or 'more' in text or 'clear' in text or 'accurate' in text or 'descriptive' in text)
        )
    
    # ==================== ADVICE GENERATION ====================
    
    def _extract_from_comment_text(self, text: str) -> Tuple[str, str, str]:
        """Extract what/why/how from comment text as fallback."""
        # Simple extraction for general comments
        sentences = [s.strip() for s in re.split(r'[.!?]', text) if s.strip()]
        
        what = sentences[0] if sentences else "Code improvement"
        why = sentences[1] if len(sentences) > 1 else "For better code quality"
        how = sentences[0] if sentences else "Review and refactor"
        
        return what[:200], why[:200], how[:200]
    
    def _generate_clear_advice(self, what: str, why: str, how: str, code: CodeContext) -> str:
        """Generate clear, actionable advice statement."""
        # Format: HOW (WHAT) - WHY
        advice = how
        
        # Add code reference if available
        if code.inline_code and code.inline_code[0] not in advice:
            advice += f" ({code.inline_code[0]})"
        
        return advice
    
    def _assess_confidence(self, chain: CommentChain, what: str, why: str, how: str) -> str:
        """Assess confidence of the advice extraction."""
        score = 0
        
        # Has code examples
        if chain.code_context.code_blocks:
            score += 3
        
        # Has specific identifiers
        if len(chain.code_context.inline_code) > 0:
            score += 2
        
        # Has clear WHY
        if why and len(why) > 20:
            score += 2
        
        # Has clear HOW
        if how and len(how) > 20:
            score += 2
        
        # Multiple related comments (chain)
        if len(chain.comments) > 1:
            score += 1
        
        if score >= 7:
            return "HIGH"
        elif score >= 4:
            return "MEDIUM"
        else:
            return "LOW"
