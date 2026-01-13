"""Checklist generation workflow display."""
from pathlib import Path

def show_code_review_workflow(username: str, data_dir: Path, output_dir: Path) -> str:
    """Show AI workflow steps for checklist generation."""
    print(f"\n{'='*80}\n📋 GENERATING PRE-COMMIT CHECKLIST FOR {username}\n{'='*80}")
    print("\n🎯 NEW WORKFLOW: High-Quality AI Analysis with Claude in Cursor")
    print("=" * 80)
    if not (data_dir / username).exists():
        print(f"\n❌ No data found for {username}\n💡 First run: python fetch_fresh_data.py {username}")
        return ""
    _print_steps(username)
    print(f"\n{'='*80}\n📚 Full guide: docs/guides/team_workflow.md\n🚀 Quick start: TEAM_QUICKSTART.md\n{'='*80}\n")
    return str(output_dir / username / 'claude_deep_analysis_checklist.html')

def _print_steps(username: str):
    """Print workflow steps."""
    steps = [
        ("1/3", "Ensuring 100% code coverage", "python prepare_comments_100_percent_real_code.py"),
        ("2/3", "Formatting for Claude analysis", "python claude_deep_analysis.py"),
        ("3/3", "AI Analysis with Claude in Cursor", f"Open Cursor Chat: 'Read output/{username}/items_for_claude_analysis.txt and analyze'"),
        ("4/5", "Generate HTML", "python generate_final_checklist_html.py"),
        ("5/5", "Generate Markdown", f"python generate_markdown_checklist.py {username}"),
        ("6/5", "Install hook (optional)", f"TARGET_REPO=/path USERNAME={username} ./scripts/pre_checks/install_private_hook.sh")
    ]
    for step, desc, cmd in steps:
        print(f"\n📊 Step {step}: {desc}...\n   Run: {cmd}")
