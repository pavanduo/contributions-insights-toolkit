"""Code quality analysis utilities."""


def _categorize_code_snippet(code: str) -> str:
    """Categorize code snippet by type."""
    if code.startswith('[NO CODE AVAILABLE]'):
        return 'failed'
    elif code.startswith('[CONTEXT FROM COMMENT]'):
        return 'comment_context'
    elif '```' in code or ('\n' in code and len(code) > 100 and not code.startswith('[')):
        return 'real_code'
    elif '`' in code:
        return 'inline_code'
    else:
        return 'real_code'


def _count_by_category(comments_with_real_code: list) -> dict:
    """Count comments by code quality category."""
    counts = {'real_code': 0, 'comment_context': 0, 'inline_code': 0, 'failed': 0}
    for c in comments_with_real_code:
        category = _categorize_code_snippet(c['code_snippet'])
        counts[category] += 1
    return counts


def _print_quality_stats(counts: dict, total: int) -> None:
    """Print code quality statistics."""
    print(f"\n📊 Code Quality:")
    print(f"   ✅ Real code from GitHub: {counts['real_code']} ({counts['real_code']/total*100:.1f}%)")
    print(f"   📝 Comment-based context: {counts['comment_context']} ({counts['comment_context']/total*100:.1f}%)")
    if counts['inline_code'] > 0:
        print(f"   💬 Inline code snippets: {counts['inline_code']} ({counts['inline_code']/total*100:.1f}%)")
    if counts['failed'] > 0:
        print(f"   ❌ No context available: {counts['failed']} ({counts['failed']/total*100:.1f}%)")
    total_usable = counts['real_code'] + counts['comment_context'] + counts['inline_code']
    print(f"\n✅ TOTAL USABLE CONTEXT: {total_usable}/{total} ({total_usable/total*100:.1f}%)")


def analyze_code_quality(comments_with_real_code) -> Any:
    """Analyze and print code quality statistics. SLAP: count → print → return."""
    counts = _count_by_category(comments_with_real_code)
    _print_quality_stats(counts, len(comments_with_real_code))
    return counts['failed']
