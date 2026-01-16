#!/usr/bin/env python3
"""
VERIFICATION TEST - Run BEFORE deleting hardcoded items.

This test compares automated generation with hardcoded 138 items
to ensure we can safely trust the automated workflow.
"""

import json
import sys
from pathlib import Path

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🧪 VERIFICATION TEST - Before Deleting Hardcoded Items
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This test verifies the automated workflow can produce equivalent
quality to the manual 138 hardcoded items.

TEST OPTIONS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Option A: FULL TEST (requires ANTHROPIC_API_KEY)
  → Run: python generate_automated_checklist.py pavanduo
  → This will cost ~$1-2 in API calls
  → Generates full checklist automatically
  → Compare with hardcoded 138 items

Option B: SAMPLE TEST (no API key needed)
  → Claude (in Cursor) analyzes 5 sample forests
  → Compare with corresponding hardcoded items
  → Verify quality matches

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTRUCTIONS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Choose your option:

A) Full test:
   export ANTHROPIC_API_KEY=sk-ant-...
   python generate_automated_checklist.py pavanduo
   python compare_automated_vs_manual.py

B) Sample test:
   Ask Claude (in Cursor) to analyze sample forests
   Compare outputs manually

Which would you like to run?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
