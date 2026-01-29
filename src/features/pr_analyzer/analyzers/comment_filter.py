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
        body = (c.get('body') or '').strip()
        s, f = self._calc(body, c.get('author', ''), c.get('type', ''))
        return {**c, 'score': s, 'filter_flags': f}

    def _calc(self, body: str, author: str, ctype: str) -> tuple:
        """Calculate quality score."""
        if self._is_bot(author):
            return 0, ['BOT_AUTHOR']
        if any(p.search(body.lower()) for p in self._re_ign):
            return 0, ['IGNORED_PATTERN']
        return self._scorer.score(body, ctype)

    def _is_bot(self, author: str) -> bool:
        """Check if author is a bot."""
        return any(a.lower() in author.lower() for a in self._authors)

    def _partition(self, scored: List[Dict]) -> Dict[str, List]:
        """Partition comments by score threshold."""
        v = [c for c in scored if c['score'] >= self._threshold]
        return {'valid': v, 'ignored': [c for c in scored if c['score'] < self._threshold]}
