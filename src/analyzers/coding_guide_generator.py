"""
Coding standards guide generator.
Categorizes comments into coding standards with confidence scoring.
"""

import re
from typing import List, Dict, Tuple
from collections import Counter, defaultdict


class CodingGuideGenerator:
    """Generates coding standards guide from PR comments."""
    
    # Comprehensive categorization with keywords
    CATEGORIES = {
        'Testing & Test Coverage': [
            'test', 'unittest', 'mock', 'coverage', 'assert', 'testcase',
            'junit', 'espresso', 'robolectric', '@test', 'verify', 'stub'
        ],
        'Naming Conventions': [
            'name', 'rename', 'variable', 'function name', 'constant',
            'naming', 'identifier', 'camelcase', 'snake_case', 'better name'
        ],
        'Code Documentation': [
            'comment', 'doc', 'documentation', 'javadoc', 'kdoc',
            'docstring', 'readme', '@param', '@return', 'explain'
        ],
        'RxJava & Coroutines': [
            'rx', 'rxjava', 'observable', 'coroutine', 'suspend', 'flow',
            'dispatcher', 'viewmodelscope', 'lifecyclescope', 'async'
        ],
        'Experiments & A/B Testing': [
            'experiment', 'treatment', 'control', 'a/b', 'gettreatment',
            'exposure', 'variant', 'overtreatment', 'logging experiment'
        ],
        'Code Quality & Refactoring': [
            'refactor', 'clean', 'simplify', 'duplicate', 'smell',
            'extract', 'reuse', 'dry', 'solid', 'complexity'
        ],
        'Architecture & Design Patterns': [
            'architecture', 'design', 'pattern', 'interface', 'abstract',
            'dependency', 'injection', 'separation', 'solid', 'mvvm'
        ],
        'Null Safety & Error Handling': [
            'null', 'nullable', 'npe', 'nullpointer', 'error handling',
            'exception', 'try-catch', 'safe', '?:', '!!', 'Elvis'
        ],
        'Performance & Optimization': [
            'performance', 'slow', 'optimize', 'cache', 'memory',
            'leak', 'efficient', 'lazy', 'heap', 'allocation'
        ],
        'Thread Safety & Concurrency': [
            'thread', 'synchronize', 'concurrent', 'race condition',
            'deadlock', 'atomic', 'volatile', 'main thread', 'background'
        ],
        'UI/UX & Jetpack Compose': [
            'ui', 'ux', 'view', 'layout', 'compose', 'composable',
            'remember', 'recomposition', 'modifier', 'theme', 'design'
        ],
        'Resource Management': [
            'resource', 'string', 'drawable', 'color', 'dimen',
            'leak', 'close', 'dispose', 'lifecycle', 'cleanup'
        ],
        'Security & Permissions': [
            'security', 'auth', 'permission', 'vulnerability', 'encrypt',
            'token', 'api key', 'sensitive', 'gdpr', 'privacy'
        ],
        'Code Style & Formatting': [
            'format', 'style', 'indent', 'spacing', 'lint',
            'ktlint', 'detekt', 'convention', 'consistency'
        ],
        'Logical Correctness': [
            'bug', 'incorrect', 'wrong', 'fix', 'issue',
            'edge case', 'boundary', 'logic error', 'mistake'
        ],
        'Dependency Management': [
            'dependency', 'gradle', 'version', 'update', 'library',
            'package', 'import', 'conflict', 'transitive'
        ],
    }
    
    def categorize_comment(self, comment_body: str) -> List[Tuple[str, float]]:
        """
        Categorize a comment with confidence scores.
        
        Args:
            comment_body: The comment text
            
        Returns:
            List of (category, confidence_score) tuples, sorted by confidence
        """
        body_lower = comment_body.lower()
        scores = {}
        
        for category, keywords in self.CATEGORIES.items():
            matches = sum(1 for keyword in keywords if keyword in body_lower)
            if matches > 0:
                # Confidence based on number of keyword matches
                confidence = min(matches / 3.0, 1.0)  # Cap at 1.0
                scores[category] = confidence
        
        # Sort by confidence (highest first)
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    def categorize_all_comments(self, comments: List[Dict]) -> Dict:
        """
        Categorize all comments with confidence scoring.
        
        Args:
            comments: List of comment dictionaries
            
        Returns:
            Dictionary with categorized comments and metadata
        """
        categorized = defaultdict(list)
        
        for comment in comments:
            categories = self.categorize_comment(comment['body'])
            
            if categories:
                # Assign to primary (highest confidence) category
                primary_category = categories[0][0]
                confidence = categories[0][1]
                
                # Store with all matching categories
                categorized[primary_category].append({
                    **comment,
                    'primary_category': primary_category,
                    'confidence': confidence,
                    'all_categories': categories
                })
            else:
                # Uncategorized
                categorized['Uncategorized'].append({
                    **comment,
                    'primary_category': 'Uncategorized',
                    'confidence': 0.0,
                    'all_categories': []
                })
        
        return dict(categorized)
    
    def deduplicate_comments(self, categorized: Dict) -> Dict:
        """
        Remove duplicate comments across categories.
        Each unique comment appears only in its highest-scored category.
        
        Args:
            categorized: Dictionary of categorized comments
            
        Returns:
            Deduplicated dictionary
        """
        # Track seen comments by URL (unique identifier)
        seen_urls = set()
        deduped = {}
        
        # Process categories in order (already sorted by confidence)
        for category, comments in categorized.items():
            deduped[category] = []
            
            for comment in comments:
                url = comment.get('url', '')
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    deduped[category].append(comment)
        
        return deduped
    
    def generate_category_stats(self, categorized: Dict) -> Dict:
        """Generate statistics for categories."""
        stats = {}
        
        for category, comments in categorized.items():
            avg_confidence = sum(c.get('confidence', 0) for c in comments) / len(comments) if comments else 0
            
            stats[category] = {
                'count': len(comments),
                'avg_confidence': round(avg_confidence, 2),
                'unique_authors': len(set(c['author'] for c in comments))
            }
        
        return stats

