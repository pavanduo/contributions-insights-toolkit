"""Code review data preparation for templates."""
from typing import Dict, List, Any
from .category_config import CATEGORIES


def _build_category_dict(category, definition, categorized, category_stats) -> Any:
    """Build single category dictionary."""
    comments_list = categorized.get(category, [])
    stats = category_stats.get(category, {'high': 0, 'medium': 0, 'low': 0, 'none': 0})
    return {'name': category, 'count': len(comments_list), 'description': definition.get('description', 'No description'), 'stats': stats, 'comments': comments_list}


def _build_categories_from_config(categorized, category_stats) -> Any:
    """Build categories from CATEGORIES config."""
    return [_build_category_dict(cat, defn, categorized, category_stats) for cat, defn in CATEGORIES.items()]


def _add_manual_review_if_exists(categories, categorized, category_stats) -> Any:
    """Add manual review category if it exists."""
    if 'Needs Manual Review' in categorized:
        categories.append(_build_category_dict('Needs Manual Review', {'description': "Comments that don't match any predefined patterns"}, categorized, category_stats))


def prepare_categories_for_template(categorized, category_stats) -> Any:
    """Prepare categories data for Jinja2 template rendering."""
    categories = _build_categories_from_config(categorized, category_stats)
    _add_manual_review_if_exists(categories, categorized, category_stats)
    categories.sort(key=lambda c: c['count'], reverse=True)
    return categories
