"""Hash computation for determinism verification."""

import hashlib
import json
from typing import List, Dict


def _normalize_item(item: Dict) -> Dict:
    """Normalize single advice item for hashing."""
    return {
        'category': item.get('category', '').strip(),
        'title': item.get('title', '').strip(),
        'what': item.get('what', '').strip(),
        'where': item.get('where', '').strip(),
        'why': item.get('why', '').strip(),
        'how': item.get('how', '').strip(),
        'confidence': item.get('confidence', '').strip(),
    }


def _to_canonical_json(items: List[Dict]) -> str:
    """Convert items to canonical JSON string."""
    return json.dumps(items, sort_keys=True, ensure_ascii=True)


def compute_advice_hash(advice_items: List[Dict]) -> str:
    """
    Compute deterministic hash of advice items.
    
    SLAP: Normalize → Canonicalize → Hash
    
    Args:
        advice_items: List of advice dictionaries
        
    Returns:
        SHA256 hash of normalized advice
    """
    normalized = [_normalize_item(item) for item in advice_items]
    canonical = _to_canonical_json(normalized)
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
