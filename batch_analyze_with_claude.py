#!/usr/bin/env python3
"""
Batch analyzer - shows comments to Claude (in Cursor) for direct analysis.
Claude responds with structured JSON that we parse and save.
"""
import json
from pathlib import Path

def load_comments():
    """Load prepared comments."""
    with open('output/pavanduo/comments_for_claude_analysis.json', 'r') as f:
        return json.load(f)

def show_batch_for_analysis(comments, batch_size=15):
    """Show a batch of comments formatted for Claude's analysis."""
    for i in range(0, len(comments), batch_size):
        batch = comments[i:i+batch_size]
        batch_num = i // batch_size + 1
        total_batches = (len(comments) + batch_size - 1) // batch_size
        
        print(f"\n{'='*100}")
        print(f"BATCH {batch_num}/{total_batches} - Comments {i+1} to {min(i+batch_size, len(comments))}")
        print(f"{'='*100}\n")
        
        for j, comment in enumerate(batch, start=i+1):
            print(f"------- Comment #{j} -------")
            print(f"PR: #{comment['pr_number']} - {comment['pr_title'][:60]}...")
            print(f"File: {comment['file_path']}")
            print(f"Comment: {comment['comment_text'][:200]}...")
            if comment['code_snippet']:
                print(f"Code: {comment['code_snippet'][:150]}...")
            print()
        
        print(f"\n{'='*100}")
        print(f"END OF BATCH {batch_num}")
        print(f"{'='*100}\n")
        
        # Wait for user to continue
        input(f"Press Enter to show next batch...")

if __name__ == '__main__':
    comments = load_comments()
    print(f"Loaded {len(comments)} comments")
    print(f"\nThis script will show batches of comments for Claude to analyze.")
    print(f"Claude will analyze each batch and provide structured advice.\n")
    
    show_batch_for_analysis(comments, batch_size=15)
