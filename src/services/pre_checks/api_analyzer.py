# @deprecated - Use AI workflow instead
#!/usr/bin/env python3
"""
Claude Analyzer - Uses Claude API to perform deep semantic analysis of code review comments.

This module provides the core intelligence for extracting high-quality, actionable advice
from code review comments and their associated code context.
"""

import json
import os
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class AnalyzedAdvice:
    """High-quality advice item extracted by Claude."""
    category: str
    title: str
    what: str
    where: str
    why: str
    how: str
    confidence: str  # HIGH, MEDIUM, LOW
    code_example: Optional[str] = None
    source_prs: List[int] = None
    occurrence_count: int = 1
    
    def __post_init__(self):
        if self.source_prs is None:
            self.source_prs = []


class ClaudeAnalyzer:
    """
    Analyzes code review comments using Claude's deep semantic understanding.
    
    This replaces pattern-matching approaches with true AI-powered analysis.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Claude analyzer.
        
        Args:
            api_key: Anthropic API key. If None, looks for ANTHROPIC_API_KEY env var.
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not set. Either pass api_key or set environment variable."
            )
    
    def analyze_forest(
        self, 
        pr_number: int,
        file_path: str,
        comments: List[Dict],
        code_context: str
    ) -> List[AnalyzedAdvice]:
        """
        Analyze a "forest" (discussion with multiple comments on same code).
        
        Args:
            pr_number: PR number
            file_path: File path being discussed
            comments: List of comment dicts with 'comment_text', 'author', etc.
            code_context: Associated code snippet
            
        Returns:
            List of AnalyzedAdvice items extracted from this discussion
        """
        prompt = self._build_forest_prompt(pr_number, file_path, comments, code_context)
        
        # Call Claude API
        response = self._call_claude_api(prompt)
        
        # Parse response into AnalyzedAdvice objects
        advice_items = self._parse_advice_response(response, pr_number)
        
        return advice_items
    
    def analyze_single_path(
        self,
        pr_number: int,
        file_path: str,
        comment: Dict,
        code_context: str
    ) -> Optional[AnalyzedAdvice]:
        """
        Analyze a single standalone comment.
        
        Args:
            pr_number: PR number
            file_path: File path
            comment: Comment dict
            code_context: Associated code snippet
            
        Returns:
            AnalyzedAdvice if actionable, None if too generic/trivial
        """
        prompt = self._build_single_path_prompt(pr_number, file_path, comment, code_context)
        
        response = self._call_claude_api(prompt)
        
        advice_items = self._parse_advice_response(response, pr_number)
        
        return advice_items[0] if advice_items else None
    
    def _build_forest_prompt(
        self, 
        pr_number: int, 
        file_path: str, 
        comments: List[Dict], 
        code_context: str
    ) -> str:
        """Build prompt for forest analysis."""
        comment_text = "\n".join([
            f"{i+1}. {c['comment_text']}" 
            for i, c in enumerate(comments)
        ])
        
        return f"""You are analyzing a CODE REVIEW DISCUSSION for the Duolingo Android project.

**Context:**
- PR #{pr_number}
- File: {file_path}
- {len(comments)} comments discussing the same code

**Comments:**
{comment_text}

**Code Context:**
```
{code_context[:2000]}
```

**Your Task:**
Extract HIGH-QUALITY, ACTIONABLE advice from this discussion at the "Flowable.defer {{}}" standard.

For each advice item, provide:
1. **CATEGORY**: Choose from: RxJava & Reactive Patterns, Architecture & Separation of Concerns, Experiments & A/B Testing, Testing, Kotlin Idioms, Naming & Documentation, Android & UI, Resource Management, Code Quality, Code Organization, UI/UX, Security, Lint Rules
2. **TITLE**: Concise, actionable title (e.g., "Wrap dependency observables in Flowable.defer {{}} to delay execution")
3. **WHAT**: What pattern/issue/problem is this about?
4. **WHERE**: Where does this occur in code?
5. **WHY**: Why does this matter? What's the impact?
6. **HOW**: How to fix it? Concrete solution.
7. **CONFIDENCE**: HIGH (bug/critical), MEDIUM (best practice), LOW (nit/preference)
8. **CODE_EXAMPLE**: Optional - show before/after if relevant

**Output Format (JSON):**
```json
[
  {{
    "category": "...",
    "title": "...",
    "what": "...",
    "where": "...",
    "why": "...",
    "how": "...",
    "confidence": "HIGH|MEDIUM|LOW",
    "code_example": "optional kotlin code example"
  }}
]
```

**Quality Standard:**
- Extract the ESSENCE, not just copy comment text
- Be SPECIFIC - no vague advice
- Focus on ACTIONABLE patterns others can apply
- If discussion is just "LGTM" or trivial, return []

