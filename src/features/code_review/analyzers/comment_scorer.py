"""Comment Scorer - Calculates quality scores for comments."""

from typing import Dict, List, Tuple
import re


class CommentScorer:
    """Scores comment quality based on content analysis."""

    def __init__(self, config: Dict):
        """Initialize scorer with config."""
        self._load_patterns(config)
        self._load_thresholds(config)

    def _load_patterns(self, config: Dict) -> None:
        """Load pattern configurations."""
        self._ack = config.get('ack_patterns', [])
        self._action_kw = config.get('actionable_keywords', [])
        self._ai_markers = config.get('ai_summary_markers', [])
        self._re_ack = [re.compile(r'\b' + re.escape(p) + r'\b', re.I) for p in self._ack]

    def _load_thresholds(self, config: Dict) -> None:
        """Load threshold configurations."""
        self._very_short = config.get('very_short_threshold', 20)
        self._short = config.get('short_threshold', 40)
        self._ack_max = config.get('ack_max_length', 100)

    def score(self, body: str, ctype: str) -> Tuple[int, List]:
        """Compute score with deductions and boosts."""
        s, f, ln = 50, [], len(body)
        s, f = self._len_deduct(s, f, body, ln)
        s, f = self._type_deduct(s, f, body, ctype, ln)
        s, f = self._boost(s, f, body, ln)
        return max(0, min(100, s)), f

    def _len_deduct(self, s: int, f: List, body: str, ln: int) -> Tuple[int, List]:
        """Deductions for length."""
        if ln < self._very_short:
            return s - 35, f + ['VERY_SHORT']
        if ln < self._short and '`' not in body:
            return s - 15, f + ['SHORT']
        return s, f

    def _type_deduct(self, s: int, f: List, body: str, ct: str, ln: int) -> Tuple[int, List]:
        """Deductions for type and patterns."""
        bl, act = body.lower(), self._is_act(body.lower())
        if ct == 'review' and any(m in body for m in self._ai_markers):
            s, f = s - 40, f + ['AI_SUMMARY']
        if ln < self._ack_max and not act and any(p.search(bl) for p in self._re_ack):
            s, f = s - 30, f + ['ACK_ONLY']
        if ct == 'review' and not act:
            s, f = s - 20, f + ['REVIEW_NO_ACTION']
        if ct == 'general':
            s, f = s - 10, f + ['GENERAL']
        return s, f

    def _boost(self, s: int, f: List, body: str, ln: int) -> Tuple[int, List]:
        """Apply boosts for positive indicators."""
        if self._is_act(body.lower()) and ln > 30:
            s, f = s + 30, f + ['+ACTIONABLE']
        if '?' in body and ln > 20:
            s, f = s + 15, f + ['+QUESTION']
        if '`' in body and ln > 15:
            s, f = s + 10, f + ['+CODE_REF']
        if ln > 80:
            s, f = s + 10, f + ['+SUBSTANTIVE']
        return s, f

    def _is_act(self, body: str) -> bool:
        """Check if comment has actionable content."""
        return any(kw in body for kw in self._action_kw)
