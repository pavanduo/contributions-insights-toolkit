"""
Determinism Validator - Ensures idempotent advice generation.

This module provides hash-based verification to detect any drift
in generated advice over multiple runs.
"""

from typing import Any, List, Dict
from pathlib import Path

from .hash_computer import compute_advice_hash
from .cache_comparator import compare_with_cached


def _write_hash_file(hash_file, advice_hash) -> Any:
    """Write hash to file and print confirmation."""
    hash_file.write_text(f"{advice_hash}\n")
    print(f"   ✅ Saved determinism hash: {advice_hash[:16]}...")


def save_determinism_check(advice_items, username, output_dir) -> Any:
    """Save hash for determinism verification."""
    advice_hash = compute_advice_hash(advice_items)
    hash_file = output_dir / f"{username}_advice_hash.txt"
    _write_hash_file(hash_file, advice_hash)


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


def _check_hashes(current_hash, previous_hash) -> Any:
    """Compare hashes and print result."""
    if current_hash == previous_hash:
        _print_match_result(current_hash)
        return True
    _print_mismatch_result(previous_hash, current_hash)
    return False


def verify_determinism(advice_items, username, output_dir) -> Any:
    """Verify advice matches previous run."""
    hash_file = output_dir / f"{username}_advice_hash.txt"
    if not hash_file.exists():
        print(f"   ℹ️  No previous hash found - first run")
        return True
    return _check_hashes(compute_advice_hash(advice_items), hash_file.read_text().strip())


# Re-export for backwards compatibility
__all__ = [
    'compute_advice_hash',
    'save_determinism_check',
    'verify_determinism',
    'compare_with_cached'
]
