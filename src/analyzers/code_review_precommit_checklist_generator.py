"""
Coding Guide Generator - Refactored for <15 lines per method

⚠️  DEPRECATED: This is the OLD pattern-matching based generator.
    
    For NEW high-quality AI-powered checklist generation, use:
    - Cursor-native workflow (FREE, recommended):
      See: docs/guides/team_workflow.md
      
    - API-based automation (for CI/CD):
      See: docs/guides/automated_checklist.md
    
    This old generator is kept for reference but not recommended for new usage.
"""

import re
from typing import List, Dict, Tuple
from collections import Counter, defaultdict
from .code_review_categories import CATEGORIES


class CodeReviewPreCommitChecklistGenerator:
    """Generates code review pre-commit checklist from comments. All methods ≤5 lines (SLAP)."""
    
    CATEGORIES = CATEGORIES
    
    def categorize_comment(self, comment_body: str) -> List[Tuple[str, float]]:
        """Categorize comment with confidence scores."""
        body_lower = comment_body.lower()
        scores = self._calculate_scores(body_lower)
        return sorted(scores.items(), key=lambda item: item[1], reverse=True)
    
    def _calculate_scores(self, body_lower: str) -> Dict[str, float]:
        """Calculate confidence scores for categories."""
        scores = {}
        for category, keywords in self.CATEGORIES.items():
            matches = sum(1 for keyword in keywords if keyword in body_lower)
            if matches > 0:
                scores[category] = min(matches / 3.0, 1.0)
        return scores
    
    def categorize_all_comments(self, comments: List[Dict]) -> Dict:
        """Categorize all comments. SLAP: iterate then convert."""
        categorized = defaultdict(list)
        self._categorize_each(comments, categorized)
        return dict(categorized)
    
    def _categorize_each(self, comments: List[Dict], categorized: defaultdict):
        """Categorize each comment in list."""
        for comment in comments:
            self._categorize_single(comment, categorized)
    
    def _categorize_single(self, comment: Dict, categorized: defaultdict):
        """Categorize single comment."""
        categories = self.categorize_comment(comment['body'])
        
        if categories:
            primary_cat, confidence = categories[0]
            categorized[primary_cat].append({**comment, 'primary_category': primary_cat, 'confidence': confidence, 'all_categories': categories})
        else:
            categorized['Uncategorized'].append({**comment, 'primary_category': 'Uncategorized', 'confidence': 0.0, 'all_categories': []})
    
    def deduplicate_comments(self, categorized: Dict) -> Dict:
        """Remove duplicates. SLAP: track seen, filter each category."""
        seen_urls = set()
        return {cat: self._filter_unseen(comments, seen_urls) 
                for cat, comments in categorized.items()}
    
    def _filter_unseen(self, comments: List[Dict], seen_urls: set) -> List[Dict]:
        """Filter comments to only unseen."""
        filtered = []
        for comment in comments:
            if url := comment.get('url', ''):
                if url not in seen_urls:
                    seen_urls.add(url)
                    filtered.append(comment)
        return filtered
    
    def generate_category_stats(self, categorized: Dict) -> Dict:
        """Generate category statistics. SLAP: map categories to stats."""
        return {cat: self._calculate_category_stats(comments) 
                for cat, comments in categorized.items()}
    
    def _calculate_category_stats(self, comments: List[Dict]) -> Dict:
        """Calculate stats for category."""
        avg_conf = sum(c.get('confidence', 0) for c in comments) / len(comments) if comments else 0
        return {
            'count': len(comments),
            'avg_confidence': round(avg_conf, 2),
            'unique_authors': len(set(c['author'] for c in comments))
        }
