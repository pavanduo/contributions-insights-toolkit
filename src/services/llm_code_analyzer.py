"""
LLM-Based Code Review Analyzer.

Uses Claude API to deeply understand code review comments and extract
high-quality, actionable advice.
"""
import os
import json
from typing import Optional, Tuple, Dict
from anthropic import Anthropic


class LLMCodeAnalyzer:
    """Analyzes code review comments using Claude AI."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Anthropic API key."""
        self.api_key = api_key or os.environ.get('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found. "
                "Set it via environment variable or pass to constructor."
            )
        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def analyze_single_comment(
        self,
        comment_text: str,
        code_snippet: str,
        file_path: str = "",
        pr_title: str = ""
    ) -> Optional[Dict]:
        """
        Analyze a single comment with its code context.
        
        Returns:
            Dict with keys: advice, what, why, how, category, confidence
        """
        prompt = self._build_single_comment_prompt(
            comment_text, code_snippet, file_path, pr_title
        )
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.1,  # Low temperature for consistency
                messages=[{"role": "user", "content": prompt}]
            )
            
            # Parse response
            result = self._parse_response(response.content[0].text)
            return result
            
        except Exception as e:
            print(f"   ⚠️  LLM analysis failed: {e}")
            return None
    
    def analyze_discussion(
        self,
        comments: list[Tuple[str, str]],  # [(reviewer, comment_text), ...]
        code_snippet: str,
        file_path: str = "",
        pr_title: str = ""
    ) -> Optional[Dict]:
        """
        Analyze a discussion (forest) - multiple comments on same code.
        
        Synthesizes multiple viewpoints into ONE coherent advice.
        """
        prompt = self._build_discussion_prompt(
            comments, code_snippet, file_path, pr_title
        )
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1200,
                temperature=0.1,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result = self._parse_response(response.content[0].text)
            return result
            
        except Exception as e:
            print(f"   ⚠️  LLM discussion analysis failed: {e}")
            return None
    
    def _build_single_comment_prompt(
        self,
        comment: str,
        code: str,
        file_path: str,
        pr_title: str
    ) -> str:
        """Build prompt for single comment analysis."""
        return f"""You are an expert code reviewer analyzing Android/Kotlin code reviews for Duolingo.

**Context:**
- File: {file_path or "N/A"}
- PR Title: {pr_title or "N/A"}

**Code Being Reviewed:**
```
{code[:500]}  
```

**Reviewer Comment:**
"{comment}"

**Your Task:**
Analyze this code review comment deeply and extract actionable advice for a pre-commit checklist.

**Requirements:**
1. Understand WHAT code pattern/issue is being discussed
2. Understand WHY it's a problem or needs attention
3. Extract HOW to fix/improve it (actionable advice)
4. Categorize the advice (RxJava, Kotlin, Testing, Architecture, etc.)
5. Assess confidence (HIGH/MEDIUM/LOW)

**Example of HIGH-QUALITY output:**

ADVICE: Wrap dependency calls in Flowable.defer {{}} to delay execution until subscription time
WHAT: Observable chain calling dependency methods in constructor/field initialization
WHY: Dependencies are invoked immediately during construction instead of waiting for subscription
HOW: Wrap dependency calls in Flowable.defer {{}} to delay execution until subscription time
CATEGORY: RxJava & Reactive Patterns
CONFIDENCE: HIGH

**Now analyze the comment above and respond in this EXACT format:**

ADVICE: [One clear, actionable sentence]
WHAT: [What code pattern/issue]
WHY: [Why it matters]
HOW: [How to fix it]
CATEGORY: [One of: RxJava & Reactive Patterns, Kotlin Idioms, Testing Strategy, Architecture & Code Structure, Logic & Correctness, Naming & Code Clarity, Experiments & A/B Testing, Android Lifecycle, Performance, Code Style, General Code Quality]
CONFIDENCE: [HIGH/MEDIUM/LOW]"""
    
    def _build_discussion_prompt(
        self,
        comments: list[Tuple[str, str]],
        code: str,
        file_path: str,
        pr_title: str
    ) -> str:
        """Build prompt for discussion (forest) analysis."""
        # Format comments
        formatted_comments = "\n\n".join(
            f"**{reviewer}**: \"{comment}\""
            for reviewer, comment in comments
        )
        
        return f"""You are an expert code reviewer analyzing Android/Kotlin code reviews for Duolingo.

**Context:**
- File: {file_path or "N/A"}
- PR Title: {pr_title or "N/A"}

**Code Being Reviewed:**
```
{code[:500]}
```

**Discussion Thread ({len(comments)} comments):**
{formatted_comments}

**Your Task:**
This is a DISCUSSION with multiple comments on the same code. Synthesize these viewpoints into ONE coherent piece of advice for a pre-commit checklist.

Look for:
- Consensus among reviewers
- Different perspectives on the same issue
- Evolution of understanding through discussion
- The ESSENCE of what needs to change

**Example of HIGH-QUALITY synthesis:**

If comments discuss:
- "I don't think we need this param"
- "Yeah, it's always the same fakeRepo"
- "Let's make it a global variable"

→ SYNTHESIZE TO:
ADVICE: Extract shared test dependencies to class-level singleton instead of passing as constructor parameters
WHAT: Test dependency passed as parameter but always instantiated identically in every test
WHY: Duplicated initialization increases maintenance burden and obscures test intent
HOW: Move shared test dependencies (e.g., FakeRepository) to companion object singleton
CATEGORY: Testing Strategy
CONFIDENCE: HIGH

**Now synthesize the discussion above and respond in this EXACT format:**

ADVICE: [One clear, actionable sentence synthesizing the discussion]
WHAT: [What code pattern/issue the discussion reveals]
WHY: [Why it matters - consensus from discussion]
HOW: [How to fix it - agreed solution]
CATEGORY: [One of: RxJava & Reactive Patterns, Kotlin Idioms, Testing Strategy, Architecture & Code Structure, Logic & Correctness, Naming & Code Clarity, Experiments & A/B Testing, Android Lifecycle, Performance, Code Style, General Code Quality]
CONFIDENCE: [HIGH/MEDIUM/LOW]"""
    
    def _parse_response(self, response_text: str) -> Optional[Dict]:
        """Parse LLM response into structured dict."""
        try:
            lines = response_text.strip().split('\n')
            result = {}
            
            for line in lines:
                line = line.strip()
                if line.startswith('ADVICE:'):
                    result['advice'] = line[7:].strip()
                elif line.startswith('WHAT:'):
                    result['what'] = line[5:].strip()
                elif line.startswith('WHY:'):
                    result['why'] = line[4:].strip()
                elif line.startswith('HOW:'):
                    result['how'] = line[4:].strip()
                elif line.startswith('CATEGORY:'):
                    result['category'] = line[9:].strip()
                elif line.startswith('CONFIDENCE:'):
                    result['confidence'] = line[11:].strip()
            
            # Validate we got all fields
            required = ['advice', 'what', 'why', 'how', 'category', 'confidence']
            if all(k in result for k in required):
                return result
            else:
                print(f"   ⚠️  Incomplete LLM response. Got: {list(result.keys())}")
                return None
                
        except Exception as e:
            print(f"   ⚠️  Failed to parse LLM response: {e}")
            return None
