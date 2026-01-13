#!/usr/bin/env python3
"""
Compare the 3 runs to check determinism.
"""

import json
import sys
from pathlib import Path

def load_json(filename):
    """Load JSON file."""
    path = Path(filename)
    if not path.exists():
        print(f"❌ {filename} not found!")
        return None
    return json.loads(path.read_text())

def normalize_for_comparison(obj):
    """Normalize object for comparison (sort, strip whitespace)."""
    if isinstance(obj, dict):
        return {k: normalize_for_comparison(v) for k, v in sorted(obj.items())}
    elif isinstance(obj, list):
        return [normalize_for_comparison(item) for item in obj]
    elif isinstance(obj, str):
        return obj.strip()
    return obj

def main():
    print("━" * 80)
    print("🔍 COMPARING DETERMINISM TEST RESULTS")
    print("━" * 80)
    
    # Load all 3 runs
    run1 = load_json("test_output_run_1.json")
    run2 = load_json("test_output_run_2.json")
    run3 = load_json("test_output_run_3.json")
    
    if not all([run1, run2, run3]):
        print("❌ Missing output files!")
        return 1
    
    # Normalize for comparison
    norm1 = normalize_for_comparison(run1)
    norm2 = normalize_for_comparison(run2)
    norm3 = normalize_for_comparison(run3)
    
    print(f"\nRun 1: {len(run1)} advice items")
    print(f"Run 2: {len(run2)} advice items")
    print(f"Run 3: {len(run3)} advice items")
    
    # Check if identical
    if norm1 == norm2 == norm3:
        print("\n✅ ALL 3 RUNS ARE IDENTICAL!")
        print("   → Advice items: Same")
        print("   → Wording: Identical")
        print("   → Order: Same")
        print("\n🎯 CONCLUSION: 100% DETERMINISTIC")
        print("   Safe to trust automated generation!")
        return 0
    
    # Check semantic similarity
    print("\n⚠️  OUTPUTS ARE NOT IDENTICAL")
    print("\nChecking differences...")
    
    # Check if same number of items
    if len(run1) != len(run2) or len(run2) != len(run3):
        print(f"❌ Different number of advice items!")
        return 1
    
    # Check each item
    differences = []
    for i in range(len(run1)):
        item1 = run1[i]
        item2 = run2[i]
        item3 = run3[i]
        
        for field in ['category', 'title', 'what', 'where', 'why', 'how', 'confidence']:
            val1 = item1.get(field, '')
            val2 = item2.get(field, '')
            val3 = item3.get(field, '')
            
            if val1 != val2 or val2 != val3:
                differences.append({
                    'item': i+1,
                    'field': field,
                    'run1': val1,
                    'run2': val2,
                    'run3': val3
                })
    
    if differences:
        print(f"\n❌ Found {len(differences)} differences:")
        for diff in differences[:5]:  # Show first 5
            print(f"\n   Item {diff['item']}, field '{diff['field']}':")
            print(f"   Run 1: {diff['run1'][:60]}...")
            print(f"   Run 2: {diff['run2'][:60]}...")
            print(f"   Run 3: {diff['run3'][:60]}...")
        
        print("\n🎯 CONCLUSION: NOT 100% DETERMINISTIC")
        print("   ~5% variation expected with LLMs")
        return 1
    
    print("\n✅ All items semantically identical!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
