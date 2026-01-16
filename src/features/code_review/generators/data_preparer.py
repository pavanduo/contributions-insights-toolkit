"""Code review data preparation for templates."""
from typing import Dict, List, Any
from .category_config import CATEGORIES

def prepare_categories_for_template(
    categorized: Dict[str, List[Dict[str, Any]]], 
    category_stats: Dict[str, Dict[str, int]]
) -> List[Dict]:
    """
    Prepare categories data for Jinja2 template rendering.
    
    Args:
        categorized: Comments grouped by category
        category_stats: Confidence level counts per category
        
    Returns:
        List of category dicts with metadata for template
    """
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
    
    categories.sort(key=lambda c: c['count'], reverse=True)
    return categories
