"""Cache comparison utilities for determinism checking."""

import json
from typing import List, Dict
from pathlib import Path

from .hash_computer import compute_advice_hash


def _find_field_differences(gen_items: List[Dict], cached_items: List[Dict]) -> List[str]:
    """Find field-level differences between items."""
    differences = []
    for i, (gen, cached) in enumerate(zip(gen_items, cached_items)):
        for field in ['category', 'title', 'what', 'where', 'why', 'how']:
            gen_val = gen.get(field, '').strip()
            cached_val = cached.get(field, '').strip()
            if gen_val != cached_val:
                differences.append(f"Item {i+1}, field '{field}' differs")
    return differences


def compare_with_cached(
    generated_items: List[Dict],
    cached_file: Path
) -> Dict[str, any]:
    """
    Compare generated advice with cached version.
    
    Args:
        generated_items: Newly generated advice
        cached_file: Path to cached JSON file
        
    Returns:
        Comparison results with differences
    """
    if not cached_file.exists():
        return {
            'cache_exists': False,
            'identical': False,
            'message': 'No cached version found'
        }
    
    cached_items = json.loads(cached_file.read_text())
    
    gen_hash = compute_advice_hash(generated_items)
    cached_hash = compute_advice_hash(cached_items)
    
    if gen_hash == cached_hash:
        return {
            'cache_exists': True,
            'identical': True,
            'message': 'Generated advice is identical to cached version',
            'hash': gen_hash
        }
    
    # Find differences
    differences = []
    
    if len(generated_items) != len(cached_items):
        differences.append(f"Different count: {len(generated_items)} vs {len(cached_items)}")
    
    differences.extend(_find_field_differences(generated_items, cached_items))
    
    return {
        'cache_exists': True,
        'identical': False,
        'message': f'Found {len(differences)} differences',
        'differences': differences[:10],  # First 10
        'gen_hash': gen_hash,
        'cached_hash': cached_hash
    }
