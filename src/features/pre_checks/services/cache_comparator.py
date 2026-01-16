"""Cache comparison utilities for determinism checking."""

import json
from typing import Any, List, Dict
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


def _no_cache_result() -> Any:
    """Return result when cache doesn't exist."""
    return {'cache_exists': False, 'identical': False, 'message': 'No cached version found'}


def _identical_result(gen_hash) -> Any:
    """Return result when generated matches cached."""
    return {'cache_exists': True, 'identical': True, 'message': 'Generated advice is identical to cached version', 'hash': gen_hash}


def _compute_differences(generated_items, cached_items) -> Any:
    """Compute all differences between generated and cached items."""
    differences = []
    if len(generated_items) != len(cached_items):
        differences.append(f"Different count: {len(generated_items)} vs {len(cached_items)}")
    differences.extend(_find_field_differences(generated_items, cached_items))
    return differences


def _different_result(differences, gen_hash, cached_hash) -> Any:
    """Return result when items differ."""
    return {'cache_exists': True, 'identical': False, 'message': f'Found {len(differences)} differences', 'differences': differences[:10], 'gen_hash': gen_hash, 'cached_hash': cached_hash}


def _compare_hashes(generated_items, cached_items) -> Any:
    """Compare hashes and return result."""
    gen_hash, cached_hash = compute_advice_hash(generated_items), compute_advice_hash(cached_items)
    if gen_hash == cached_hash:
        return _identical_result(gen_hash)
    return _different_result(_compute_differences(generated_items, cached_items), gen_hash, cached_hash)

def compare_with_cached(generated_items, cached_file) -> Any:
    """Compare generated advice with cached version."""
    if not cached_file.exists():
        return _no_cache_result()
    return _compare_hashes(generated_items, json.loads(cached_file.read_text()))
