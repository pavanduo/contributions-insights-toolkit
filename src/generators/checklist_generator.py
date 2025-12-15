"""Generate personal pre-commit checklist from code review patterns."""

from pathlib import Path
from typing import Dict, List
from collections import defaultdict


class ChecklistGenerator:
    """Generate pre-commit checklist from analyzed comments."""
    
    def __init__(self, output_dir: Path):
        """Initialize generator."""
        self.output_dir = Path(output_dir)
    
    def generate(self, username: str, analyzed_data: Dict) -> str:
        """Generate checklist."""
        patterns = self._extract_patterns(analyzed_data)
        markdown = self._build_markdown(patterns, username)
        return str(self._save(markdown, username))
    
    def _extract_patterns(self, analyzed_data: Dict) -> Dict:
        """Extract patterns by category."""
        patterns = defaultdict(list)
        for cat, comments in analyzed_data.get('categorized', {}).items():
            patterns[cat] = self._patterns_from_comments(comments)
        return patterns
    
    def _patterns_from_comments(self, comments: List) -> List:
        """Extract patterns from comments."""
        items = []
        for item in comments[:10]:
            comment = item.get('comment', {})
            body = comment.get('body', '')
            if body and len(body) > 20:
                items.append({'text': body[:200], 'pr': comment.get('pr_number'), 'author': comment.get('author')})
        return items
    
    def _build_markdown(self, patterns: Dict, username: str) -> str:
        """Build markdown."""
        lines = self._header(username)
        lines.extend(self._categories(patterns))
        return '\n'.join(lines)
    
    def _header(self, username: str) -> List[str]:
        """Build header."""
        return [
            '# Code Review Pre-Commit Checklist', '',
            f'**Generated from:** {username}\'s code review analysis',
            '**Purpose:** Check your code against review patterns', '',
            '---', '', '## How to Use', '',
            '1. Review checklist before committing',
            '2. Check relevant categories',
            '3. Fix issues before pushing', '', '---', ''
        ]
    
    def _categories(self, patterns: Dict) -> List[str]:
        """Build categories."""
        lines = []
        sorted_cats = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
        for category, items in sorted_cats:
            if items:
                lines.append(f'## {category} ({len(items)} patterns)')
                lines.append('')
                lines.extend(self._category_items(items))
                lines.extend(['---', ''])
        return lines
    
    def _category_items(self, items: List) -> List[str]:
        """Build category items."""
        lines = []
        for idx, item in enumerate(items, 1):
            text = item['text'].replace('\n', ' ').strip()
            text = text[:147] + '...' if len(text) > 150 else text
            lines.append(f'- [ ] **{idx}.** {text}')
            lines.append(f'  - _From PR #{item["pr"]} by {item["author"]}_')
            lines.append('')
        return lines
    
    def _save(self, markdown: str, username: str) -> Path:
        """Save checklist."""
        path = self.output_dir / f'{username}_precommit_checklist.md'
        path.write_text(markdown, encoding='utf-8')
        return path
