"""
Determinism Validator - Ensures idempotent advice generation.

This module provides hash-based verification to detect any drift
in generated advice over multiple runs.
"""

from typing import List, Dict
from pathlib import Path

from .hash_computer import compute_advice_hash
from .cache_comparator import compare_with_cached


def save_determinism_check(
    advice_items: List[Dict],
    username: str,
    output_dir: Path
) -> None:
    """
    Save hash for determinism verification.
    
    This allows comparing future runs to detect any drift.
    
    Args:
        advice_items: Generated advice items
        username: User the advice is for
        output_dir: Directory to save hash file
    """
    advice_hash = compute_advice_hash(advice_items)
    
    hash_file = output_dir / f"{username}_advice_hash.txt"
    hash_file.write_text(f"{advice_hash}\n")
    
    print(f"   ✅ Saved determinism hash: {advice_hash[:16]}...")


def _print_match_result(current_hash: str) -> None:
    """Print successful match result."""
    print(f"   ✅ DETERMINISM VERIFIED: Hash matches previous run")
    print(f"      {current_hash[:16]}... (identical)")


def _print_mismatch_result(previous_hash: str, current_hash: str) -> None:
    """Print mismatch warning and diagnostic info."""
    print(f"   ⚠️  DETERMINISM WARNING: Hash differs from previous run")
    print(f"      Previous: {previous_hash[:16]}...")
    print(f"      Current:  {current_hash[:16]}...")
    print(f"      This might indicate:")
    print(f"      - Input data changed")
    print(f"      - Model version changed")
    print(f"      - Non-deterministic behavior")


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
        _print_match_result(current_hash)
        return True
    else:
        _print_mismatch_result(previous_hash, current_hash)
        return False


# Re-export for backwards compatibility
__all__ = [
    'compute_advice_hash',
    'save_determinism_check',
    'verify_determinism',
    'compare_with_cached'
]
