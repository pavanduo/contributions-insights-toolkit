"""Comment categorization logic (≤100 lines)."""
from typing import List, Dict, Any, Tuple
from collections import defaultdict
from .confidence_scorer import ConfidenceScorer
from .category_config import CATEGORIES


class CommentCategorizer:
    """Categorizes comments into review categories."""
    
    def __init__(self):
        self.scorer = ConfidenceScorer()
    
    def categorize_all(self, comments) -> Any:
        """Categorize all comments."""
        categorized = defaultdict(list)
        category_stats = defaultdict(lambda: {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
        self._process_comments(comments, categorized, category_stats)
        return categorized, category_stats
    
    def _build_category_entry(self, comment, result) -> Any:
        """Build category entry for comment."""
        return {'comment': comment, 'score': result['score'], 'confidence': result['confidence'], 'patterns': result['patterns'], 'alternates': result['alternates']}

    def _process_single_comment(self, comment, categorized, category_stats) -> Any:
        """Process single comment."""
        body = comment.get('body') or comment.get('comment_body', '')
        if body and len(body.strip()) >= 10:
            result = self._find_best_category(body)
            categorized[result['category']].append(self._build_category_entry(comment, result))
            category_stats[result['category']][result['confidence'].lower()] += 1

    def _process_comments(self, comments, categorized, category_stats) -> Any:
        """Process each comment for categorization."""
        for comment in comments:
            self._process_single_comment(comment, categorized, category_stats)
    
    def _find_best_category(self, body) -> Any:
        """Find best category match."""
        best = self._init_best_match()
        all_matches = self._score_all_categories(body, best)
        return self._build_result(best, all_matches)
    
    def _init_best_match(self) -> Any:
        """Initialize best match container."""
        return {'category': 'Needs Manual Review', 'score': 0, 'confidence': 'NONE', 'patterns': []}
    
    def _score_all_categories(self, body, best) -> Any:
        """Score body against all categories."""
        all_matches = []
        for category, definition in CATEGORIES.items():
            score, confidence, patterns = self.scorer.calculate_score(body, definition)
            if score > 0:
                all_matches.append({'category': category, 'score': score, 'confidence': confidence})
            if score > best['score']:
                best.update({'score': score, 'category': category, 'confidence': confidence, 'patterns': patterns})
        return all_matches
    
    def _build_result(self, best, all_matches) -> Any:
        """Build final result with alternates."""
        all_matches.sort(key=lambda m: m['score'], reverse=True)
        alternates = all_matches[1:3] if len(all_matches) > 1 else []
        return {
            'category': best['category'],
            'score': best['score'],
            'confidence': best['confidence'],
            'patterns': best['patterns'],
            'alternates': alternates
        }
