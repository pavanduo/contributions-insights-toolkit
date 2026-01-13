#!/usr/bin/env python3
"""
Generate pre-commit checklist using Claude (running in Cursor).

This script prepares the data and presents it to Claude for analysis.
No external API calls needed - Claude analyzes directly in the conversation.
"""
import json
from pathlib import Path
from collections import defaultdict


def main():
    """Load data and prepare for Claude analysis."""
    username = "pavanduo"
    
    print("="*100)
    print("📋 GENERATING PRE-COMMIT CHECKLIST WITH CLAUDE DIRECT ANALYSIS")
    print("="*100)
    
    # Load data directly
    data_dir = Path(f"data/{username}")
    
    print("\n📥 Loading data...")
    with open(data_dir / "analyzed_comments.json", 'r') as f:
        analyzed_data = json.load(f)
    
    with open(data_dir / "pr_list.json", 'r') as f:
        pr_list = json.load(f)
    
    # Create PR lookup
    pr_lookup = {pr['number']: pr for pr in pr_list}
    
    # Get valid comments
    valid_comments = analyzed_data.get('valid', [])
    
    print(f"✅ Loaded {len(valid_comments)} valid comments from {len(pr_list)} PRs")
    
    # Fetch PR diffs for actual code context
    print("\n📥 Fetching PR diffs for code context...")
    from src.fetchers.github_fetcher import GitHubFetcher
    fetcher = GitHubFetcher(repo='duolingo/duolingo-android')
    
    # Group comments by PR
    by_pr = defaultdict(list)
    for comment in valid_comments:
        pr_num = comment.get('pr_number', 0)
        if pr_num:
            by_pr[pr_num].append(comment)
    
    # Fetch diffs and attach to comments
    comments_with_code = []
    total_prs = len(by_pr)
    
    for i, (pr_num, pr_comments) in enumerate(by_pr.items(), 1):
        print(f"   Processing PR #{pr_num} ({i}/{total_prs})...", end='\r')
        
        # Fetch diff
        try:
            pr_diff = fetcher.fetch_pr_files(pr_num)
        except:
            pr_diff = {}
        
        # Attach code to each comment
        for comment in pr_comments:
            file_path = comment.get('file_path', comment.get('path', ''))
            
            # Get code from diff
            code_snippet = ""
            if file_path in pr_diff:
                diff_content = pr_diff[file_path]
                # Extract relevant lines from diff (simplified)
                code_snippet = diff_content[:500]  # First 500 chars
            
            # Fallback: extract code from comment text
            if not code_snippet:
                import re
                code_blocks = re.findall(r'```[\w]*\n(.*?)```', comment.get('body', ''), re.DOTALL)
                if code_blocks:
                    code_snippet = code_blocks[0][:500]
            
            # Add to list with code context
            comments_with_code.append({
                'pr_number': pr_num,
                'pr_title': pr_lookup.get(pr_num, {}).get('title', ''),
                'file_path': file_path,
                'comment_text': comment.get('body', ''),
                'code_snippet': code_snippet,
                'reviewer': comment.get('user', {}).get('login', 'unknown'),
                'line': comment.get('line', 0)
            })
    
    print(f"\n✅ Prepared {len(comments_with_code)} comments with code context")
    
    # Save prepared data for Claude to analyze
    output_path = Path(f"output/{username}/comments_for_claude_analysis.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(comments_with_code, f, indent=2)
    
    print(f"\n💾 Saved to: {output_path}")
    print("\n" + "="*100)
    print("✅ DATA READY FOR CLAUDE ANALYSIS")
    print("="*100)
    print(f"\n📊 Summary:")
    print(f"   Total comments: {len(comments_with_code)}")
    print(f"   PRs covered: {total_prs}")
    print(f"   Comments with code: {sum(1 for c in comments_with_code if c['code_snippet'])}")
    print(f"\n🤖 Next step: Claude will analyze these comments directly in the conversation")
    print(f"   and generate high-quality, actionable advice for each one.")


if __name__ == '__main__':
    main()
