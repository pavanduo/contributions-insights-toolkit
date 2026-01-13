# @deprecated - Use AI workflow instead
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
        """Extract and rephrase advice patterns from comment body."""
        advice = []
        
        # Clean the body
        body = self._clean_comment_body(body)
        
        # Extract sentences (split by period, but preserve code)
        sentences = self._split_into_sentences(body)
        
        for sentence in sentences:
            parsed_advice = self._parse_sentence_for_advice(sentence)
            if parsed_advice:
                advice.extend(parsed_advice)
        
        return advice[:5]  # Max 5 per comment
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences, preserving code blocks."""
        # Simple sentence splitting (can be improved)
        sentences = []
        current = ""
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            # If line ends with sentence terminator, it's a complete sentence
            if line[-1] in '.!?':
                current += " " + line
                sentences.append(current.strip())
                current = ""
            else:
                current += " " + line
        
        if current.strip():
            sentences.append(current.strip())
        
        return [s for s in sentences if len(s) > 20]
    
    def _parse_sentence_for_advice(self, sentence: str) -> List[str]:
        """Parse a sentence and extract actionable advice."""
        advice = []
        sentence_lower = sentence.lower()
        
        # First check for domain-specific patterns (Android/Kotlin)
        domain_advice = self._extract_domain_specific(sentence)
        if domain_advice:
            advice.extend(domain_advice)
            return advice
        
        # Pattern 1: "I don't think X" → "Avoid X"
        if "don't think" in sentence_lower or "i think" in sentence_lower:
            advice_item = self._extract_think_pattern(sentence)
            if advice_item:
                advice.append(advice_item)
        
        # Pattern 2: "use X instead of Y"
        elif "use" in sentence_lower and ("instead" in sentence_lower or "rather than" in sentence_lower):
            match = re.search(r'use\s+([^,]+?)\s+(?:instead|rather than)', sentence, re.IGNORECASE)
            if match:
                what_to_use = match.group(1).strip()
                if '`' in what_to_use:
                    what_to_use = re.findall(r'`([^`]+)`', what_to_use)[0] if '`' in what_to_use else what_to_use
                advice.append(f"Use {what_to_use} instead")
        
        # Pattern 3: "should use X" or "could use X"
        elif re.search(r'(?:should|could|might want to|may want to)\s+use', sentence_lower):
            match = re.search(r'(?:should|could|might want to|may want to)\s+use\s+([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                what_to_use = match.group(1).strip()
                advice.append(f"Use {what_to_use}")
        
        # Pattern 4: "avoid X" or "don't use X"
        elif re.search(r'(?:avoid|don\'t use|do not use|never use)', sentence_lower):
            match = re.search(r'(?:avoid|don\'t use|do not use|never use)\s+([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                what_to_avoid = match.group(1).strip()
                # Clean up common prefixes
                what_to_avoid = re.sub(r'^(using|the|a|an)\s+', '', what_to_avoid, flags=re.IGNORECASE)
                advice.append(f"Avoid {what_to_avoid}")
        
        # Pattern 5: "make sure X" / "ensure X"
        elif re.search(r'(?:make sure|ensure|verify|check)\s+(?:that\s+)?', sentence_lower):
            match = re.search(r'(?:make sure|ensure|verify|check)\s+(?:that\s+)?([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                what_to_check = match.group(1).strip()
                advice.append(f"Ensure {what_to_check}")
        
        # Pattern 6: "consider X" - extract more complete action
        elif "consider" in sentence_lower:
            match = re.search(r'consider\s+([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                consideration = match.group(1).strip()
                # Try to make it more actionable
                if consideration.startswith(('using', 'adding', 'moving', 'creating', 'removing')):
                    advice.append(f"Consider {consideration}")
                elif len(consideration.split()) >= 4:  # Only if substantial
                    advice.append(f"Consider {consideration}")
        
        # Filter out low-quality advice
        return [a for a in advice if self._is_quality_advice(a)]
    
    def _is_quality_advice(self, advice: str) -> bool:
        """Check if advice is high quality and actionable."""
        if len(advice) < 30 or len(advice) > 100:
            return False
        
        advice_lower = advice.lower()
        
        # Reject vague/incomplete advice
        bad_patterns = [
            r'^consider:\s+\w+\s+\w+\s+\w+\s*$',  # Too short after "Consider:"
            r'they make sense',
            r'\be\s*$',  # Ends with just 'e' (truncated)
            r'instead\s*$',  # Ends with 'instead' but no specifics
            r'^use xxx',  # Placeholder
            r'happen here',
            r'next week',
        ]
        
        for pattern in bad_patterns:
            if re.search(pattern, advice_lower):
                return False
        
        # Must have some substance (not just "Consider: X" where X is <3 words)
        if advice.startswith('Consider:'):
            content = advice.replace('Consider:', '').strip()
            if len(content.split()) < 4:
                return False
        
        return True
    
    def _extract_domain_specific(self, sentence: str) -> List[str]:
        """Extract domain-specific Android/Kotlin advice."""
        advice = []
        sentence_lower = sentence.lower()
        
        # RxJava patterns
        if 'asconsumable' in sentence_lower:
            if 'don\'t' in sentence_lower or 'avoid' in sentence_lower or 'not' in sentence_lower:
                advice.append("Avoid asConsumable() for state - only use for trigger events")
            else:
                advice.append("Use asConsumable() to convert Observable to Consumable")
        
        if 'flowable.defer' in sentence_lower or 'defer' in sentence_lower:
            if 'dependency' in sentence_lower or 'observable' in sentence_lower:
                advice.append("Use Flowable.defer {} when wrapping dependency observables")
        
        # Testing patterns
        if 'any()' in sentence and ('mock' in sentence_lower or 'test' in sentence_lower):
            if 'avoid' in sentence_lower or 'don\'t' in sentence_lower:
                advice.append("Avoid any() in test mocks - use specific matchers instead")
        
        if 'fakeexperimentsrepository' in sentence_lower or 'fake repository' in sentence_lower:
            advice.append("Use FakeExperimentsRepository instead of mocks in tests")
        
        # Experiment patterns
        if 'overtreatment' in sentence_lower or 'over treatment' in sentence_lower:
            advice.append("Check for experiment overtreatments before logging")
        
        if 'experiment' in sentence_lower and ('log' in sentence_lower or 'exposure' in sentence_lower):
            advice.append("Ensure experiment exposures are properly logged")
        
        # Kotlin patterns
        if '@jvmoverloads' in sentence_lower or 'jvmoverloads' in sentence_lower:
            advice.append("Use @JvmOverloads for Kotlin/Java interoperability")
        
        if 'atomicreference' in sentence_lower:
            advice.append("Use AtomicReference for thread-safe mutable state")
        
        if '@volatile' in sentence_lower or 'volatile' in sentence_lower:
            advice.append("Use @Volatile for shared mutable state across threads")
        
        # Android patterns
        if 'registerforactivityresult' in sentence_lower:
            advice.append("Use registerForActivityResult() instead of deprecated startActivityForResult()")
        
        if 'singleton' in sentence_lower and ('don\'t' in sentence_lower or 'avoid' in sentence_lower):
            advice.append("Avoid Singleton pattern if class has no local state")
        
        # Code organization
        if 'group' in sentence_lower and ('field' in sentence_lower or 'variable' in sentence_lower):
            advice.append("Group related fields/variables together for better readability")
        
        return advice
    
    def _extract_think_pattern(self, sentence: str) -> str:
        """Extract advice from 'I think' or 'I don't think' patterns."""
        sentence_lower = sentence.lower()
        
        # "I don't think you need X" → "Avoid unnecessary X"
        if "don't think" in sentence_lower and "need" in sentence_lower:
            match = re.search(r'don\'t think.*?need\s+([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                what = match.group(1).strip()
                # Extract code references if present
                if '`' in what:
                    code = re.findall(r'`([^`]+)`', what)
                    if code:
                        return f"Avoid unnecessary {code[0]}"
                return f"Avoid unnecessary {what}"
        
        # "I think you should X" → "X"
        elif "think" in sentence_lower and "should" in sentence_lower:
            match = re.search(r'should\s+([^.,!?]+)', sentence, re.IGNORECASE)
            if match:
                what = match.group(1).strip()
                return f"Consider: {what}"
        
        # "I think X would be better" → "Consider X"
        elif "think" in sentence_lower and ("better" in sentence_lower or "clearer" in sentence_lower):
            match = re.search(r'think\s+([^.,!?]+?)\s+(?:would be|is)\s+(?:better|clearer)', sentence, re.IGNORECASE)
            if match:
                what = match.group(1).strip()
                return f"Consider {what}"
        
        return None
    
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

