"""Confidence Scoring - All methods ≤ 15 lines"""
import re

class ConfidenceScorer:
    """Scores comment categorization confidence."""
    
    @staticmethod
    def calculate_score(comment_body: str, category_def: dict) -> tuple:
        """Calculate confidence score - refactored."""
        body_lower = comment_body.lower()
        score, matched = ConfidenceScorer._score_strong_patterns(body_lower, category_def)
        score, matched = ConfidenceScorer._score_weak_patterns(body_lower, category_def, score, matched)
        confidence = ConfidenceScorer._determine_confidence(score)
        return score, confidence, matched
    
    @staticmethod
    def _score_strong_patterns(body_lower, category_def):
        """Score strong pattern matches."""
        score, matched = 0, []
        for pattern in category_def.get('strong', []):
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 15
                matched.append((pattern, 15, 'strong'))
        return score, matched
    
    @staticmethod
    def _score_weak_patterns(body_lower, category_def, score, matched):
        """Score weak pattern matches."""
        for pattern in category_def.get('weak', []):
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 3
                matched.append((pattern, 3, 'weak'))
        return score, matched
    
    @staticmethod
    def _determine_confidence(score):
        """Determine confidence level."""
        if score >= 15:
            return 'HIGH'
        elif score >= 8:
            return 'MEDIUM'
        elif score > 0:
            return 'LOW'
        return 'NONE'
