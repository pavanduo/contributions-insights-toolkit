#!/usr/bin/env python3
"""Test if URLs are being fetched from GitHub"""

from src.fetchers.github_fetcher import GitHubFetcher
import json

# Test with a single PR
repo = "duolingo/duolingo-android"
pr_number = 39749  # From pavanduo's data

print(f"Testing URL fetch for PR #{pr_number}...")
fetcher = GitHubFetcher(repo)

try:
    comments = fetcher.fetch_pr_comments(pr_number)
    
    print(f"\n✅ Fetched comments for PR #{pr_number}")
    print(f"   Reviews: {len(comments.get('reviews', []))}")
    print(f"   Inline: {len(comments.get('inline', []))}")
    print(f"   General: {len(comments.get('general', []))}")
    
    # Check if URLs are present
    if comments.get('inline'):
        first_inline = comments['inline'][0]
        print(f"\n📝 First inline comment:")
        print(f"   Author: {first_inline.get('author')}")
        print(f"   URL: {first_inline.get('url', 'NO URL!')}")
        print(f"   Keys: {list(first_inline.keys())}")
    
    if comments.get('reviews'):
        first_review = comments['reviews'][0]
        print(f"\n📝 First review comment:")
        print(f"   Author: {first_review.get('author')}")
        print(f"   URL: {first_review.get('url', 'NO URL!')}")
        print(f"   Keys: {list(first_review.keys())}")
    
    if comments.get('general'):
        first_general = comments['general'][0]
        print(f"\n📝 First general comment:")
        print(f"   Author: {first_general.get('author')}")
        print(f"   URL: {first_general.get('url', 'NO URL!')}")
        print(f"   Keys: {list(first_general.keys())}")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
