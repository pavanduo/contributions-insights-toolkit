#!/usr/bin/env python3
"""
Test Cursor-native workflow determinism.

This validates that once advice_items.json exists (created by Claude in Cursor),
the HTML/Markdown generation is 100% deterministic.

DETERMINISM PROOF:
- Run HTML generation 3 times → compare outputs
- Run Markdown generation 3 times → compare outputs  
- Should be BYTE-FOR-BYTE identical
"""

import sys
import hashlib
import subprocess
from pathlib import Path


def compute_file_hash(filepath):
    """Compute SHA256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        sha256.update(f.read())
    return sha256.hexdigest()


def run_html_generation(username, run_num):
    """Run HTML generation and return output path."""
    print(f"\n{'='*80}")
    print(f"RUN {run_num}: Generating HTML")
    print('='*80)
    
    result = subprocess.run(
        ['python3', 'generate_final_checklist_html.py', username],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ Failed: {result.stderr}")
        return None
    
    print(result.stdout)
    
    output_file = Path(f"output/{username}/claude_deep_analysis_checklist.html")
    return output_file


def run_markdown_generation(username, run_num):
    """Run Markdown generation and return output path."""
    print(f"\n{'='*80}")
    print(f"RUN {run_num}: Generating Markdown")
    print('='*80)
    
    result = subprocess.run(
        ['python3', 'generate_markdown_checklist.py', username],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ Failed: {result.stderr}")
        return None
    
    print(result.stdout)
    
    output_file = Path(f"output/{username}_precommit_checklist.md")
    return output_file


def test_determinism(username):
    """
    Test determinism by running generators multiple times and comparing outputs.
    
    Returns percentage of determinism (100% = fully deterministic)
    """
    
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "CURSOR-NATIVE DETERMINISM TEST" + " "*28 + "║")
    print("╚" + "="*78 + "╝")
    
    # Check if advice_items.json exists
    json_file = Path(f"output/{username}/advice_items.json")
    if not json_file.exists():
        print(f"\n❌ ERROR: {json_file} not found")
        print("\nThis test requires advice_items.json to exist.")
        print("Please have Claude analyze data and create the JSON first.")
        print("\nSee: CURSOR_WORKFLOW_GUIDE.md")
        return 0
    
    print(f"\n✅ Found advice_items.json: {json_file}")
    json_hash = compute_file_hash(json_file)
    print(f"   SHA256: {json_hash}")
    
    # Test HTML generation determinism
    print("\n" + "─"*80)
    print("TEST 1: HTML Generation Determinism")
    print("─"*80)
    
    html_hashes = []
    for i in range(1, 4):
        output_file = run_html_generation(username, i)
        if output_file and output_file.exists():
            file_hash = compute_file_hash(output_file)
            html_hashes.append(file_hash)
            print(f"   Run {i} SHA256: {file_hash}")
            
            # Copy to run-specific file for manual inspection
            import shutil
            backup = Path(f"output/{username}/html_run{i}.html")
            shutil.copy(output_file, backup)
    
    # Test Markdown generation determinism
    print("\n" + "─"*80)
    print("TEST 2: Markdown Generation Determinism")
    print("─"*80)
    
    md_hashes = []
    for i in range(1, 4):
        output_file = run_markdown_generation(username, i)
        if output_file and output_file.exists():
            file_hash = compute_file_hash(output_file)
            md_hashes.append(file_hash)
            print(f"   Run {i} SHA256: {file_hash}")
            
            # Copy to run-specific file for manual inspection
            import shutil
            backup = Path(f"output/md_run{i}_{username}_precommit_checklist.md")
            shutil.copy(output_file, backup)
    
    # Analyze results
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*30 + "RESULTS" + " "*41 + "║")
    print("╚" + "="*78 + "╝")
    
    html_deterministic = len(set(html_hashes)) == 1 if html_hashes else False
    md_deterministic = len(set(md_hashes)) == 1 if md_hashes else False
    
    tests_passed = 0
    tests_total = 2
    
    print("\n📊 HTML Generation:")
    if html_deterministic:
        print("   ✅ 100% DETERMINISTIC - All 3 runs produced identical output")
        tests_passed += 1
    else:
        print("   ❌ NOT DETERMINISTIC - Runs produced different outputs")
        print(f"   Unique hashes: {len(set(html_hashes))}")
    
    print("\n📊 Markdown Generation:")
    if md_deterministic:
        print("   ✅ 100% DETERMINISTIC - All 3 runs produced identical output")
        tests_passed += 1
    else:
        print("   ❌ NOT DETERMINISTIC - Runs produced different outputs")
        print(f"   Unique hashes: {len(set(md_hashes))}")
    
    determinism_percentage = (tests_passed / tests_total) * 100
    
    print("\n" + "="*80)
    print(f"DETERMINISM SCORE: {determinism_percentage:.1f}%")
    print("="*80)
    
    if determinism_percentage == 100:
        print("\n🎉 SUCCESS! The Cursor-native workflow is 100% deterministic!")
        print("\n💡 Key insight:")
        print("   • advice_items.json = deterministic cache")
        print("   • Same JSON → identical HTML + Markdown every time")
        print("   • No API calls, no randomness, fully reproducible")
    else:
        print("\n⚠️  Some tests failed - workflow may not be fully deterministic")
    
    print("\n📁 Backup files created for manual inspection:")
    print(f"   • output/{username}/html_run1.html")
    print(f"   • output/{username}/html_run2.html")
    print(f"   • output/{username}/html_run3.html")
    print(f"   • output/md_run1_{username}_precommit_checklist.md")
    print(f"   • output/md_run2_{username}_precommit_checklist.md")
    print(f"   • output/md_run3_{username}_precommit_checklist.md")
    print("\nYou can manually diff these files to verify byte-for-byte identity.\n")
    
    return determinism_percentage


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_cursor_determinism.py <username>")
        print("\nExample:")
        print("  python test_cursor_determinism.py pavanduo")
        sys.exit(1)
    
    username = sys.argv[1]
    determinism_pct = test_determinism(username)
    
    # Exit code: 0 for 100%, 1 otherwise
    sys.exit(0 if determinism_pct == 100 else 1)


if __name__ == '__main__':
    main()
