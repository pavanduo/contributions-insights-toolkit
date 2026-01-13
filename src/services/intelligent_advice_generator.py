# @deprecated - Use AI workflow instead
"""
Intelligent Advice Generator - Understands Comments + Code Context

Pipeline:
1. Read Comment
2. Extract Code Blocks (if present)
3. Understand the Issue/Context
4. Generate Actionable Advice
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class CommentAnalysis:
    """Result of analyzing a comment."""
    comment_text: str
    code_blocks: List[str]
    file_path: str
    pr_number: int
    author: str
    
    # Analysis results
    issue_type: str  # 'unnecessary', 'missing', 'wrong_pattern', 'naming', 'refactor'
    technical_concept: str  # 'testing', 'rxjava', 'experiments', etc.
    underlying_problem: str  # What's wrong
    suggested_solution: str  # What to do
    actionable_advice: str  # Final checklist item
    confidence: float  # 0-1
    
    # Context
    has_code: bool
    has_alternative: bool
    has_explanation: bool


class IntelligentAdviceGenerator:
    """Generates advice by understanding comment + code context."""
    
    def __init__(self):
        self.technical_patterns = self._build_technical_patterns()
    
    def _build_technical_patterns(self) -> Dict:
        """Define patterns for technical concepts."""
        return {
            'testing_fake_repo': {
                'keywords': ['fakeexperimentsrepository', 'fake repository', 'mock', 'test'],
                'concept': 'Use shared test fixtures instead of creating new instances'
            },
            'rxjava_consumable': {
                'keywords': ['asconsumable', 'consumable', 'observable'],
                'concept': 'RxJava stream conversion patterns'
            },
            'rxjava_defer': {
                'keywords': ['flowable.defer', 'defer', 'constructor side-effect'],
                'concept': 'Lazy initialization with Flowable.defer'
            },
            'experiments_overtreatment': {
                'keywords': ['overtreatment', 'experiment', 'treatment'],
                'concept': 'Experiment configuration and logging'
            },
            'kotlin_var_val': {
                'keywords': ['var', 'val', 'reassigned', 'immutable'],
                'concept': 'Kotlin immutability (use val over var)'
            },
            'kotlin_infix': {
                'keywords': ['infix', 'to', 'pair('],
                'concept': 'Kotlin infix operators for readability'
            },
            'unnecessary_param': {
                'keywords': ['unnecessary', 'parameter', 'param', 'not needed'],
                'concept': 'Remove unused parameters'
            },
            'code_organization': {
                'keywords': ['alphabetical', 'order', 'organize', 'group'],
                'concept': 'Code organization and structure'
            },
            'nested_scope': {
                'keywords': ['nested', 'extract', 'scope'],
                'concept': 'Avoid nested scopes - flatten code'
            },
        }
    
    def analyze_comment(self, comment: Dict) -> Optional[CommentAnalysis]:
        """
        Analyze a comment + code to understand the issue.
        
        Args:
            comment: Dict with 'body', 'author', 'pr_number', 'path', etc.
            
        Returns:
            CommentAnalysis with understanding and advice, or None if unclear
        """
        body = comment.get('body', '')
        if len(body) < 20:
            return None
        
        # Extract code blocks
        code_blocks = self._extract_code_blocks(body)
        text_without_code = self._remove_code_blocks(body)
        
        # Identify technical concept
        technical_concept = self._identify_technical_concept(body, code_blocks)
        
        # Understand the issue
        issue_type, problem, solution = self._understand_issue(
            text_without_code, code_blocks, technical_concept
        )
        
        if not problem:
            return None
        
        # Generate actionable advice
        advice = self._generate_advice(issue_type, problem, solution, technical_concept)
        
        return CommentAnalysis(
            comment_text=body[:200] + ('...' if len(body) > 200 else ''),
            code_blocks=code_blocks,
            file_path=comment.get('path', ''),
            pr_number=comment.get('pr_number', 0),
            author=comment.get('author', ''),
            issue_type=issue_type,
            technical_concept=technical_concept,
            underlying_problem=problem,
            suggested_solution=solution,
            actionable_advice=advice,
            confidence=self._calculate_confidence(body, code_blocks, issue_type),
            has_code=len(code_blocks) > 0,
            has_alternative='instead' in body.lower() or 'rather than' in body.lower(),
            has_explanation='because' in body.lower() or 'since' in body.lower()
        )
    
    def _extract_code_blocks(self, text: str) -> List[str]:
        """Extract code blocks from comment."""
        blocks = re.findall(r'```[\s\S]*?```', text)
        # Clean up
        return [block.strip('`').strip() for block in blocks]
    
    def _remove_code_blocks(self, text: str) -> str:
        """Remove code blocks from text."""
        return re.sub(r'```[\s\S]*?```', ' [CODE] ', text)
    
    def _identify_technical_concept(self, text: str, code_blocks: List[str]) -> str:
        """Identify the technical concept being discussed."""
        text_lower = text.lower()
        code_text = ' '.join(code_blocks).lower()
        combined = text_lower + ' ' + code_text
        
        # Check each pattern
        for pattern_name, pattern_info in self.technical_patterns.items():
            if any(keyword in combined for keyword in pattern_info['keywords']):
                return pattern_name
        
        return 'general'
    
    def _understand_issue(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """
        Understand what the issue is and what to do.
        
        Returns:
            (issue_type, problem_description, solution_description)
        """
        text_lower = text.lower()
        
        # Pattern 1: "I don't think we need X"
        if "don't think" in text_lower and "need" in text_lower:
            return self._parse_unnecessary_pattern(text, code_blocks, concept)
        
        # Pattern 2: "Use X instead of Y"
        elif "instead" in text_lower or "rather than" in text_lower:
            return self._parse_instead_pattern(text, code_blocks, concept)
        
        # Pattern 3: "Should be X" / "Need to X"
        elif any(word in text_lower for word in ['should', 'need to', 'must']):
            return self._parse_directive_pattern(text, code_blocks, concept)
        
        # Pattern 4: "This causes X" / "This will Y"
        elif any(word in text_lower for word in ['cause', 'will', 'may cause']):
            return self._parse_consequence_pattern(text, code_blocks, concept)
        
        # Pattern 5: Questions suggesting alternatives
        elif '?' in text and any(word in text_lower for word in ['why not', 'why do', 'can we', 'could we']):
            return self._parse_question_pattern(text, code_blocks, concept)
        
        return ('unclear', '', '')
    
    def _parse_unnecessary_pattern(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """Parse 'I don't think we need X' pattern."""
        
        # Extract what's unnecessary
        match = re.search(r"don't think (?:we|you) need (?:to )?(.+?)(?:\.|because|since|$)", text, re.IGNORECASE)
        if not match:
            return ('unnecessary', '', '')
        
        what = match.group(1).strip()
        
        # Extract reason if present
        reason = ''
        if 'because' in text.lower():
            reason_match = re.search(r'because (.+?)(?:\.|$)', text, re.IGNORECASE)
            if reason_match:
                reason = reason_match.group(1).strip()
        
        # Clean up code backticks
        what_clean = re.sub(r'`([^`]+)`', r'\1', what)
        reason_clean = re.sub(r'`([^`]+)`', r'\1', reason) if reason else ''
        
        # Build understanding based on concept
        if concept == 'testing_fake_repo':
            problem = f"Creating {what_clean} repeatedly in tests"
            solution = f"Use shared test fixture: {reason_clean}" if reason_clean else "Use shared test fixture"
        elif concept == 'rxjava_consumable':
            problem = f"Using {what_clean} unnecessarily"
            solution = "Remove asConsumable() for state values"
        elif concept == 'unnecessary_param':
            problem = f"Parameter {what_clean} is no longer needed"
            solution = f"Remove parameter: {reason_clean}" if reason_clean else "Remove unused parameter"
        else:
            problem = f"{what_clean} is unnecessary"
            solution = f"Remove it: {reason_clean}" if reason_clean else "Remove it"
        
        return ('unnecessary', problem, solution)
    
    def _parse_instead_pattern(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """Parse 'use X instead of Y' pattern."""
        
        match = re.search(r'(?:use|using) (.+?) (?:instead of|rather than) (.+?)(?:\.|,|$)', text, re.IGNORECASE)
        if not match:
            return ('wrong_pattern', '', '')
        
        better = match.group(1).strip()
        worse = match.group(2).strip()
        
        # Clean up
        better_clean = re.sub(r'`([^`]+)`', r'\1', better)
        worse_clean = re.sub(r'`([^`]+)`', r'\1', worse)
        
        problem = f"Using {worse_clean}"
        solution = f"Use {better_clean} instead"
        
        return ('wrong_pattern', problem, solution)
    
    def _parse_directive_pattern(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """Parse 'should X' / 'need to X' pattern."""
        
        match = re.search(r'(?:should|must|need to|needs to) (?:be )?(.+?)(?:\.|to |because|$)', text, re.IGNORECASE)
        if not match:
            return ('missing', '', '')
        
        action = match.group(1).strip()
        
        # For specific concepts, enrich the understanding
        if concept == 'rxjava_defer' and 'wrapped' in text.lower():
            problem = "Constructor side-effect - dependencies called during construction"
            solution = "Wrap in Flowable.defer to delay execution"
        elif concept == 'code_organization' and 'alphabetical' in text.lower():
            problem = "Code not in alphabetical order"
            solution = "Maintain alphabetical order for experiments/configs"
        elif 'extracted' in text.lower():
            problem = "Nested scope causing complexity"
            solution = "Extract to outer scope or separate method"
        else:
            action_clean = re.sub(r'`([^`]+)`', r'\1', action)
            problem = f"Missing: {action_clean}"
            solution = action_clean
        
        return ('missing', problem, solution)
    
    def _parse_consequence_pattern(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """Parse 'this causes X' / 'this will Y' pattern."""
        
        # Extract the consequence
        match = re.search(r'(?:cause|causes|may cause|will) (.+?)(?:\.|Consider|$)', text, re.IGNORECASE)
        if not match:
            return ('wrong_pattern', '', '')
        
        consequence = match.group(1).strip()
        
        # Extract the suggestion
        suggestion = ''
        if 'consider' in text.lower():
            sug_match = re.search(r'consider (.+?)(?:\.|$)', text, re.IGNORECASE)
            if sug_match:
                suggestion = sug_match.group(1).strip()
        
        problem = f"Problem: {consequence}"
        solution = suggestion if suggestion else "Avoid this pattern"
        
        return ('wrong_pattern', problem, solution)
    
    def _parse_question_pattern(self, text: str, code_blocks: List[str], concept: str) -> Tuple[str, str, str]:
        """Parse questions that suggest alternatives."""
        
        text_lower = text.lower()
        
        # "Why not X?"
        if 'why not' in text_lower:
            match = re.search(r'why not (.+?)\?', text, re.IGNORECASE)
            if match:
                suggestion = match.group(1).strip()
                return ('refactor', 'Current approach suboptimal', f"Consider {suggestion}")
        
        # "Why do we need X?"
        elif 'why do' in text_lower or 'why are' in text_lower:
            # This is questioning necessity
            return ('unnecessary', 'Unclear why this is needed', 'Reconsider if this is necessary')
        
        # "Can we X?"
        elif 'can we' in text_lower or 'could we' in text_lower:
            match = re.search(r'(?:can|could) (?:we|you) (.+?)\?', text, re.IGNORECASE)
            if match:
                suggestion = match.group(1).strip()
                return ('refactor', 'Alternative approach suggested', suggestion)
        
        return ('unclear', '', '')
    
    def _generate_advice(self, issue_type: str, problem: str, solution: str, concept: str) -> str:
        """Generate final actionable advice for checklist."""
        
        if not problem or not solution:
            return ''
        
        # Format based on issue type
        if issue_type == 'unnecessary':
            if 'parameter' in problem.lower() or 'param' in problem.lower():
                return f"❌ Remove unused parameters (e.g., {solution})"
            elif 'asconsumable' in problem.lower():
                return "❌ Don't use asConsumable() for state values - only for trigger events"
            elif 'test' in problem.lower() and 'fixture' in solution.lower():
                return "❌ Use shared test fixtures instead of creating instances in each test"
            else:
                return f"❌ Remove unnecessary: {problem}"
        
        elif issue_type == 'wrong_pattern':
            if 'instead' in solution.lower():
                return f"✅ {solution}"
            else:
                return f"❌ Avoid {problem} → {solution}"
        
        elif issue_type == 'missing':
            if 'flowable.defer' in solution.lower():
                return "✅ Wrap observables in Flowable.defer to avoid constructor side-effects"
            elif 'alphabetical' in solution.lower():
                return "✅ Maintain alphabetical order for experiments and configurations"
            elif 'extract' in solution.lower():
                return "✅ Extract nested scopes to outer level or separate methods"
            else:
                return f"✅ {solution}"
        
        elif issue_type == 'refactor':
            return f"💡 Consider: {solution}"
        
        else:
            return f"💭 {solution}"
    
    def _calculate_confidence(self, text: str, code_blocks: List[str], issue_type: str) -> float:
        """Calculate confidence in the analysis."""
        confidence = 0.5
        
        # Higher confidence if has code
        if code_blocks:
            confidence += 0.2
        
        # Higher confidence if has explanation
        if 'because' in text.lower() or 'since' in text.lower():
            confidence += 0.15
        
        # Higher confidence if has clear directive
        if issue_type in ['unnecessary', 'wrong_pattern', 'missing']:
            confidence += 0.15
        
        return min(confidence, 1.0)
    
    def group_by_concept(self, analyses: List[CommentAnalysis]) -> Dict[str, List[CommentAnalysis]]:
        """Group analyses by technical concept."""
        from collections import defaultdict
        
        grouped = defaultdict(list)
        for analysis in analyses:
            grouped[analysis.technical_concept].append(analysis)
        
        return dict(grouped)

