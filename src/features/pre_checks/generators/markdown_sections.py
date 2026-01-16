"""Markdown section generators for checklist."""
from typing import Any
from datetime import datetime
from .markdown_formatter import format_advice_as_checklist_item


def generate_markdown_header(username: str, item_count: int) -> str:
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


def _build_category_section(category, items) -> Any:
    """Build markdown for single category."""
    md = f"## {category}\n\n"
    md += f"**{len(items)} items** | Based on your past code reviews\n\n"
    for idx, item in enumerate(items, 1):
        md += format_advice_as_checklist_item(item, idx)
    return md + "---\n\n"

def generate_categories_markdown(by_category) -> Any:
    """Generate markdown for all categories."""
    return "".join(_build_category_section(cat, items) for cat, items in by_category)


def generate_markdown_footer() -> str:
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
