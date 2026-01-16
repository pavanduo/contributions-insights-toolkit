"""Checklist generation workflow display."""
from typing import Any
from pathlib import Path

def _print_workflow_header(username: str) -> Any:
    """Print workflow header."""
    print(f"\n{'='*80}")
    print(f"📋 GENERATING PRE-COMMIT CHECKLIST FOR {username}")
    print(f"{'='*80}")
    print("\n🎯 CURSOR-NATIVE WORKFLOW: Claude analyzes directly, no API needed")
    print("=" * 80)


def _check_data_exists(username: str, data_dir: Path) -> bool:
    """Check if data exists for username."""
    if not (data_dir / username).exists():
        print(f"\n❌ No data found for {username}")
        print(f"💡 First run: python fetch_fresh_data.py {username}")
        return False
    return True


def _print_workflow_footer() -> Any:
    """Print workflow footer with documentation links."""
    print(f"\n{'='*80}")
    print("📚 Full guide: docs/guides/team_workflow.md")
    print("🚀 Quick start: TEAM_QUICKSTART.md")
    print(f"{'='*80}\n")


def _print_workflow_content(username) -> Any:
    """Print workflow steps and footer."""
    _print_steps(username)
    _print_workflow_footer()

def show_code_review_workflow(username, data_dir, output_dir) -> Any:
    """Show Cursor-native workflow steps."""
    _print_workflow_header(username)
    if not _check_data_exists(username, data_dir):
        return ""
    _print_workflow_content(username)
    return str(output_dir / username / 'claude_deep_analysis_checklist.html')

def _print_step_1() -> Any:
    """Print data preparation step."""
    print("\n📊 STEP 1: Prepare Data (100% code coverage)")
    print("   python prepare_comments_100_percent_real_code.py")


def _print_step_2() -> Any:
    """Print formatting step."""
    print("\n📊 STEP 2: Format for Analysis")
    print("   python claude_deep_analysis.py")


def _print_step_3(username: str) -> Any:
    """Print Claude analysis step."""
    print("\n📊 STEP 3: Claude Analysis in Cursor (YOU DO THIS)")
    print("   Open Cursor Chat and say:")
    print(f"   'Read output/{username}/items_for_claude_analysis.txt")
    print("    Analyze all forests and single paths systematically.")
    print(f"    Save results to output/{username}/advice_items.json")
    print("    Format: [{{category, title, what, where, why, how, confidence, code_example}}]'")
    print("\n   ⚠️  IMPORTANT: This creates the deterministic cache (JSON)")
    print("                Once created, same JSON = same output always")


def _print_steps_4_to_6(username: str) -> Any:
    """Print HTML, Markdown, and hook installation steps."""
    print("\n📊 STEP 4: Generate HTML")
    print(f"   python generate_final_checklist_html.py {username}")
    print("\n📊 STEP 5: Generate Markdown")
    print(f"   python generate_markdown_checklist.py {username}")
    print("\n📊 STEP 6: Install Hook (Optional)")
    print(f"   TARGET_REPO=/path USERNAME={username} ./scripts/pre_checks/install_private_hook.sh")


def _print_steps(username: str) -> Any:
    """Print workflow steps. SLAP: each step separately."""
    _print_step_1()
    _print_step_2()
    _print_step_3(username)
    _print_steps_4_to_6(username)
