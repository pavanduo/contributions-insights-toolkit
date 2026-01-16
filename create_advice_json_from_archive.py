#!/usr/bin/env python3
"""
Extract advice items from archived_hardcoded_138_items.py and save to JSON.

This creates the advice_items.json needed to test determinism.
"""

import json
import sys
from pathlib import Path

# Import the archived advice items
sys.path.insert(0, str(Path(__file__).parent))
from archived_hardcoded_138_items import ADVICE_ITEMS


def main():
    username = 'pavanduo'
    
    print(f"\n{'='*80}")
    print(f"Creating advice_items.json for {username}")
    print('='*80)
    
    output_dir = Path(f"output/{username}")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / "advice_items.json"
    
    print(f"\n📂 Source: archived_hardcoded_138_items.py")
    print(f"   Items: {len(ADVICE_ITEMS)}")
    
    print(f"\n💾 Saving to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(ADVICE_ITEMS, f, indent=2, sort_keys=True)
    
    print(f"\n✅ SUCCESS!")
    print(f"   Created: {output_file}")
    print(f"   Items: {len(ADVICE_ITEMS)}")
    
    # Verify it can be loaded
    with open(output_file, 'r') as f:
        loaded = json.load(f)
    
    print(f"   Verified: Can be loaded successfully")
    print(f"\n{'='*80}")
    print("Ready to test determinism!")
    print(f"Run: python3 test_cursor_determinism.py {username}")
    print('='*80 + "\n")


if __name__ == '__main__':
    main()
