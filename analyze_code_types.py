#!/usr/bin/env python3
"""Analyze types of code context in comments."""
import json

with open('output/pavanduo/comments_with_full_code.json', 'r') as f:
    comments = json.load(f)

# Categorize by type of code
from_diff = []
from_comment_code_block = []
from_inline_code = []
from_technical_terms = []
from_comment_fallback = []

for c in comments:
    code = c.get('code_snippet', '')
    
    if code.startswith('Comment context:'):
        from_comment_fallback.append(c)
    elif code.startswith('Technical context:'):
        from_technical_terms.append(c)
    elif code.count('`') > 3 or '```' in code:
        from_comment_code_block.append(c)
    elif '|' in code and len(code) < 200:
        from_inline_code.append(c)
    else:
        from_diff.append(c)

total = len(comments)
print(f'Total comments: {total}')
print(f'')
print(f'✅ Code from PR diff: {len(from_diff)} ({len(from_diff)/total*100:.1f}%)')
print(f'✅ Code from comment blocks: {len(from_comment_code_block)} ({len(from_comment_code_block)/total*100:.1f}%)')
print(f'⚠️  Inline code snippets: {len(from_inline_code)} ({len(from_inline_code)/total*100:.1f}%)')
print(f'⚠️  Technical terms: {len(from_technical_terms)} ({len(from_technical_terms)/total*100:.1f}%)')
print(f'❌ Comment text fallback: {len(from_comment_fallback)} ({len(from_comment_fallback)/total*100:.1f}%)')
print(f'')
print(f'REAL CODE (diff + blocks): {len(from_diff) + len(from_comment_code_block)} ({(len(from_diff) + len(from_comment_code_block))/total*100:.1f}%)')
print(f'WEAK FALLBACK: {len(from_technical_terms) + len(from_comment_fallback)} ({(len(from_technical_terms) + len(from_comment_fallback))/total*100:.1f}%)')

print(f'\n{"="*80}')
print(f'COMMENTS USING FALLBACK ({len(from_comment_fallback)} items):')
print(f'{"="*80}\n')

for i, c in enumerate(from_comment_fallback[:20], 1):
    print(f'{i}. PR #{c["pr_number"]}: {c["pr_title"][:50]}')
    print(f'   File: {c["file_path"]}')
    print(f'   Comment: {c["comment_text"][:80]}...')
    print(f'   "Code": {c["code_snippet"][:100]}...')
    print()

if len(from_comment_fallback) > 20:
    print(f'... and {len(from_comment_fallback) - 20} more')

print(f'\n{"="*80}')
print(f'COMMENTS USING TECHNICAL TERMS ({len(from_technical_terms)} items):')
print(f'{"="*80}\n')

for i, c in enumerate(from_technical_terms[:10], 1):
    print(f'{i}. PR #{c["pr_number"]}: {c["pr_title"][:50]}')
    print(f'   File: {c["file_path"]}')
    print(f'   Comment: {c["comment_text"][:80]}...')
    print(f'   "Code": {c["code_snippet"][:100]}...')
    print()

if len(from_technical_terms) > 10:
    print(f'... and {len(from_technical_terms) - 10} more')
