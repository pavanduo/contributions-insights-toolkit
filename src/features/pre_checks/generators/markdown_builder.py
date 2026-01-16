#!/usr/bin/env python3
"""
Generate Markdown Pre-Commit Checklist from HTML advice items.

This script converts the HTML checklist (with 138 AI-analyzed advice items)
into a Markdown format suitable for the pre-commit hook.

The Markdown checklist is used by the private pre-commit hook to show
relevant sections before each commit.
"""

import sys
from pathlib import Path
from datetime import datetime


def load_advice_items_from_html(username):
    """
    Extract advice items from generate_final_checklist_html.py.
    
    Returns: List of advice items grouped by category
    """
    # Import the ADVICE_ITEMS from the script
    import importlib.util
    spec = importlib.util.spec_from_file_location("checklist_module", "generate_final_checklist_html.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    
    return module.ADVICE_ITEMS


def group_by_category(advice_items):
    """Group advice items by category."""
    from collections import defaultdict
    
    by_category = defaultdict(list)
    for item in advice_items:
        by_category[item['category']].append(item)
    
    # Sort by item count (descending)
    return sorted(by_category.items(), key=lambda x: -len(x[1]))


def _truncate_text(text: str, max_len: int) -> str:
    """Truncate text to max length."""
    if len(text) > max_len:
        return text[:max_len - 3] + "..."
    return text


def _get_confidence_badge(confidence: str) -> str:
    """Get emoji badge for confidence level."""
    return {
        'HIGH': '🔴',
        'MEDIUM': '🟡',
        'LOW': '🟢'
    }.get(confidence, '⚪')


def _format_field(field_name: str, value: str) -> str:
    """Format WHAT/WHY field with truncation."""
    if not value:
        return ""
    truncated = _truncate_text(value, 150)
    return f"  - **{field_name}**: {truncated}\n"


def format_advice_as_checklist_item(item, idx):
    """Format advice item as markdown. SLAP: badge → title → fields."""
    title = _truncate_text(item['title'], 80)
    badge = _get_confidence_badge(item['confidence'])
    
    md = f"- [ ] {badge} **{title}**\n"
    md += _format_field("What", item.get('what', ''))
    md += _format_field("Why", item.get('why', ''))
    md += "\n"
    return md


def _generate_markdown_header(username: str, item_count: int) -> str:
    """Generate markdown checklist header."""
    return f"""# 🚀 Personal Pre-Commit Checklist - {username}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  
**Source:** AI analysis of {item_count} patterns from your code reviews  
**Quality:** "Flowable.defer {{}}" standard - WHAT/WHERE/WHY/HOW for each item

---

## 📋 How to Use This Checklist

This checklist is **automatically shown before each commit** based on what you're changing:

- 🔴 **HIGH** = Critical (bugs, memory leaks, security)
- 🟡 **MEDIUM** = Best practices (should follow)
- 🟢 **LOW** = Style/nits (nice to have)

**The pre-commit hook is smart:**
- Only shows sections relevant to your changes
- Detects: RxJava, Experiments, Tests, UI, Kotlin, etc.
- Confirms you've reviewed before allowing commit

---

"""


def _generate_categories_markdown(by_category: list) -> str:
    """Generate markdown for all categories."""
    md = ""
    for category, items in by_category:
        md += f"## {category}\n\n"
        md += f"**{len(items)} items** | Based on your past code reviews\n\n"
        
        for idx, item in enumerate(items, 1):
            md += format_advice_as_checklist_item(item, idx)
        
        md += "---\n\n"
    return md


def _generate_markdown_footer() -> str:
    """Generate markdown checklist footer."""
    return """
## 💡 Tips

- **To bypass** (emergencies only): `git commit --no-verify`
- **To update checklist**: Re-run the generation workflow
- **To uninstall hook**: `./scripts/pre_checks/uninstall_private_hook.sh`

---

## 🔒 Privacy Guarantee

- ✅ This checklist is stored locally (`$HOME/duolingo-checklists/`)
- ✅ The hook lives in `.git/hooks/` (NEVER tracked by git)
- ✅ No trace in remote repository
- ✅ Nobody knows you're using it

---

_Generated with ❤️ by Claude in Cursor_
"""


def generate_markdown_checklist(username, advice_items):
    """Generate complete markdown checklist. SLAP: header + categories + footer."""
    by_category = group_by_category(advice_items)
    
    return (
        _generate_markdown_header(username, len(advice_items)) +
        _generate_categories_markdown(by_category) +
        _generate_markdown_footer()
    )


def _validate_args() -> str:
    """Validate command-line arguments and return username."""
    if len(sys.argv) < 2:
        print("Usage: python generate_markdown_checklist.py <username>")
        print("\nExample:")
        print("  python generate_markdown_checklist.py pavanduo")
        sys.exit(1)
    return sys.argv[1]


def _print_header(username: str) -> None:
    """Print generation header."""
    print(f"\n{'='*80}")
    print(f"📋 GENERATING MARKDOWN PRE-COMMIT CHECKLIST FOR {username}")
    print(f"{'='*80}\n")


def _load_advice_items(username: str) -> list:
    """Load advice items from HTML generator."""
    print("📂 Loading advice items from generate_final_checklist_html.py...")
    try:
        advice_items = load_advice_items_from_html(username)
        print(f"✅ Loaded {len(advice_items)} high-quality advice items\n")
        return advice_items
    except Exception as e:
        print(f"❌ Error loading advice items: {e}")
        print("\n💡 Make sure you've run generate_final_checklist_html.py first!")
        sys.exit(1)


def _generate_and_save(username: str, advice_items: list) -> Path:
    """Generate markdown and save to file."""
    print("📝 Generating markdown checklist...")
    markdown = generate_markdown_checklist(username, advice_items)
    
    output_file = Path(f"output/{username}_precommit_checklist.md")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(markdown, encoding='utf-8')
    return output_file


def _print_stats(output_file: Path, advice_items: list) -> None:
    """Print generation statistics."""
    from collections import Counter
    
    print(f"✅ Markdown checklist generated!\n")
    print(f"{'='*80}")
    print(f"📄 Saved to: {output_file}")
    print(f"📊 Total items: {len(advice_items)}")
    
    confidence_counts = Counter(item['confidence'] for item in advice_items)
    print(f"   - 🔴 HIGH: {confidence_counts.get('HIGH', 0)}")
    print(f"   - 🟡 MEDIUM: {confidence_counts.get('MEDIUM', 0)}")
    print(f"   - 🟢 LOW: {confidence_counts.get('LOW', 0)}")
    print(f"{'='*80}\n")


def _print_next_steps(username: str) -> None:
    """Print next steps for user."""
    print("📝 Next steps:")
    print("   1. Review the markdown checklist")
    print("   2. Install pre-commit hook:")
    print(
        f"      TARGET_REPO=/path/to/duolingo-android USERNAME={username} "
        f"./scripts/pre_checks/install_private_hook.sh"
    )
    print("   3. Or use CLI:")
    print(f"      toolkit checklist {username}")
    print()


def main():
    """Generate markdown pre-commit checklist. SLAP: orchestration only."""
    username = _validate_args()
    _print_header(username)
    advice_items = _load_advice_items(username)
    output_file = _generate_and_save(username, advice_items)
    _print_stats(output_file, advice_items)
    _print_next_steps(username)


if __name__ == "__main__":
    main()
