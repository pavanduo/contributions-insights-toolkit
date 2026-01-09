"""
Pre-Commit Checklist Generator
Extracts actual mistakes from code review history to create actionable checklist.
"""

import re
from typing import Dict, List, Set
from collections import defaultdict


class ChecklistGenerator:
    """Generates pre-commit checklist from actual code review feedback."""
    
    def generate_checklist_from_comments(self, categorized_comments: Dict[str, List[Dict]]) -> Dict[str, List[str]]:
        """
        Extract actionable checklist items from categorized comments.
        
        Args:
            categorized_comments: Dict mapping category -> list of comment dicts
            
        Returns:
            Dict mapping category -> list of checklist items
        """
        checklist = {}
        
        for category, comments in categorized_comments.items():
            if not comments or len(comments) < 2:  # Skip categories with <2 comments
                continue
            
            items = self._extract_checklist_items(comments, category)
            if items:
                checklist[category] = items
        
        return checklist
    
    def _extract_checklist_items(self, comments: List[Dict], category: str) -> List[str]:
        """Extract actionable items from comments in a category."""
        items = []
        seen_patterns = set()
        
        # Sample up to 50 comments
        sample_comments = comments[:50]
        
        for comment_data in sample_comments:
            comment = comment_data.get('comment', {})
            body = comment.get('body', '')
            
            if not body or len(body) < 20:
                continue
            
            # Extract actionable advice
            extracted = self._extract_advice_patterns(body)
            
            for advice in extracted:
                # Normalize and deduplicate
                normalized = advice.lower().strip()
                if normalized not in seen_patterns and len(advice) > 15:
                    items.append(f"❌ {advice}")
                    seen_patterns.add(normalized)
                    
                    if len(items) >= 10:  # Max 10 items per category
                        break
            
            if len(items) >= 10:
                break
        
        return items
    
    def _extract_advice_patterns(self, body: str) -> List[str]:
        """Extract advice patterns from comment body."""
        advice = []
        
        # Clean the body
        body = self._clean_comment_body(body)
        
        # Pattern 1: "use X" / "should use X"
        patterns_use = [
            r'(?:should|must|need to|have to)\s+use\s+([^.!?\n]+)',
            r'use\s+`([^`]+)`',
            r'use\s+([A-Z][a-zA-Z0-9_.(){}]+)',
        ]
        
        for pattern in patterns_use:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                advice.append(f"Use {match.strip()}")
        
        # Pattern 2: "avoid X" / "don't X"
        patterns_avoid = [
            r'(?:avoid|don\'t|do not|never)\s+(?:use|using)?\s*([^.!?\n]+)',
            r'(?:should not|shouldn\'t|must not|mustn\'t)\s+([^.!?\n]+)',
        ]
        
        for pattern in patterns_avoid:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                clean = match.strip()
                if len(clean) < 80 and not clean.startswith(('be', 'have', 'this', 'that')):
                    advice.append(f"Avoid {clean}")
        
        # Pattern 3: "check X" / "verify X"
        patterns_check = [
            r'(?:check|verify|ensure|make sure)\s+(?:that\s+)?([^.!?\n]+)',
        ]
        
        for pattern in patterns_check:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                clean = match.strip()
                if len(clean) < 80 and len(clean) > 10:
                    advice.append(f"Check {clean}")
        
        # Pattern 4: Questions (common review patterns)
        patterns_question = [
            r'(?:have you|did you|can you|could you)\s+([^?]+)\?',
            r'(?:why not|why don\'t you)\s+([^?]+)\?',
        ]
        
        for pattern in patterns_question:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                clean = match.strip()
                if len(clean) < 80 and len(clean) > 10:
                    advice.append(f"Did you {clean}?")
        
        # Pattern 5: "Consider X"
        patterns_consider = [
            r'consider\s+([^.!?\n]+)',
            r'(?:might want to|may want to)\s+([^.!?\n]+)',
        ]
        
        for pattern in patterns_consider:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                clean = match.strip()
                if len(clean) < 80 and len(clean) > 10:
                    advice.append(f"Consider {clean}")
        
        return advice[:5]  # Max 5 per comment
    
    def _clean_comment_body(self, body: str) -> str:
        """Clean comment body for pattern extraction."""
        # Remove code blocks
        body = re.sub(r'```[\s\S]*?```', '', body)
        # Remove inline code
        body = re.sub(r'`[^`]+`', lambda m: m.group(0), body)  # Keep for pattern matching
        # Remove URLs
        body = re.sub(r'https?://[^\s]+', '', body)
        # Remove markdown headers
        body = re.sub(r'^#+\s+', '', body, flags=re.MULTILINE)
        
        return body

