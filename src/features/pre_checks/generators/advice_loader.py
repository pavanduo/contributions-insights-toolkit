"""Load advice items from JSON cache."""
import json
from pathlib import Path


def load_advice_items(username: str) -> list:
    """Load advice items from deterministic JSON cache."""
    advice_file = Path(f"output/{username}/advice_items.json")
    if not advice_file.exists():
        raise FileNotFoundError(
            f"Advice items not found at {advice_file}. "
            "Run Claude analysis first to generate advice_items.json"
        )
    
    with open(advice_file, 'r') as f:
        return json.load(f)


def group_by_category(advice_items: list) -> list:
    """Group advice items by category."""
    from collections import defaultdict
    
    by_category = defaultdict(list)
    for item in advice_items:
        by_category[item['category']].append(item)
    
    # Sort by item count (descending)
    return sorted(by_category.items(), key=lambda x: -len(x[1]))
