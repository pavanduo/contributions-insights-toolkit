"""Confidence Scoring - All methods ≤ 15 lines"""
from typing import Any, Dict, List, Optional, Tuple
import re

class ConfidenceScorer:
    """Scores comment categorization confidence. All methods ≤5 lines (SLAP)."""
    
    @staticmethod
    def calculate_score(comment_body: str, category_def: dict) -> tuple:
        """Calculate confidence score. SLAP: lower, score, determine."""
        body_lower = comment_body.lower()
        score, matched = ConfidenceScorer._score_all_patterns(body_lower, category_def)
        return score, ConfidenceScorer._determine_confidence(score), matched
    
    @staticmethod
    def _score_all_patterns(body_lower: str, category_def: Dict) -> tuple:
        """Score both strong and weak patterns."""
        score, matched = ConfidenceScorer._score_strong_patterns(body_lower, category_def)
        score_delta, weak_matches = ConfidenceScorer._score_weak_patterns(body_lower, category_def)
        return score + score_delta, matched + weak_matches
    
    @staticmethod
    def _score_strong_patterns(body_lower: str, category_def: Dict) -> tuple:
        """Score strong pattern matches."""
        score, matched = 0, []
        for pattern in category_def.get('strong', []):
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 15
                matched.append((pattern, 15, 'strong'))
        return score, matched
    
    @staticmethod
    def _score_weak_patterns(body_lower: str, category_def: Dict) -> tuple:
        """Score weak patterns. Uncle Bob: pure function, 2 params."""
        score_delta = 0
        matches = []
        for pattern in category_def.get('weak', []):
            if re.search(pattern, body_lower, re.IGNORECASE):
                score_delta += 3
                matches.append((pattern, 3, 'weak'))
        return score_delta, matches
    
    @staticmethod
    def _determine_confidence(score: int) -> str:
        """Determine confidence level."""
        if score >= 15:
            return 'HIGH'
        elif score >= 8:
            return 'MEDIUM'
        elif score > 0:
            return 'LOW'
        return 'NONE'