Return ONLY valid JSON, no other text.
"""
    
    def _build_single_path_prompt(
        self,
        pr_number: int,
        file_path: str,
        comment: Dict,
        code_context: str
    ) -> str:
        """Build prompt for single path analysis."""
        return f"""You are analyzing a SINGLE CODE REVIEW COMMENT for the Duolingo Android project.

**Context:**
- PR #{pr_number}
- File: {file_path}

**Comment:**
{comment['comment_text']}

**Code Context:**
```
{code_context[:2000]}
```

**Your Task:**
Extract HIGH-QUALITY, ACTIONABLE advice if this comment contains a reusable pattern.

If this is just a trivial nit (e.g., "alphabetize", "rename this"), return [].
If this contains a meaningful pattern others should follow, extract it at "Flowable.defer {{}}" quality standard.

Provide:
1. **CATEGORY**: Choose from: RxJava & Reactive Patterns, Architecture & Separation of Concerns, Experiments & A/B Testing, Testing, Kotlin Idioms, Naming & Documentation, Android & UI, Resource Management, Code Quality, Code Organization, UI/UX, Security, Lint Rules
2. **TITLE**: Concise, actionable title
3. **WHAT**: What pattern/issue/problem?
4. **WHERE**: Where does this occur?
5. **WHY**: Why does it matter?
6. **HOW**: How to fix it?
7. **CONFIDENCE**: HIGH (bug/critical), MEDIUM (best practice), LOW (nit/preference)
8. **CODE_EXAMPLE**: Optional kotlin example

**Output Format (JSON):**
```json
[
  {{
    "category": "...",
    "title": "...",
    "what": "...",
    "where": "...",
    "why": "...",
    "how": "...",
    "confidence": "HIGH|MEDIUM|LOW",
    "code_example": "optional"
  }}
]
```

Return ONLY valid JSON (even if empty []), no other text.
"""
    
    def _call_claude_api(self, prompt: str) -> str:
        """
        Call Claude API with the prompt.
        
        Args:
            prompt: Analysis prompt
            
        Returns:
            Claude's response text
        """
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            # Deterministic API call with locked parameters
            message = client.messages.create(
                model="claude-sonnet-4-20250514",  # Locked version for reproducibility
                max_tokens=4096,
                temperature=0,  # Greedy decoding (always pick highest probability token)
                top_p=1.0,  # No nucleus sampling
                top_k=1,  # Always pick top token
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return message.content[0].text
        
        except ImportError:
            raise ImportError(
                "anthropic package not installed. Run: pip install anthropic"
            )
        except Exception as e:
            raise RuntimeError(f"Claude API call failed: {e}")
    
    def _parse_advice_response(self, response: str, pr_number: int) -> List[AnalyzedAdvice]:
        """
        Parse Claude's JSON response into AnalyzedAdvice objects.
        
        Args:
            response: Claude's JSON response
            pr_number: PR number for source tracking
            
        Returns:
            List of AnalyzedAdvice objects
        """
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_text = response.strip()
            if json_text.startswith("```"):
                json_text = json_text.split("```")[1]
                if json_text.startswith("json"):
                    json_text = json_text[4:]
            
            items = json.loads(json_text)
            
            advice_list = []
            for item in items:
                advice = AnalyzedAdvice(
                    category=item['category'],
                    title=item['title'],
                    what=item['what'],
                    where=item['where'],
                    why=item['why'],
                    how=item['how'],
                    confidence=item['confidence'],
                    code_example=item.get('code_example'),
                    source_prs=[pr_number]
                )
                advice_list.append(advice)
            
            return advice_list
        
        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse Claude response as JSON: {e}")
            print(f"Response: {response[:500]}")
            return []
        except Exception as e:
            print(f"⚠️  Error parsing advice: {e}")
            return []


def deduplicate_advice(advice_items: List[AnalyzedAdvice]) -> List[AnalyzedAdvice]:
    """
    Deduplicate advice items by grouping similar advice.
    
    Similar advice is merged by:
    - Combining source_prs
    - Summing occurrence_count
    - Keeping the most detailed why/how
    
    Args:
        advice_items: List of advice items from multiple analyses
        
    Returns:
        Deduplicated list with occurrence counts (sorted deterministically)
    """
    # Group by (category, title) - assumes similar advice has similar titles
    grouped = {}
    
    for item in advice_items:
        key = (item.category, item.title)
        
        if key not in grouped:
            grouped[key] = item
        else:
            # Merge
            existing = grouped[key]
            existing.source_prs.extend(item.source_prs)
            existing.source_prs = sorted(set(existing.source_prs))
            existing.occurrence_count += 1
            
            # Keep longer explanations (deterministic: always same choice)
            if len(item.why) > len(existing.why):
                existing.why = item.why
            if len(item.how) > len(existing.how):
                existing.how = item.how
    
    # Sort by (category, title) for deterministic output order
    return sorted(grouped.values(), key=lambda x: (x.category, x.title))
