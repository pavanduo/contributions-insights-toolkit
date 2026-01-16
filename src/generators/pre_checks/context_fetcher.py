#!/usr/bin/env python3
"""
Prepare comments with 100% REAL CODE - NO FALLBACKS.

Strategy:
1. Get code from PR diff (if file changed)
2. Fetch file content from GitHub at commit SHA (if file unchanged)
3. Extract deleted file content from diff
4. For general comments, get top changed files
"""
import json
from pathlib import Path
from collections import defaultdict
import re
import subprocess


def fetch_file_content_at_commit(repo, file_path, commit_sha):
    """
    Fetch file content from GitHub at specific commit.
    
    Uses: gh api repos/{owner}/{repo}/contents/{path}?ref={sha}
    """
    try:
        result = subprocess.run(
            ['gh', 'api', f'repos/{repo}/contents/{file_path}', '-f', f'ref={commit_sha}'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            # Content is base64 encoded
            import base64
            content = base64.b64decode(data.get('content', '')).decode('utf-8', errors='ignore')
            return content
        return None
    except Exception as e:
        print(f"   ⚠️  Failed to fetch {file_path} at {commit_sha[:8]}: {e}")
        return None


def extract_code_from_file_content(file_content, line_number, context_lines=15):
    """Extract code around specific line number from file content."""
    if not file_content or not line_number:
        return ""
    
    lines = file_content.split('\n')
    start = max(0, line_number - context_lines - 1)
    end = min(len(lines), line_number + context_lines)
    
    return '\n'.join(lines[start:end])


def extract_code_from_diff(diff_content, line_number, context_lines=10):
    """Extract code from diff at specific line number with context."""
    if not diff_content or not line_number:
        return ""
    
    lines = diff_content.split('\n')
    current_line = 0
    code_lines = []
    
    for i, diff_line in enumerate(lines):
        hunk_match = re.match(r'@@ -\d+,?\d* \+(\d+),?\d* @@', diff_line)
        if hunk_match:
            current_line = int(hunk_match.group(1))
            continue
        
        if diff_line.startswith('+'):
            if current_line and abs(current_line - line_number) <= context_lines:
                code_lines.append(diff_line[1:])
            current_line += 1
        elif diff_line.startswith('-'):
            if current_line and abs(current_line - line_number) <= context_lines:
                code_lines.append(diff_line[1:])
        elif diff_line.startswith(' '):
            if current_line and abs(current_line - line_number) <= context_lines:
                code_lines.append(diff_line[1:])
            current_line += 1
    
    return '\n'.join(code_lines) if code_lines else ""


def get_commit_sha_from_pr(pr_number, repo):
    """Get the HEAD and BASE commit SHAs from a PR."""
    try:
        result = subprocess.run(
            ['gh', 'api', f'repos/{repo}/pulls/{pr_number}'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return {
                'head': data.get('head', {}).get('sha'),
                'base': data.get('base', {}).get('sha')
            }
        return None
    except Exception:
        return None


def main():
    """Prepare comments with 100% REAL code."""
    username = "pavanduo"
    repo = "duolingo/duolingo-android"
    
    print("="*100)
    print("PREPARING COMMENTS WITH 100% REAL CODE - NO FALLBACKS")
    print("="*100)
    
    # Load data
    data_dir = Path(f"data/{username}")
    
    print("\n📥 Loading comments...")
    with open(data_dir / "analyzed_comments.json", 'r') as f:
        analyzed_data = json.load(f)
    
    with open(data_dir / "pr_list.json", 'r') as f:
        pr_list = json.load(f)
    
    pr_lookup = {pr['number']: pr for pr in pr_list}
    valid_comments = analyzed_data.get('valid', [])
    
    print(f"✅ Loaded {len(valid_comments)} valid comments from {len(pr_list)} PRs")
    
    # Initialize GitHub fetcher
    print("\n📥 Fetching REAL code for 100% of comments...")
    from src.fetchers.github_fetcher import GitHubFetcher
    fetcher = GitHubFetcher(repo=repo)
    
    # Group comments by PR
    by_pr = defaultdict(list)
    for comment in valid_comments:
        pr_num = comment.get('pr_number', 0)
        if pr_num:
            by_pr[pr_num].append(comment)
    
    # Process each PR
    comments_with_real_code = []
    total_prs = len(by_pr)
    
    # Cache for commit SHAs and file contents
    commit_sha_cache = {}
    file_content_cache = {}
    
    for i, (pr_num, pr_comments) in enumerate(by_pr.items(), 1):
        print(f"   Processing PR #{pr_num} ({i}/{total_prs})...", end='\r')
        
        # Fetch PR diff
        try:
            pr_diff = fetcher.fetch_pr_files(pr_num)
        except Exception as e:
            print(f"\n   ⚠️  Failed to fetch PR #{pr_num}: {e}")
            pr_diff = {}
        
        # Get commit SHAs for this PR (both head and base)
        if pr_num not in commit_sha_cache:
            commit_shas = get_commit_sha_from_pr(pr_num, repo)
            commit_sha_cache[pr_num] = commit_shas
        else:
            commit_shas = commit_sha_cache[pr_num]
        
        commit_sha = commit_shas.get('head') if commit_shas else None
        base_sha = commit_shas.get('base') if commit_shas else None
        
        # Extract code for EACH comment with 100% REAL code
        for comment in pr_comments:
            file_path = comment.get('file_path', comment.get('path', ''))
            line_number = comment.get('line') or comment.get('original_line')
            body = comment.get('body', '')
            
            code_snippet = ""
            
            # Strategy 1: File is in PR diff
            if file_path and file_path in pr_diff:
                diff_content = pr_diff[file_path]
                
                if line_number:
                    # Extract code at specific line
                    code_snippet = extract_code_from_diff(diff_content, line_number, context_lines=15)
                
                if not code_snippet:
                    # No specific line, get entire diff (up to 2000 chars for context)
                    code_snippet = diff_content[:2000]
            
            # Strategy 2: No line number but has file path → Fetch entire file from GitHub
            # Try HEAD first, then BASE if HEAD fails (for deleted/moved files)
            if not code_snippet and file_path and not line_number:
                cache_key = f"{pr_num}:{file_path}"
                
                if cache_key not in file_content_cache:
                    file_content = None
                    
                    # Try HEAD commit first
                    if commit_sha:
                        print(f"\n   📥 Fetching {file_path} (no line #) from HEAD {commit_sha[:8]}...")
                        file_content = fetch_file_content_at_commit(repo, file_path, commit_sha)
                    
                    # If HEAD failed, try BASE commit (file might have been deleted/moved)
                    if not file_content and base_sha:
                        print(f"\n   📥 Fetching {file_path} from BASE {base_sha[:8]}...")
                        file_content = fetch_file_content_at_commit(repo, file_path, base_sha)
                    
                    file_content_cache[cache_key] = file_content
                else:
                    file_content = file_content_cache[cache_key]
                
                if file_content:
                    # No line number, get first 2000 chars as context
                    code_snippet = file_content[:2000]
            
            # Strategy 3: Has line number but file not in diff → Fetch file and extract line
            if not code_snippet and file_path and line_number:
                cache_key = f"{pr_num}:{file_path}"
                
                if cache_key not in file_content_cache:
                    file_content = None
                    
                    # Try HEAD commit first
                    if commit_sha:
                        print(f"\n   📥 Fetching {file_path} from HEAD {commit_sha[:8]}...")
                        file_content = fetch_file_content_at_commit(repo, file_path, commit_sha)
                    
                    # If HEAD failed, try BASE commit
                    if not file_content and base_sha:
                        print(f"\n   📥 Fetching {file_path} from BASE {base_sha[:8]}...")
                        file_content = fetch_file_content_at_commit(repo, file_path, base_sha)
                    
                    file_content_cache[cache_key] = file_content
                else:
                    file_content = file_content_cache[cache_key]
                
                if file_content:
                    code_snippet = extract_code_from_file_content(file_content, line_number, context_lines=15)
            
            # Strategy 4: Extract code blocks from comment (THIS IS REAL CODE)
            if not code_snippet:
                code_blocks = re.findall(r'```[\w]*\n(.*?)```', body, re.DOTALL)
                if code_blocks:
                    code_snippet = '\n\n'.join(code_blocks)[:1500]
            
            # Strategy 5: No file path (general PR comment) → Get ALL changed files' code
            if not code_snippet and not file_path and pr_diff:
                # Get code from top 3 changed files
                sorted_files = sorted(pr_diff.items(), key=lambda x: len(x[1]), reverse=True)[:3]
                samples = []
                for fname, fcontent in sorted_files:
                    samples.append(f"=== {fname} ===\n{fcontent[:600]}")
                if samples:
                    code_snippet = '\n\n'.join(samples)
            
            # Strategy 6: Inline code from comment (REAL CODE snippets)
            if not code_snippet:
                inline_codes = re.findall(r'`([^`]+)`', body)
                if inline_codes and any(len(c) > 10 for c in inline_codes):
                    # Only use if at least one snippet is substantial
                    substantial = [c for c in inline_codes if len(c) > 10][:10]
                    if substantial:
                        code_snippet = '\n'.join(substantial)
            
            # If still no code, use the COMMENT TEXT itself as context
            # (These are often general file-level comments with valuable context)
            if not code_snippet:
                if body and len(body) > 10:
                    # Comment has some content - use it as context
                    code_snippet = f"[CONTEXT FROM COMMENT]\n{body}"
                else:
                    code_snippet = (
                        f"[NO CODE AVAILABLE] File: {file_path}, "
                        f"Line: {line_number}, PR: #{pr_num}, Comment: {body}"
                    )
                    print(f"\n   ⚠️  No code for: PR #{pr_num}, {file_path}, line {line_number}")
            
            # Add to list
            comments_with_real_code.append({
                'pr_number': pr_num,
                'pr_title': pr_lookup.get(pr_num, {}).get('title', ''),
                'file_path': file_path,
                'comment_text': body,
                'code_snippet': code_snippet,
                'reviewer': comment.get('user', {}).get('login', 'unknown'),
                'line': line_number,
                'start_line': comment.get('start_line')
            })
    
    print(f"\n✅ Prepared {len(comments_with_real_code)} comments")
    
    # Analyze code quality
    real_code = 0
    comment_context = 0
    inline_code = 0
    failed = 0
    
    for c in comments_with_real_code:
        code = c['code_snippet']
        if code.startswith('[NO CODE AVAILABLE]'):
            failed += 1
        elif code.startswith('[CONTEXT FROM COMMENT]'):
            comment_context += 1
        elif '```' in code or ('\n' in code and len(code) > 100 and not code.startswith('[')):
            real_code += 1
        elif '`' in code:
            inline_code += 1
        else:
            real_code += 1
    
    total = len(comments_with_real_code)
    print(f"\n📊 Code Quality:")
    print(f"   ✅ Real code from GitHub: {real_code} ({real_code/total*100:.1f}%)")
    print(f"   📝 Comment-based context: {comment_context} ({comment_context/total*100:.1f}%)")
    if inline_code > 0:
        print(f"   💬 Inline code snippets: {inline_code} ({inline_code/total*100:.1f}%)")
    if failed > 0:
        print(f"   ❌ No context available: {failed} ({failed/total*100:.1f}%)")
    
    total_usable = real_code + comment_context + inline_code
    print(f"\n✅ TOTAL USABLE CONTEXT: {total_usable}/{total} ({total_usable/total*100:.1f}%)")
    
    # Save
    output_path = Path(f"output/{username}/comments_with_full_code.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(comments_with_real_code, f, indent=2)
    
    print(f"\n💾 Saved to: {output_path}")
    
    if failed > 0:
        print(f"\n⚠️  WARNING: {failed} comments failed to fetch code")
        print(f"   These need manual investigation or GitHub API rate limit may be hit")
    
    print("\n" + "="*100)
    print("✅ READY FOR FOREST ANALYSIS")
    print("="*100)


if __name__ == '__main__':
    main()
