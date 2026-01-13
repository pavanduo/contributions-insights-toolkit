"""
Determinism Validator - Ensures idempotent advice generation.

This module provides hash-based verification to detect any drift
in generated advice over multiple runs.
"""

import hashlib
import json
from typing import List, Dict
from pathlib import Path


def compute_advice_hash(advice_items: List[Dict]) -> str:
    """
    Compute deterministic hash of advice items.
    
    This creates a reproducible hash that depends on:
    - Category, title, what, where, why, how (core advice)
    - Order of items
    
    Args:
        advice_items: List of advice dictionaries
        
    Returns:
        SHA256 hash of normalized advice
    """
    # Normalize for hashing (sort keys, strip whitespace)
    normalized = []
    for item in advice_items:
        normalized_item = {
            'category': item.get('category', '').strip(),
            'title': item.get('title', '').strip(),
            'what': item.get('what', '').strip(),
            'where': item.get('where', '').strip(),
            'why': item.get('why', '').strip(),
            'how': item.get('how', '').strip(),
            'confidence': item.get('confidence', '').strip(),
        }
        normalized.append(normalized_item)
    
    # Convert to canonical JSON string
    canonical = json.dumps(normalized, sort_keys=True, ensure_ascii=True)
    
    # Compute hash
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


def save_determinism_check(
    advice_items: List[Dict],
    username: str,
    output_dir: Path
) -> None:
    """
    Save hash for determinism verification.
    
    This allows comparing future runs to detect drift.
    
    Args:
        advice_items: Generated advice items
        username: User the advice is for
        output_dir: Directory to save hash file
    """
    advice_hash = compute_advice_hash(advice_items)
    
    hash_file = output_dir / f"{username}_advice_hash.txt"
    hash_file.write_text(f"{advice_hash}\n")
    
    print(f"   ✅ Saved determinism hash: {advice_hash[:16]}...")


def verify_determinism(
    advice_items: List[Dict],
    username: str,
    output_dir: Path
) -> bool:
    """
    Verify advice matches previous run.
    
    Args:
        advice_items: Generated advice items
        username: User the advice is for
        output_dir: Directory containing previous hash
        
    Returns:
        True if identical to previous run, False if different or no previous run
    """
    hash_file = output_dir / f"{username}_advice_hash.txt"
    
    if not hash_file.exists():
        print(f"   ℹ️  No previous hash found - first run")
        return True
    
    current_hash = compute_advice_hash(advice_items)
    previous_hash = hash_file.read_text().strip()
    
    if current_hash == previous_hash:
        print(f"   ✅ DETERMINISM VERIFIED: Hash matches previous run")
        print(f"      {current_hash[:16]}... (identical)")
        return True
    else:
        print(f"   ⚠️  DETERMINISM WARNING: Hash differs from previous run")
        print(f"      Previous: {previous_hash[:16]}...")
        print(f"      Current:  {current_hash[:16]}...")
        print(f"      This might indicate:")
        print(f"      - Input data changed")
        print(f"      - Model version changed")
        print(f"      - Non-deterministic behavior")
        return False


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
    
    for i, (gen, cached) in enumerate(zip(generated_items, cached_items)):
        for field in ['category', 'title', 'what', 'where', 'why', 'how']:
            gen_val = gen.get(field, '').strip()
            cached_val = cached.get(field, '').strip()
            if gen_val != cached_val:
                differences.append(f"Item {i+1}, field '{field}' differs")
    
    return {
        'cache_exists': True,
        'identical': False,
        'message': f'Found {len(differences)} differences',
        'differences': differences[:10],  # First 10
        'gen_hash': gen_hash,
        'cached_hash': cached_hash
    }
