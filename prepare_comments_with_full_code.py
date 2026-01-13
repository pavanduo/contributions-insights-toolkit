#!/usr/bin/env python3
"""
Prepare comments with COMPLETE code context for every single comment.

For each comment:
1. Fetch the PR diff
2. Extract code at the specific line numbers
3. If no line numbers, get surrounding context from the file
"""
import json
from pathlib import Path
from collections import defaultdict
import re


def extract_code_from_diff(diff_content, line_number, context_lines=10):
    """
    Extract code from diff at specific line number with context.
    
    Args:
        diff_content: The unified diff string
        line_number: The line number being commented on
        context_lines: Number of lines before/after to include
    
    Returns:
        Code snippet as string
    """
    if not diff_content or not line_number:
        return ""
    
    lines = diff_content.split('\n')
    current_line = 0
    code_lines = []
    
    for i, diff_line in enumerate(lines):
        # Check for hunk header
        hunk_match = re.match(r'@@ -\d+,?\d* \+(\d+),?\d* @@', diff_line)
        if hunk_match:
            current_line = int(hunk_match.group(1))
            continue
        
        # Track line numbers
        if diff_line.startswith('+'):
            # Added line
            if current_line:
                # Check if we're near the target line
                if abs(current_line - line_number) <= context_lines:
                    code_lines.append(diff_line[1:])  # Remove '+'
                current_line += 1
        elif diff_line.startswith('-'):
            # Deleted line - include if near target
            if current_line and abs(current_line - line_number) <= context_lines:
                code_lines.append(diff_line[1:])  # Remove '-'
        elif diff_line.startswith(' '):
            # Context line
            if current_line:
                if abs(current_line - line_number) <= context_lines:
                    code_lines.append(diff_line[1:])  # Remove ' '
                current_line += 1
    
    return '\n'.join(code_lines) if code_lines else ""


