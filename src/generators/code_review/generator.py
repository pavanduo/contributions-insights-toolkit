"""Code Review Analysis Generator"""
from pathlib import Path
from typing import List, Dict
from collections import defaultdict
from .confidence_scorer import ConfidenceScorer
from .category_config import CATEGORIES

class CodeReviewAnalysisGenerator:
    """Generates code review analysis from comments."""
    
    def __init__(self):
        self.scorer = ConfidenceScorer()
    
    def generate_analysis(self, username: str, cleaned_comments: List[Dict], output_dir: str) -> str:
        """Generate comprehensive code review analysis. SLAP: prepare, generate, save."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        categorized, stats = self._categorize_all(cleaned_comments)
        return self._generate_and_save_html(username, categorized, stats, len(cleaned_comments), output_path)
    
    def _generate_and_save_html(self, username, categorized, stats, total, output_path):
        """Generate and save HTML."""
        html = self._generate_html(username, categorized, stats, total)
        index_file = output_path / f'{username}_code_review_analysis.html'
        index_file.write_text(html, encoding='utf-8')
        return str(index_file)
    
    def _categorize_all(self, comments: List[Dict]) -> tuple:
        """Categorize all comments. SLAP: init then process."""
        categorized = defaultdict(list)
        category_stats = defaultdict(lambda: {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
        self._process_comments(comments, categorized, category_stats)
        return categorized, category_stats
    
    def _process_comments(self, comments, categorized, category_stats):
        """Process each comment for categorization."""
        for comment in comments:
            body = comment.get('body') or comment.get('comment_body', '')
            if body and len(body.strip()) >= 10:
                category, score, confidence, patterns, alternates = self._find_best_category(body)
                categorized[category].append({'comment': comment, 'score': score, 'confidence': confidence, 'patterns': patterns, 'alternates': alternates})
                category_stats[category][confidence.lower()] += 1
    
    def _find_best_category(self, body: str) -> tuple:
        """Find best category match. SLAP: init, score all, extract best."""
        best = self._init_best_match()
        all_matches = self._score_all_categories(body, best)
        return self._extract_best_with_alternates(best, all_matches)
    
    def _init_best_match(self):
        """Initialize best match container."""
        return {'category': 'Needs Manual Review', 'score': 0, 'confidence': 'NONE', 'patterns': []}
    
    def _score_all_categories(self, body, best):
        """Score body against all categories."""
        all_matches = []
        for category, definition in CATEGORIES.items():
            score, confidence, patterns = self.scorer.calculate_score(body, definition)
            if score > 0:
                all_matches.append({'category': category, 'score': score, 'confidence': confidence})
            if score > best['score']:
                best.update({'score': score, 'category': category, 'confidence': confidence, 'patterns': patterns})
        return all_matches
    
    def _extract_best_with_alternates(self, best, all_matches):
        """Extract best match with alternates."""
        all_matches.sort(key=lambda m: m['score'], reverse=True)
        alternates = all_matches[1:3] if len(all_matches) > 1 else []
        return best['category'], best['score'], best['confidence'], best['patterns'], alternates
    
    def _generate_html(self, username, categorized, category_stats, total_comments):
        """Generate HTML - placeholder for now."""
        return f"<html><body><h1>Code Review Analysis for {username}</h1><p>{total_comments} comments categorized</p></body></html>"
