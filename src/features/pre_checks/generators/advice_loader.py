"""Load advice items from JSON cache."""
from typing import Any
import json
from pathlib import Path
from collections import defaultdict


def _get_advice_path(username) -> Any:
    """Get advice file path."""
    return Path(f"output/{username}/advice_items.json")

def _validate_advice_file(advice_file) -> Any:
    """Validate advice file exists."""
    if not advice_file.exists():
        raise FileNotFoundError(f"Advice items not found at {advice_file}. Run Claude analysis first to generate advice_items.json")

def load_advice_items(username) -> Any:
    """Load advice items from deterministic JSON cache."""
    advice_file = _get_advice_path(username)
    _validate_advice_file(advice_file)
    with open(advice_file, 'r') as f:
        return json.load(f)

def _build_category_dict(advice_items) -> Any:
    """Build dictionary of items by category."""
    by_category = defaultdict(list)
    for item in advice_items:
        by_category[item['category']].append(item)
    return by_category

def group_by_category(advice_items) -> Any:
    """Group advice items by category, sorted by count."""
    by_category = _build_category_dict(advice_items)
    return sorted(by_category.items(), key=lambda x: -len(x[1]))