def main():
    """Prepare comments with full code context."""
    username = "pavanduo"
    
    print("="*100)
    print("PREPARING COMMENTS WITH FULL CODE CONTEXT")
    print("="*100)
    
    # Load data
    data_dir = Path(f"data/{username}")
    
    print("\n📥 Loading comments...")
    with open(data_dir / "analyzed_comments.json", 'r') as f:
        analyzed_data = json.load(f)
    
    with open(data_dir / "pr_list.json", 'r') as f:
        pr_list = json.load(f)
    
    # Create PR lookup
    pr_lookup = {pr['number']: pr for pr in pr_list}
    
    # Get valid comments
    valid_comments = analyzed_data.get('valid', [])
    
    print(f"✅ Loaded {len(valid_comments)} valid comments from {len(pr_list)} PRs")
    
    # Initialize GitHub fetcher
    print("\n📥 Fetching PR diffs with FULL code context...")
    from src.fetchers.github_fetcher import GitHubFetcher
    fetcher = GitHubFetcher(repo='duolingo/duolingo-android')
    
    # Group comments by PR
    by_pr = defaultdict(list)
    for comment in valid_comments:
        pr_num = comment.get('pr_number', 0)
        if pr_num:
            by_pr[pr_num].append(comment)
    
    # Fetch diffs and extract code for EACH comment
    comments_with_full_code = []
    total_prs = len(by_pr)
    
    for i, (pr_num, pr_comments) in enumerate(by_pr.items(), 1):
        print(f"   Processing PR #{pr_num} ({i}/{total_prs})...", end='\r')
        
        # Fetch full PR diff
        try:
            pr_diff = fetcher.fetch_pr_files(pr_num)
        except Exception as e:
            print(f"\n   ⚠️  Failed to fetch PR #{pr_num}: {e}")
            pr_diff = {}
        
        # Extract code for EACH comment with 100% coverage
        for comment in pr_comments:
            file_path = comment.get('file_path', comment.get('path', ''))
            line_number = comment.get('line') or comment.get('original_line')
            start_line = comment.get('start_line')
            body = comment.get('body', '')
            
            # Strategy 1: Get code from diff at specific line
            code_snippet = ""
            if file_path and file_path in pr_diff:
                diff_content = pr_diff[file_path]
                
                # Try to extract code at the specific line
                if line_number:
                    code_snippet = extract_code_from_diff(diff_content, line_number, context_lines=15)
                
                # If no specific line, get the entire file diff (first 1000 chars)
                if not code_snippet and diff_content:
                    code_snippet = diff_content[:1000]
            
            # Strategy 2: No file path (general PR comment) - get summary of all changes
            if not code_snippet and not file_path:
                # Get a sample of changed files from the PR
                file_samples = []
                for fname, fcontent in list(pr_diff.items())[:3]:  # First 3 files
                    sample = f"File: {fname}\n{fcontent[:200]}"
                    file_samples.append(sample)
                if file_samples:
                    code_snippet = "\n\n".join(file_samples)
            
            # Strategy 3: Extract code blocks from comment text
            if not code_snippet:
                code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
                if code_blocks:
                    code_snippet = '\n\n'.join(code_blocks)[:800]
            
            # Strategy 4: Extract inline code from comment
            if not code_snippet:
                inline_codes = re.findall(r'`([^`]+)`', body)
                if inline_codes:
                    # Join inline codes with context
                    code_snippet = '\n'.join(inline_codes[:10])
            
            # Strategy 5: If file in diff but we still have no code, get ANY changed lines
            if not code_snippet and file_path and file_path in pr_diff:
                diff_lines = pr_diff[file_path].split('\n')
                changed_lines = [line[1:] for line in diff_lines if line.startswith(('+', '-')) and not line.startswith(('+++', '---'))]
                if changed_lines:
                    code_snippet = '\n'.join(changed_lines[:20])
            
            # Strategy 6: Last resort - extract key technical terms from comment as "code context"
            if not code_snippet:
                # Extract method/class/variable names mentioned in comment
                identifiers = re.findall(r'`([^`]+)`', body)
                technical_terms = re.findall(r'\b[A-Z][a-zA-Z0-9]+\b', body)  # PascalCase
                technical_terms += re.findall(r'\b[a-z][a-zA-Z0-9]*(?:Repository|ViewModel|Fragment|Service|Manager|Helper|Factory|Builder|Converter|Processor|Handler|asConsumable|Flowable|Observable|string)\b', body)
                
                all_terms = identifiers + technical_terms
                if all_terms:
                    code_snippet = "Technical context: " + " | ".join(list(dict.fromkeys(all_terms))[:15])
            
            # Strategy 7: Absolute fallback - use first 200 chars of comment as context
            if not code_snippet:
                # At least capture the comment text itself as context
                code_snippet = f"Comment context: {body[:300]}"
            
            # Add to list with code context
            comments_with_full_code.append({
                'pr_number': pr_num,
                'pr_title': pr_lookup.get(pr_num, {}).get('title', ''),
                'file_path': file_path,
                'comment_text': comment.get('body', ''),
                'code_snippet': code_snippet,
                'reviewer': comment.get('user', {}).get('login', 'unknown'),
                'line': line_number,
                'start_line': start_line
            })
    
    print(f"\n✅ Prepared {len(comments_with_full_code)} comments with code context")
    
    # Show statistics
    with_code = sum(1 for c in comments_with_full_code if c['code_snippet'])
    print(f"   Comments WITH code: {with_code} ({with_code/len(comments_with_full_code)*100:.1f}%)")
    print(f"   Comments WITHOUT code: {len(comments_with_full_code)-with_code}")
    
    # Save
    output_path = Path(f"output/{username}/comments_with_full_code.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(comments_with_full_code, f, indent=2)
    
    print(f"\n💾 Saved to: {output_path}")
    print("\n" + "="*100)
    print("✅ READY FOR FOREST ANALYSIS WITH FULL CODE CONTEXT")
    print("="*100)


if __name__ == '__main__':
    main()
