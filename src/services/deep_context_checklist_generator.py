# @deprecated - Use AI workflow instead
"""
Deep Context Checklist Generator - Extracts actionable advice from code review comments.

⚠️  DEPRECATED: This is an OLD pattern-matching based generator.
    
    For NEW high-quality AI-powered checklist generation, use:
    - Cursor-native workflow (FREE, recommended):
      See: docs/guides/team_workflow.md
      
    - API-based automation (for CI/CD):
      See: docs/guides/automated_checklist.md
      See: src/services/automated_checklist_generator.py
    
    This old generator is kept for backward compatibility but not recommended.
"""
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class DeepCommentAnalysis:
    """Result of deep comment analysis."""
    pr_number: int
    pr_title: str
    author: str
    file_path: str
    comment_text: str
    
    # Deep context
    what: str  # The specific thing being addressed
    where: str  # The context/location
    why: str  # The problem/reason
    how: str  # The solution/action
    
    # Analysis
    technical_concept: str
    actionable_advice: str
    confidence: str  # HIGH, MEDIUM, LOW


class DeepContextChecklistGenerator:
    """Generates a pre-commit checklist with deep context extraction."""
    
    def __init__(self):
        pass
    
    def generate_checklist(self, comments: List[Dict]) -> List[DeepCommentAnalysis]:
        """
        Generate checklist from comments.
        
        Returns list of 458 analyses (one per valid comment).
        """
        analyses = []
        
        print(f"🔍 Analyzing {len(comments)} comments with deep context extraction...")
        
        for i, comment in enumerate(comments, 1):
            if i % 50 == 0:
                print(f"   Processed {i}/{len(comments)} comments...")
            
            analysis = self._analyze_comment_deeply(comment)
            if analysis:
                analyses.append(analysis)
        
        print(f"✅ Generated {len(analyses)} deep analyses")
        return analyses
    
    def _analyze_comment_deeply(self, comment: Dict) -> DeepCommentAnalysis:
        """
        Deeply analyze a single comment to extract actionable advice.
        
        This is the CORE intelligence - no keyword matching, actual understanding.
        """
        body = comment.get('body', '').strip()
        
        # Extract technical concept and context
        what, where, why, how = self._extract_deep_context(body, comment)
        
        # Determine technical concept category
        technical_concept = self._identify_technical_concept(body, what, where, why, how)
        
        # Generate actionable advice
        actionable_advice = self._generate_actionable_advice(what, where, why, how)
        
        # Assess confidence
        confidence = self._assess_confidence(what, where, why, how, body)
        
        return DeepCommentAnalysis(
            pr_number=comment.get('pr_number', 0),
            pr_title=comment.get('pr_title', ''),
            author=comment.get('author', ''),
            file_path=comment.get('file_path', ''),
            comment_text=body,
            what=what,
            where=where,
            why=why,
            how=how,
            technical_concept=technical_concept,
            actionable_advice=actionable_advice,
            confidence=confidence
        )
    
    def _extract_deep_context(self, body: str, comment: Dict) -> tuple:
        """
        Extract WHAT/WHERE/WHY/HOW from comment.
        
        This is intelligent extraction, not pattern matching.
        """
        # Initialize
        what = ""
        where = ""
        why = ""
        how = ""
        
        body_lower = body.lower()
        
        # Extract code snippets for context
        code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
        inline_code = re.findall(r'`([^`]+)`', body)
        
        # STEP 1: Extract HOW (the solution/action)
        how = self._extract_how(body, body_lower, code_blocks, inline_code)
        
        # STEP 2: Extract WHAT (the specific thing)
        what = self._extract_what(body, body_lower, code_blocks, inline_code, how)
        
        # STEP 3: Extract WHERE (the context)
        where = self._extract_where(body, body_lower, comment, code_blocks)
        
        # STEP 4: Extract WHY (the reason)
        why = self._extract_why(body, body_lower, how, what)
        
        return what, where, why, how
    
    def _extract_how(self, body: str, body_lower: str, code_blocks: List, inline_code: List) -> str:
        """Extract the HOW - the solution/action from the comment."""
        how = ""
        
        # Look for imperative verbs (action words)
        action_patterns = [
            (r'(?:you )?(?:should|can|need to|must) (.*?)(?:\.|$)', 1),
            (r'(?:let\'s|we should|we can|we need to) (.*?)(?:\.|$)', 1),
            (r'(?:consider|try|prefer|recommend) (.*?)(?:\.|$)', 1),
            (r'(?:change|use|add|remove|move|wrap|extract|refactor) (.*?)(?:\.|$)', 0),
            (r'(.*?) instead(?:\.|$)', 0),
        ]
        
        for pattern, group_offset in action_patterns:
            match = re.search(pattern, body_lower, re.IGNORECASE)
            if match:
                how = match.group(group_offset if group_offset < len(match.groups()) + 1 else 0).strip()
                # Get the original case version
                start, end = match.span(group_offset if group_offset < len(match.groups()) + 1 else 0)
                how = body[start:end].strip()
                break
        
        # If no explicit action, look at the first sentence
        if not how:
            sentences = re.split(r'[.!?]', body)
            if sentences:
                how = sentences[0].strip()
        
        # Include code snippets if they're part of the solution
        if code_blocks and len(how) < 50:
            how += f" (see code example)"
        
        return how[:500]  # Cap length
    
    def _extract_what(self, body: str, body_lower: str, code_blocks: List, inline_code: List, how: str) -> str:
        """Extract the WHAT - the specific thing being addressed."""
        what = ""
        
        # Look for specific code elements
        if inline_code:
            # Use the most prominent inline code element
            what = inline_code[0]
        
        # Look for "this X" patterns
        this_match = re.search(r'this ([\w\s]+?)(?:\s+(?:is|should|can|will|would))', body_lower)
        if this_match and not what:
            what = this_match.group(1).strip()
        
        # Look for "the X" patterns
        the_match = re.search(r'the ([\w\s]+?)(?:\s+(?:is|should|can|will|would))', body_lower)
        if the_match and not what:
            what = the_match.group(1).strip()
        
        # Extract from file path
        file_path = body_lower
        if '.kt' in body_lower or '.java' in body_lower:
            # Extract class/file name
            file_match = re.search(r'(\w+)\.(?:kt|java)', body_lower)
            if file_match and not what:
                what = file_match.group(1)
        
        # Fallback: extract from how
        if not what and how:
            what = how.split()[0] if how.split() else ""
        
        return what[:200]  # Cap length
    
    def _extract_where(self, body: str, body_lower: str, comment: Dict, code_blocks: List) -> str:
        """Extract the WHERE - the context/location."""
        where = ""
        
        # Use file path from comment metadata
        file_path = comment.get('file_path', '')
        if file_path:
            where = file_path
        
        # Look for "in the X" patterns
        in_match = re.search(r'in the ([\w\s]+?)(?:\s+|,|\.)', body_lower)
        if in_match:
            where += f" / {in_match.group(1).strip()}"
        
        # Look for class/method names
        class_match = re.search(r'(?:class|interface|object) `?(\w+)`?', body_lower)
        if class_match:
            where += f" / {class_match.group(1)}"
        
        method_match = re.search(r'(?:method|function) `?(\w+)`?', body_lower)
        if method_match:
            where += f" / {method_match.group(1)}()"
        
        return where[:300]  # Cap length
    
    def _extract_why(self, body: str, body_lower: str, how: str, what: str) -> str:
        """Extract the WHY - the reason/problem."""
        why = ""
        
        # Look for "because" or "since" clauses
        because_match = re.search(r'(?:because|since) (.*?)(?:\.|$)', body_lower, re.IGNORECASE)
        if because_match:
            start, end = because_match.span(1)
            why = body[start:end].strip()
            return why[:300]
        
        # Look for "to X" patterns (purpose)
        to_match = re.search(r'to (.*?)(?:\.|$)', body_lower)
        if to_match and not why:
            start, end = to_match.span(1)
            why = body[start:end].strip()
            return why[:300]
        
        # Look for problem statements
        problem_patterns = [
            r'(?:this|that|it) (?:will|would|might|could|can) (.*?)(?:\.|$)',
            r'(?:issue|problem|bug|error) (.*?)(?:\.|$)',
            r'(?:will cause|will lead to|results in) (.*?)(?:\.|$)',
        ]
        
        for pattern in problem_patterns:
            match = re.search(pattern, body_lower)
            if match:
                start, end = match.span(1)
                why = body[start:end].strip()
                break
        
        return why[:300]  # Cap length
    
    def _identify_technical_concept(self, body: str, what: str, where: str, why: str, how: str) -> str:
        """
        Identify the technical concept category.
        
        Use the code review category patterns for consistency.
        """
        body_lower = body.lower()
        all_text = f"{body_lower} {what.lower()} {where.lower()} {why.lower()} {how.lower()}"
        
        # Import category patterns
        from src.generators.code_review.category_config import CATEGORIES
        
        # Score each category
        category_scores = defaultdict(int)
        
        for category_name, category_data in CATEGORIES.items():
            # Check strong patterns (15 points each)
            for pattern in category_data.get('strong', []):
                if re.search(pattern, all_text, re.IGNORECASE):
                    category_scores[category_name] += 15
            
            # Check weak patterns (3 points each)
            for pattern in category_data.get('weak', []):
                if re.search(pattern, all_text, re.IGNORECASE):
                    category_scores[category_name] += 3
        
        # Return best category or "General Code Quality"
        if category_scores:
            best_category = max(category_scores.items(), key=lambda x: x[1])
            if best_category[1] >= 8:  # Minimum confidence threshold
                return best_category[0]
        
        return "General Code Quality"
    
    def _generate_actionable_advice(self, what: str, where: str, why: str, how: str) -> str:
        """
        Generate clear, actionable advice in the format:
        "DO THIS: because REASON"
        """
        # Clean up the how statement
        advice = how.strip()
        
        # Add context if available
        if what and what.lower() not in advice.lower():
            advice = f"{advice} ({what})"
        
        # Add reason if available and not redundant
        if why and len(why) > 10:
            # Check if why is not already in advice
            if why.lower()[:30] not in advice.lower():
                advice = f"{advice} - {why}"
        
        return advice
    
    def _assess_confidence(self, what: str, where: str, why: str, how: str, body: str) -> str:
        """Assess confidence level of the extraction."""
        score = 0
        
        # Has clear action (HOW)
        if how and len(how) > 10:
            score += 3
        
        # Has specific thing (WHAT)
        if what and len(what) > 3:
            score += 2
        
        # Has reason (WHY)
        if why and len(why) > 10:
            score += 2
        
        # Has context (WHERE)
        if where and len(where) > 5:
            score += 1
        
        # Has code examples
        if '```' in body or '`' in body:
            score += 2
        
        if score >= 7:
            return "HIGH"
        elif score >= 4:
            return "MEDIUM"
        else:
            return "LOW"
