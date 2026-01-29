"""Comment Filter - Quality-based filtering."""

from typing import Dict, List
import re
from src.features.pr_analyzer.analyzers.comment_scorer import CommentScorer


class CommentFilter:
    """Filters comments with quality scoring."""

    def __init__(self, config: Dict = None):
        """Initialize filter with config."""
        self._cfg = config or {}
        self._load_config()

    def filter_comments(self, comments: List[Dict]) -> Dict[str, List]:
        """Filter comments into valid and ignored."""
        scored = [self._score_comment(c) for c in comments]
        return self._partition(scored)

    def is_valid(self, comment: Dict) -> bool:
        """Check if comment is valid."""
        return self._score_comment(comment)['score'] >= self._threshold

    def _load_config(self) -> None:
        """Load filter configuration."""
        self._authors = self._cfg.get('ignored_authors', [])
        self._patterns = self._cfg.get('ignored_patterns', [])
        self._threshold = self._cfg.get('quality_threshold', 65)
        self._re_ign = [re.compile(p, re.I) for p in self._patterns]
        self._scorer = CommentScorer(self._cfg)

    def _score_comment(self, c: Dict) -> Dict:
        """Score a comment's quality."""
        s, f = self._calc(c)
        return {**c, 'score': s, 'filter_flags': f}

    def _calc(self, c: Dict) -> tuple:
        """Calculate quality score."""
        author = c.get('author', '')
        if self._is_self_comment(c):
            return 0, ['SELF_COMMENT']
        if self._is_bot(author):
            return 0, ['BOT_AUTHOR']
        body = (c.get('body') or '').strip()
        if any(p.search(body.lower()) for p in self._re_ign):
            return 0, ['IGNORED_PATTERN']
        return self._scorer.score(body, c.get('type', ''))

    def _is_self_comment(self, c: Dict) -> bool:
        """Check if comment author is the PR author."""
        author = (c.get('author') or '').lower()
        pr_author = (c.get('pr_author') or '').lower()
        return author and pr_author and author == pr_author

    def _is_bot(self, author: str) -> bool:
        """Check if author is a bot."""
        return any(a.lower() in author.lower() for a in self._authors)

    def _partition(self, scored: List[Dict]) -> Dict[str, List]:
        """Partition comments by score threshold."""
        v = [c for c in scored if c['score'] >= self._threshold]
        return {'valid': v, 'ignored': [c for c in scored if c['score'] < self._threshold]}
