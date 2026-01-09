"""Code Review Analysis Generator"""
from pathlib import Path
from typing import List, Dict, Any, Tuple
from collections import defaultdict
from src.domain.models.review_generation_request import ReviewGenerationRequest
from .confidence_scorer import ConfidenceScorer
from .category_config import CATEGORIES

class CodeReviewAnalysisGenerator:
    """Generates code review analysis from comments."""
    
    def __init__(self) -> None:
        self.scorer = ConfidenceScorer()
    
    def generate_analysis(self, username: str, cleaned_comments: List[Dict], output_dir: str) -> str:
        """Generate comprehensive code review analysis. SLAP: prepare, generate, save."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        categorized, stats = self._categorize_all(cleaned_comments)
        request = ReviewGenerationRequest(username, categorized, stats, len(cleaned_comments), str(output_path))
        return self._generate_and_save_html(request)
    
    def _generate_and_save_html(self, request: ReviewGenerationRequest) -> str:
        """Generate and save HTML. Uncle Bob: request object groups 5 params."""
        html = self._generate_html(request.username, request.categorized, request.category_stats, request.total_comments)
        index_file = Path(request.output_path) / f'{request.username}_code_review_analysis.html'
        index_file.write_text(html, encoding='utf-8')
        return str(index_file)
    
    def _categorize_all(self, comments: List[Dict]) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, Dict[str, int]]]:
        """Categorize all comments. SLAP: init then process."""
        categorized = defaultdict(list)
        category_stats = defaultdict(lambda: {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
        self._process_comments(comments, categorized, category_stats)
        return categorized, category_stats
    
    def _process_comments(self, comments: List[Dict], categorized: Dict[str, List[Dict[str, Any]]], category_stats: Dict[str, Dict[str, int]]) -> None:
        """Process each comment for categorization."""
        for comment in comments:
            body = comment.get('body') or comment.get('comment_body', '')
            if body and len(body.strip()) >= 10:
                category, score, confidence, patterns, alternates = self._find_best_category(body)
                categorized[category].append({'comment': comment, 'score': score, 'confidence': confidence, 'patterns': patterns, 'alternates': alternates})
                category_stats[category][confidence.lower()] += 1
    
    def _find_best_category(self, body: str) -> Tuple[str, int, str, List[str], List[Dict[str, Any]]]:
        """Find best category match. SLAP: init, score all, extract best."""
        best = self._init_best_match()
        all_matches = self._score_all_categories(body, best)
        return self._extract_best_with_alternates(best, all_matches)
    
    def _init_best_match(self) -> Dict[str, Any]:
        """Initialize best match container."""
        return {'category': 'Needs Manual Review', 'score': 0, 'confidence': 'NONE', 'patterns': []}
    
    def _score_all_categories(self, body: str, best: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Score body against all categories."""
        all_matches = []
        for category, definition in CATEGORIES.items():
            score, confidence, patterns = self.scorer.calculate_score(body, definition)
            if score > 0:
                all_matches.append({'category': category, 'score': score, 'confidence': confidence})
            if score > best['score']:
                best.update({'score': score, 'category': category, 'confidence': confidence, 'patterns': patterns})
        return all_matches
    
    def _extract_best_with_alternates(self, best: Dict[str, Any], all_matches: List[Dict[str, Any]]) -> Tuple[str, int, str, List[str], List[Dict[str, Any]]]:
        """Extract best match with alternates."""
        all_matches.sort(key=lambda m: m['score'], reverse=True)
        alternates = all_matches[1:3] if len(all_matches) > 1 else []
        return best['category'], best['score'], best['confidence'], best['patterns'], alternates
    
    def _generate_html(self, username: str, categorized: Dict[str, List[Dict[str, Any]]], category_stats: Dict[str, Dict[str, int]], total_comments: int) -> str:
        """Generate HTML using Jinja2 template (restored from 67a5155)."""
        from src.services.template_renderer import TemplateRenderer
        import json
        
        renderer = TemplateRenderer()
        
        # Prepare categories data for template
        categories = []
        for category, definition in CATEGORIES.items():
            comments_list = categorized.get(category, [])
            stats = category_stats.get(category, {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
            
            categories.append({
                'name': category,
                'count': len(comments_list),
                'description': definition.get('description', 'No description'),
                'stats': stats,
                'comments': comments_list
            })
        
        # Add "Needs Manual Review" if it exists (it's not in CATEGORIES config)
        if 'Needs Manual Review' in categorized:
            comments_list = categorized['Needs Manual Review']
            stats = category_stats.get('Needs Manual Review', {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
            categories.append({
                'name': 'Needs Manual Review',
                'count': len(comments_list),
                'description': 'Comments that don\'t match any predefined patterns',
                'stats': stats,
                'comments': comments_list
            })
        
        # Sort by comment count descending
        categories.sort(key=lambda c: c['count'], reverse=True)
        
        template_data = {
            'username': username,
            'total_comments': total_comments,
            'categories': categories,
            'categories_json': json.dumps(categories)
        }
        
        return renderer.render('code_review/analysis.html', template_data)
