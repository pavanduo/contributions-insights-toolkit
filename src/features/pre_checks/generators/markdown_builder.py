#!/usr/bin/env python3
"""Generate Markdown Pre-Commit Checklist (≤100 lines)."""
from typing import Any
import sys
from pathlib import Path

from .advice_loader import load_advice_items, group_by_category
from .markdown_sections import (
    generate_markdown_header,
    generate_categories_markdown,
    generate_markdown_footer
)
from .checklist_printer import (
    print_generation_header,
    print_generation_stats,
    print_next_steps
)


def _build_sections(username, advice_items, by_category) -> Any:
    """Build all markdown sections."""
    return generate_markdown_header(username, len(advice_items)) + generate_categories_markdown(by_category) + generate_markdown_footer()

def generate_markdown_checklist(username, advice_items) -> Any:
    """Generate complete markdown checklist."""
    return _build_sections(username, advice_items, group_by_category(advice_items))


def _validate_args() -> Any:
    """Validate command-line arguments and return username."""
    if len(sys.argv) < 2:
        print("Usage: python generate_markdown_checklist.py <username>")
        print("\nExample:")
        print("  python generate_markdown_checklist.py pavanduo")
        sys.exit(1)
    return sys.argv[1]


def _load_advice_items(username) -> Any:
    """Load advice items from HTML generator."""
    print("📂 Loading advice items from generate_final_checklist_html.py...")
    try:
        advice_items = load_advice_items(username)
        print(f"✅ Loaded {len(advice_items)} high-quality advice items\n")
        return advice_items
    except Exception as e:
        print(f"❌ Error loading advice items: {e}")
        print("\n💡 Make sure you've run generate_final_checklist_html.py first!")
        sys.exit(1)


def _generate_and_save(username, advice_items) -> Any:
    """Generate markdown and save to file."""
    print("📝 Generating markdown checklist...")
    markdown = generate_markdown_checklist(username, advice_items)
    output_file = Path(f"output/{username}_precommit_checklist.md")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(markdown, encoding='utf-8')
    return output_file


def _execute_generation(username) -> Any:
    """Execute the generation workflow."""
    advice_items = _load_advice_items(username)
    output_file = _generate_and_save(username, advice_items)
    print_generation_stats(output_file, advice_items)
    return advice_items

def main() -> Any:
    """Generate markdown pre-commit checklist."""
    username = _validate_args()
    print_generation_header(username)
    _execute_generation(username)
    print_next_steps(username)


if __name__ == "__main__":
    main()

