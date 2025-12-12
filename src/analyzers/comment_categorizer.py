"""
Comment Categorizer

Categorizes comments by theme/topic using keyword matching.
Focused on categorization logic only (SRP).
"""

from typing import Dict, List
import re


class CommentCategorizer:
    """Categorizes comments by technical themes."""
    
    # Theme definitions with keywords
    THEMES = {
        'RxJava & Reactive': [
            'observable', 'flowable', 'single', 'completable',
            'subscribe', 'disposable', 'rxjava', 'switchmap', 'flatmap'
        ],
        'Coroutines & Flow': [
            'coroutine', 'suspend', 'flow', 'collect', 'launch',
            'viewmodelscope', 'lifecyclescope', 'withcontext'
        ],
        'Experiments': [
            'experiment', 'treatment', 'control', 'variant',
            'gettreatment', 'ab test', 'feature flag'
        ],
        'Naming & Clarity': [
            'rename', 'naming', 'confusing', 'unclear', 'misleading',
            'better name', 'more descriptive'
        ],
        'Architecture': [
            'refactor', 'extract', 'separate', 'architecture',
            'design pattern', 'separation of concerns', 'viewmodel', 'repository'
        ],
        'Logic & Correctness': [
            'bug', 'incorrect', 'wrong', 'error', 'issue',
            'edge case', 'crash', 'missing check'
        ],
        'Testing': [
            'unit test', 'test case', 'mock', 'mockk', 'verify',
            'assert', 'integration test', 'test coverage'
        ],
        'Documentation': [
            'kdoc', 'javadoc', 'documentation', 'comment', 'explain',
            '@param', '@return', '@throws'
        ],
        'Performance': [
            'performance', 'optimize', 'memory leak', 'slow',
            'inefficient', 'cache', 'lazy init'
        ],
        'Android & Lifecycle': [
            'activity', 'fragment', 'lifecycle', 'oncreate',
            'context leak', 'configuration change'
        ],
        'Jetpack Compose': [
            '@composable', 'remember', 'compose', 'launchedeffect',
            'derivedstateof', 'recomposition'
        ],
        'Kotlin Idioms': [
            'idiomatic kotlin', 'let', 'apply', 'also', 'run',
            'data class', 'sealed class', 'when expression', 'extension function'
        ],
        'Code Style': [
            'lint', 'code style', 'format', 'indentation',
            'unused import', 'deprecated'
        ],
        'Null Safety': [
            'null safety', 'nullable', 'elvis operator',
            'safe call', 'non-null', '!!', '?.'
        ]
    }
    
    def categorize(self, comment: Dict) -> str:
        """
        Categorize a single comment by theme.
        
        Returns:
            Theme name or 'Other'
        """
        body = (comment.get('body') or comment.get('comment_body', '')).lower()
        
        # Score each theme
        theme_scores = {}
        for theme, keywords in self.THEMES.items():
            score = sum(1 for kw in keywords if kw.lower() in body)
            if score > 0:
                theme_scores[theme] = score
        
        # Return best match or 'Other'
        if theme_scores:
            return max(theme_scores.items(), key=lambda x: x[1])[0]
        return 'Other'
    
    def categorize_all(self, comments: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Categorize all comments by theme.
        
        Returns:
            Dict mapping theme names to lists of comments
        """
        categorized = {}
        
        for comment in comments:
            theme = self.categorize(comment)
            if theme not in categorized:
                categorized[theme] = []
            categorized[theme].append(comment)
        
        # Sort themes by count (descending)
        return dict(sorted(
            categorized.items(),
            key=lambda x: len(x[1]),
            reverse=True
        ))
