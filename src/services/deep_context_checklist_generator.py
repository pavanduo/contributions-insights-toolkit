"""
Deep Context Checklist Generator

Uses deep context extraction to understand WHAT, WHERE, WHY, HOW
from each comment and generate high-quality actionable advice.
"""

import re
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class DeepCommentAnalysis:
    """Result of deep comment analysis."""
    pr_number: int
    author: str
    file_path: str
    comment_text: str
    full_text: str
    
    # Deep context
    what: str  # The specific thing
    where: str  # The context/location
    why: str  # The problem/reason
    how: str  # The solution
    
    # Analysis
    technical_concept: str
    actionable_advice: str
    confidence: float
    has_code: bool


class DeepContextChecklistGenerator:
    """Generate checklist with deep understanding of comments."""
    
    def __init__(self):
        self.domain_patterns = self._build_domain_patterns()
    
    def _build_domain_patterns(self) -> Dict:
        """Define domain-specific patterns for Android/Kotlin development."""
        return {
            'rxjava_defer': {
                'triggers': ['flowable.defer', 'defer', 'constructor side-effect'],
                'what_template': 'dependency observables (e.g., repository.observeSomething())',
                'where_keywords': ['constructor', 'field initialization', 'class initialization'],
                'why_template': 'delay execution until subscription',
                'how_template': 'wrap in Flowable.defer {}'
            },
            'rxjava_consumable': {
                'triggers': ['asconsumable', 'consumable'],
                'what_template': 'asConsumable()',
                'where_keywords': ['state', 'trigger event'],
                'why_template': 'only use for trigger events, not state',
                'how_template': 'remove asConsumable() for state values'
            },
            'testing_fixtures': {
                'triggers': ['fakeexperimentsrepository', 'fake', 'mock', 'test instance'],
                'what_template': 'test fixtures/repositories',
                'where_keywords': ['test', 'unit test'],
                'why_template': 'reduce duplication and improve maintainability',
                'how_template': 'use shared test fixtures'
            },
            'kotlin_immutability': {
                'triggers': ['var', 'val', 'immutable', 'reassigned'],
                'what_template': 'mutable variables',
                'where_keywords': [],
                'why_template': 'improve code safety',
                'how_template': 'use val instead of var'
            },
            'kotlin_infix': {
                'triggers': ['infix', 'pair(', 'to operator'],
                'what_template': 'Pair constructor',
                'where_keywords': [],
                'why_template': 'improve readability',
                'how_template': 'use infix operator (x to y)'
            },
            'nested_scope': {
                'triggers': ['nested', 'extract', 'whilestarted'],
                'what_template': 'nested scopes',
                'where_keywords': [],
                'why_template': 'reduce complexity',
                'how_template': 'extract to outer scope or separate method'
            },
            'experiments': {
                'triggers': ['experiment', 'overtreatment', 'treatment', 'exposure'],
                'what_template': 'experiment configuration',
                'where_keywords': [],
                'why_template': 'ensure proper experiment tracking',
                'how_template': 'verify experiment setup'
            },
            'code_organization': {
                'triggers': ['alphabetical', 'order', 'organize', 'group'],
                'what_template': 'code organization',
                'where_keywords': [],
                'why_template': 'maintain consistency',
                'how_template': 'organize code properly'
            }
        }
    
    def analyze_comment(self, comment: Dict) -> Optional[DeepCommentAnalysis]:
        """
        Perform deep analysis on a comment.
        
        Returns:
            DeepCommentAnalysis with full context, or None if unclear
        """
        body = comment.get('body', '')
        if len(body) < 20:
            return None
        
        # Extract code blocks
        code_blocks = self._extract_code_blocks(body)
        
        # Identify technical concept
        concept = self._identify_technical_concept(body, code_blocks)
        
        # Extract deep context
        what, where, why, how = self._extract_deep_context(body, code_blocks, concept)
        
        # Generate advice
        advice = self._generate_advice(what, where, why, how, concept)
        
        if not advice or len(advice) < 30:
            return None
        
        # Calculate confidence
        confidence = self._calculate_confidence(body, code_blocks, what, where, why, how)
        
        return DeepCommentAnalysis(
            pr_number=comment.get('pr_number', 0),
            author=comment.get('author', ''),
            file_path=comment.get('path', ''),
            comment_text=body[:200] + ('...' if len(body) > 200 else ''),
            full_text=body,
            what=what,
            where=where,
            why=why,
            how=how,
            technical_concept=concept,
            actionable_advice=advice,
            confidence=confidence,
            has_code=len(code_blocks) > 0
        )
    
    def _extract_code_blocks(self, text: str) -> List[str]:
        """Extract code blocks from comment."""
        blocks = re.findall(r'```[\s\S]*?```', text)
        return [block.strip('`').strip() for block in blocks]
    
    def _identify_technical_concept(self, text: str, code_blocks: List[str]) -> str:
        """Identify technical concept using domain patterns."""
        text_lower = text.lower()
        code_text = ' '.join(code_blocks).lower()
        combined = text_lower + ' ' + code_text
        
        # Check each domain pattern
        for concept, pattern_info in self.domain_patterns.items():
            triggers = pattern_info['triggers']
            if any(trigger in combined for trigger in triggers):
                return concept
        
        return 'general'
    
    def _extract_deep_context(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str, str]:
        """
        Extract WHAT, WHERE, WHY, HOW with domain knowledge.
        
        Returns:
            (what, where, why, how)
        """
        text_lower = text.lower()
        
        # Get domain template if available
        domain_info = self.domain_patterns.get(concept, {})
        
        # Extract WHAT
        what = self._extract_what(text, text_lower, code_blocks, domain_info)
        
        # Extract WHERE
        where = self._extract_where(text, text_lower, domain_info)
        
        # Extract WHY
        why = self._extract_why(text, text_lower, domain_info)
        
        # Extract HOW
        how = self._extract_how(text, text_lower, domain_info)
        
        return what, where, why, how
    
    def _extract_what(self, text: str, text_lower: str, code_blocks: List[str], domain_info: Dict) -> str:
        """Extract WHAT with domain knowledge."""
        
        # Use domain template if it's a strong match
        if domain_info and any(trigger in text_lower for trigger in domain_info.get('triggers', [])):
            return domain_info.get('what_template', '')
        
        # Pattern: "I don't think we need X"
        if "don't think" in text_lower and "need" in text_lower:
            match = re.search(r"don't think (?:we|you) need (?:to )?(?:the )?([^.,!?]+?)(?:\s+because|\s+since|\s+any more|\.)", text, re.IGNORECASE)
            if match:
                what = match.group(1).strip()
                what = re.sub(r'`([^`]+)`', r'\1', what)
                
                # Enrich based on content
                if 'param' in what.lower():
                    return f"the '{what}' parameter"
                elif 'value' in what.lower():
                    return "the value parameter"
                return what
        
        # Pattern: "use X instead of Y"
        match = re.search(r'use ([^,]+?) instead of ([^.,!?\n]+)', text, re.IGNORECASE)
        if match:
            old = match.group(2).strip()
            return re.sub(r'`([^`]+)`', r'\1', old)
        
        # Pattern: "X should be Y"
        match = re.search(r'(this|these|it) should (?:be )?([^.,!?\n]+)', text, re.IGNORECASE)
        if match:
            action = match.group(2).strip()
            if 'wrapped' in action:
                return "observable initialization"
        
        return ''
    
    def _extract_where(self, text: str, text_lower: str, domain_info: Dict) -> str:
        """Extract WHERE with domain knowledge."""
        
        # Check domain keywords
        if domain_info:
            where_keywords = domain_info.get('where_keywords', [])
            for keyword in where_keywords:
                if keyword in text_lower:
                    return f"in {keyword}"
        
        # Location patterns
        location_patterns = [
            (r'in (?:the )?constructor', 'in constructor/field initialization'),
            (r'when constructing', 'during class construction'),
            (r'field initialization', 'in field initialization'),
            (r'in (?:the )?test', 'in test code'),
            (r'in (?:the )?view ?model', 'in ViewModel'),
        ]
        
        for pattern, location in location_patterns:
            if re.search(pattern, text_lower):
                return location
        
        # Implicit from context
        if 'constructor side-effect' in text_lower:
            return 'during construction'
        
        return ''
    
    def _extract_why(self, text: str, text_lower: str, domain_info: Dict) -> str:
        """Extract WHY with domain knowledge."""
        
        # Pattern: "to avoid X"
        match = re.search(r'to avoid ([^.,!?\n(]+)', text, re.IGNORECASE)
        if match:
            problem = match.group(1).strip()
            if 'constructor side-effect' in problem.lower():
                return "delay execution until subscription"
            return f"avoid {problem}"
        
        # Pattern: "we don't want it to X"
        match = re.search(r'we don\'t want (?:it )?to ([^.,!?\n(]+)', text, re.IGNORECASE)
        if match:
            unwanted = match.group(1).strip()
            return f"prevent {unwanted}"
        
        # Pattern: "because X"
        match = re.search(r'because ([^.,!?\n]+)', text, re.IGNORECASE)
        if match:
            reason = match.group(1).strip()
            reason = re.sub(r'^it\'s\s+', '', reason, flags=re.IGNORECASE)
            reason = re.sub(r'`([^`]+)`', r'\1', reason)
            return reason
        
        # Use domain template
        if domain_info:
            return domain_info.get('why_template', '')
        
        return ''
    
    def _extract_how(self, text: str, text_lower: str, domain_info: Dict) -> str:
        """Extract HOW with domain knowledge."""
        
        # Use domain template for strong matches
        if domain_info:
            triggers = domain_info.get('triggers', [])
            if any(trigger in text_lower for trigger in triggers):
                return domain_info.get('how_template', '')
        
        # Pattern: "should be wrapped inside X"
        match = re.search(r'should be wrapped (?:inside|in) `?([^`.,!?\n]+)`?', text, re.IGNORECASE)
        if match:
            solution = match.group(1).strip()
            return f"wrap in {solution}"
        
        # Pattern: "use X instead of Y"
        match = re.search(r'use ([^,]+?) instead of', text, re.IGNORECASE)
        if match:
            better = match.group(1).strip()
            better = re.sub(r'`([^`]+)`', r'\1', better)
            return f"use {better}"
        
        # Pattern: "should X"
        match = re.search(r'should (?:be )?([^.,!?\n]+)', text, re.IGNORECASE)
        if match:
            action = match.group(1).strip()
            if 'extracted' in action:
                return "extract to outer scope"
            return action
        
        # Pattern: "remove X" / "don't use X"
        if "don't" in text_lower and ("use" in text_lower or "need" in text_lower):
            return "remove this"
        
        return ''
    
    def _generate_advice(self, what: str, where: str, why: str, how: str, concept: str) -> str:
        """Generate actionable advice from deep context - WITHOUT specific WHY variations."""
        
        if not what and not how:
            return ''
        
        # Build advice based on available context
        # IMPORTANT: Don't include WHY here to avoid duplicates!
        parts = []
        
        # Start with HOW (the action)
        if how:
            action = how.capitalize() if how else ''
            if not action.startswith(('Use', 'Wrap', 'Remove', 'Avoid', 'Ensure', 'Extract')):
                action = f"Ensure {action}"
            parts.append(action)
        elif what:
            parts.append(f"Review {what}")
        
        # Add WHAT (the target)
        if what and how:
            parts.append(f"for {what}")
        
        # Add WHERE (the context) - only if it's substantial
        if where and where not in ('in test', 'in constructor'):
            # Only add WHERE if it's very specific
            parts.append(where)
        
        # DON'T add WHY to the advice text - it creates duplicates
        # WHY will be shown separately in the HTML display
        
        advice = ' '.join(parts)
        
        # Clean up
        advice = re.sub(r'\s+', ' ', advice)
        advice = advice.strip()
        
        # Add emoji based on type
        if how and ('remove' in how.lower() or 'avoid' in how.lower() or "don't" in how.lower()):
            return f"❌ {advice}"
        else:
            return f"✅ {advice}"
    
    def _calculate_confidence(self, text: str, code_blocks: List[str], what: str, where: str, why: str, how: str) -> float:
        """Calculate confidence in the analysis."""
        confidence = 0.4
        
        # Higher confidence with more context
        if what:
            confidence += 0.15
        if where:
            confidence += 0.10
        if why:
            confidence += 0.15
        if how:
            confidence += 0.15
        
        # Higher confidence with code
        if code_blocks:
            confidence += 0.10
        
        # Higher confidence with explanation
        if 'because' in text.lower() or 'since' in text.lower():
            confidence += 0.05
        
        return min(confidence, 1.0)
    
    def generate_checklist(self, comments: List[Dict]) -> Dict[str, List[DeepCommentAnalysis]]:
        """
        Generate checklist from comments.
        
        Returns:
            Dict mapping technical_concept -> list of analyses
        """
        analyses = []
        
        for comment in comments:
            analysis = self.analyze_comment(comment)
            if analysis and analysis.confidence >= 0.6:  # Only high confidence
                analyses.append(analysis)
        
        # Group by technical concept
        grouped = defaultdict(list)
        for analysis in analyses:
            grouped[analysis.technical_concept].append(analysis)
        
        return dict(grouped)

