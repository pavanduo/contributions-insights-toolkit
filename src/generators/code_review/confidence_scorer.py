"""Confidence Scoring for Comment Categorization"""
import re

class ConfidenceScorer:
    """Scores comment categorization confidence."""
    
    @staticmethod
    def calculate_score(comment_body: str, category_def: dict) -> tuple:
        """Calculate confidence score."""
        body_lower = comment_body.lower()
        score, matched = 0, []
        
        for pattern in category_def['strong']:
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 15
                matched.append((pattern, 15, 'strong'))
        
        for pattern in category_def['weak']:
            if re.search(pattern, body_lower, re.IGNORECASE):
                score += 3
                matched.append((pattern, 3, 'weak'))
        
        confidence = 'HIGH' if score >= 15 else 'MEDIUM' if score >= 8 else 'LOW' if score > 0 else 'NONE'
        return score, confidence, matched
