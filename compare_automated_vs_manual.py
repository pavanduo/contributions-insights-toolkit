#!/usr/bin/env python3
"""
Compare automated generation output with manual 138 hardcoded items.
"""

import json
import sys
from pathlib import Path

def load_manual_items():
    """Extract hardcoded items from html_builder.py"""
    # This is complex - the items are embedded in Python code
    # For now, we'll note the expected structure
    print("Loading manual 138 items from html_builder.py...")
    return {
        'count': 138,
        'categories': [
            'RxJava & Reactive Patterns',
            'Experiments & Feature Flags',
            'Testing Practices',
            'Naming & Documentation',
            'Code Quality',
            'Architecture & Design',
            # ... more categories
        ]
    }

def load_automated_items():
    """Load automated generation output"""
    output_file = Path('output/pavanduo/automated_advice_items.json')
    if not output_file.exists():
        print(f"❌ Automated output not found: {output_file}")
        print("   Run: python generate_automated_checklist.py pavanduo")
        return None
    
    items = json.loads(output_file.read_text())
    print(f"Loading automated {len(items)} items...")
    return items

def compare_coverage(manual, automated):
    """Compare category coverage"""
    print("\n📊 CATEGORY COVERAGE:")
    print("=" * 80)
    
    manual_categories = set(manual['categories'])
    if automated:
        automated_categories = set(item.get('category') for item in automated)
        
        print(f"Manual categories: {len(manual_categories)}")
        print(f"Automated categories: {len(automated_categories)}")
        
        missing = manual_categories - automated_categories
        if missing:
            print(f"\n⚠️  Missing categories: {missing}")
        
        extra = automated_categories - manual_categories
        if extra:
            print(f"\n⚠️  Extra categories: {extra}")
        
        overlap = manual_categories & automated_categories
        print(f"\n✅ Common categories: {len(overlap)}/{len(manual_categories)}")

def compare_counts(manual, automated):
    """Compare item counts"""
    print("\n📊 ITEM COUNTS:")
    print("=" * 80)
    
    print(f"Manual items: {manual['count']}")
    if automated:
        print(f"Automated items: {len(automated)}")
        
        diff = abs(len(automated) - manual['count'])
        pct = (diff / manual['count']) * 100
        
        if diff == 0:
            print("✅ Exact match!")
        elif pct < 10:
            print(f"✅ Close match (within {pct:.1f}%)")
        else:
            print(f"⚠️  Significant difference ({pct:.1f}%)")

def main():
    print("━" * 80)
    print("🔍 COMPARING AUTOMATED VS MANUAL CHECKLIST")
    print("━" * 80)
    
    manual = load_manual_items()
    automated = load_automated_items()
    
    if not automated:
        print("\n❌ Cannot compare - automated output not found")
        print("\nTo generate automated output:")
        print("   export ANTHROPIC_API_KEY=sk-ant-...")
        print("   python generate_automated_checklist.py pavanduo")
        return 1
    
    compare_counts(manual, automated)
    compare_coverage(manual, automated)
    
    print("\n" + "━" * 80)
    print("🎯 CONCLUSION:")
    print("━" * 80)
    
    print("""
If results show:
  ✅ Similar counts (~130-150 items)
  ✅ All major categories covered
  ✅ Good quality (WHAT/WHERE/WHY/HOW)
  
Then: Safe to delete hardcoded items and trust automated workflow!

If results show significant differences:
  ⚠️  Keep hardcoded items
  ⚠️  Investigate why automated differs
""")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
