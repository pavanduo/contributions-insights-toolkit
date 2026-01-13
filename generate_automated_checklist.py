#!/usr/bin/env python3
"""
Generate automated checklist using Claude AI.

This script replaces the manual analysis workflow with fully automated AI-powered generation.

Usage:
    python generate_automated_checklist.py <username>
    
Example:
    export ANTHROPIC_API_KEY=sk-ant-...
    python generate_automated_checklist.py pavanduo
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.services.pre_checks.api_workflow_generator import AutomatedChecklistGenerator


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_automated_checklist.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    
    # Check for API key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("❌ ERROR: ANTHROPIC_API_KEY not set")
        print("\nPlease export your Anthropic API key:")
        print("  export ANTHROPIC_API_KEY=sk-ant-...")
        print("\nGet your key at: https://console.anthropic.com/")
        sys.exit(1)
    
    print(f"🤖 Generating automated checklist for: {username}")
    print(f"🔑 Using Claude API")
    print()
    
    try:
        generator = AutomatedChecklistGenerator(username, api_key)
        advice_items, html_path = generator.generate_checklist()
        
        print("\n" + "="*80)
        print("✅ SUCCESS!")
        print(f"📊 Generated {len(advice_items)} high-quality advice items")
        print(f"📄 HTML: {html_path}")
        print(f"📄 JSON: output/{username}/automated_advice.json")
        print("\nOpen the HTML in your browser to see the checklist!")
        
    except FileNotFoundError as e:
        print(f"\n❌ ERROR: {e}")
        print("\n💡 First run: python prepare_comments_100_percent_real_code.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
