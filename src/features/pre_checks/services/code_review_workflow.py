"""Checklist generation workflow display."""
from pathlib import Path

def show_code_review_workflow(username: str, data_dir: Path, output_dir: Path) -> str:
    """Show Cursor-native workflow steps for checklist generation."""
    print(f"\n{'='*80}")
    print(f"📋 GENERATING PRE-COMMIT CHECKLIST FOR {username}")
    print(f"{'='*80}")
    print("\n🎯 CURSOR-NATIVE WORKFLOW: Claude analyzes directly, no API needed")
    print("=" * 80)
    
    if not (data_dir / username).exists():
        print(f"\n❌ No data found for {username}")
        print(f"💡 First run: python fetch_fresh_data.py {username}")
        return ""
    
    _print_steps(username)
    
    print(f"\n{'='*80}")
    print("📚 Full guide: docs/guides/team_workflow.md")
    print("🚀 Quick start: TEAM_QUICKSTART.md")
    print(f"{'='*80}\n")
    
    return str(output_dir / username / 'claude_deep_analysis_checklist.html')

def _print_steps(username: str):
    """Print workflow steps."""
    print("\n📊 STEP 1: Prepare Data (100% code coverage)")
    print("   python prepare_comments_100_percent_real_code.py")
    
    print("\n📊 STEP 2: Format for Analysis")
    print("   python claude_deep_analysis.py")
    
    print("\n📊 STEP 3: Claude Analysis in Cursor (YOU DO THIS)")
    print("   Open Cursor Chat and say:")
    print(f"   'Read output/{username}/items_for_claude_analysis.txt")
    print("    Analyze all forests and single paths systematically.")
    print(f"    Save results to output/{username}/advice_items.json")
    print("    Format: [{{category, title, what, where, why, how, confidence, code_example}}]'")
    print("\n   ⚠️  IMPORTANT: This creates the deterministic cache (JSON)")
    print("                Once created, same JSON = same output always")
    
    print("\n📊 STEP 4: Generate HTML")
    print(f"   python generate_final_checklist_html.py {username}")
    
    print("\n📊 STEP 5: Generate Markdown")
    print(f"   python generate_markdown_checklist.py {username}")
    
    print("\n📊 STEP 6: Install Hook (Optional)")
    print(f"   TARGET_REPO=/path USERNAME={username} ./scripts/pre_checks/install_private_hook.sh")
