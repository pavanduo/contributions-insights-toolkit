"""Markdown checklist printing utilities (≤100 lines)."""
from typing import Any
from pathlib import Path
from collections import Counter


def print_generation_header(username) -> Any:
    """Print generation header."""
    print(f"\n{'='*80}")
    print(f"📋 GENERATING MARKDOWN PRE-COMMIT CHECKLIST FOR {username}")
    print(f"{'='*80}\n")


def print_confidence_breakdown(advice_items) -> Any:
    """Print confidence level breakdown."""
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    print(f"   - 🔴 HIGH: {confidence_counts.get('HIGH', 0)}")
    print(f"   - 🟡 MEDIUM: {confidence_counts.get('MEDIUM', 0)}")
    print(f"   - 🟢 LOW: {confidence_counts.get('LOW', 0)}")


def _print_stats_header(output_file, advice_items) -> Any:
    """Print stats header."""
    print(f"✅ Markdown checklist generated!\n")
    print(f"{'='*80}")
    print(f"📄 Saved to: {output_file}")
    print(f"📊 Total items: {len(advice_items)}")

def print_generation_stats(output_file, advice_items) -> Any:
    """Print generation statistics."""
    _print_stats_header(output_file, advice_items)
    print_confidence_breakdown(advice_items)
    print(f"{'='*80}\n")

def _print_hook_instructions(username) -> Any:
    """Print hook installation instructions."""
    print("   1. Review the markdown checklist")
    print("   2. Install pre-commit hook:")
    print(f"      TARGET_REPO=/path/to/duolingo-android USERNAME={username} ./scripts/pre_checks/install_private_hook.sh")

def print_next_steps(username) -> Any:
    """Print next steps for user."""
    print("📝 Next steps:")
    _print_hook_instructions(username)
    print("   3. Or use CLI:")
    print(f"      toolkit checklist {username}")
    print()
