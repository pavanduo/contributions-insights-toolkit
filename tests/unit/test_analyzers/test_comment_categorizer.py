"""
Tests for CommentCategorizer
"""

import pytest
from src.analyzers.comment_categorizer import CommentCategorizer


class TestCommentCategorizer:
    """Test comment categorization logic."""
    
    def test_categorize_rxjava(self):
        """Should categorize RxJava comments."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'Please use switchMap instead of flatMap here'}
        category = categorizer.categorize(comment)
        
        assert category == 'RxJava & Reactive'
    
    def test_categorize_coroutines(self):
        """Should categorize Coroutines comments."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'Use viewModelScope.launch for this coroutine'}
        category = categorizer.categorize(comment)
        
        assert category == 'Coroutines & Flow'
    
    def test_categorize_experiments(self):
        """Should categorize experiment comments."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'Make sure to call getConditionAndTreat for this experiment'}
        category = categorizer.categorize(comment)
        
        assert category == 'Experiments'
    
    def test_categorize_naming(self):
        """Should categorize naming comments."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'This variable name is confusing. Please rename it.'}
        category = categorizer.categorize(comment)
        
        assert category == 'Naming & Clarity'
    
    def test_categorize_testing(self):
        """Should categorize testing comments."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'Can you add unit tests for this method?'}
        category = categorizer.categorize(comment)
        
        assert category == 'Testing'
    
    def test_categorize_other(self):
        """Should categorize unmatched as Other."""
        categorizer = CommentCategorizer()
        
        # Use truly generic comment with no keywords
        comment = {'body': 'xyz abc 123'}
        category = categorizer.categorize(comment)
        
        assert category == 'Other'
    
    def test_categorize_all(self):
        """Should categorize multiple comments and group."""
        categorizer = CommentCategorizer()
        
        comments = [
            {'body': 'Use switchMap for this Observable'},
            {'body': 'Can you add unit tests for coverage?'},
            {'body': 'Use viewModelScope to launch coroutine'},
            {'body': 'More unit tests needed here'},
            {'body': 'flatMap usage issue with this Observable'}
        ]
        
        result = categorizer.categorize_all(comments)
        
        # Should have categories
        assert 'RxJava & Reactive' in result
        assert 'Testing' in result
        assert 'Coroutines & Flow' in result
        
        # Check counts
        assert len(result['RxJava & Reactive']) == 2  # switchMap + flatMap
        assert len(result['Testing']) == 2  # Two test comments
        assert len(result['Coroutines & Flow']) == 1
    
    def test_categorize_multiple_keywords(self):
        """Should pick best match when multiple keywords."""
        categorizer = CommentCategorizer()
        
        # Comment with multiple themes - should pick strongest
        comment = {'body': 'Please use switchMap and add unit tests for this RxJava code'}
        category = categorizer.categorize(comment)
        
        # Should be RxJava (multiple strong keywords: switchMap, RxJava)
        assert category == 'RxJava & Reactive'
    
    def test_case_insensitive(self):
        """Categorization should be case insensitive."""
        categorizer = CommentCategorizer()
        
        comment = {'body': 'Use RXJAVA Observable pattern'}
        category = categorizer.categorize(comment)
        
        assert category == 'RxJava & Reactive'
    
    def test_sorted_by_count(self):
        """categorize_all should sort by count descending."""
        categorizer = CommentCategorizer()
        
        comments = [
            {'body': 'add unit tests here'},
            {'body': 'need more unit tests'},
            {'body': 'unit tests required'},
            {'body': 'use switchMap'},
            {'body': 'experiment treatment'}
        ]
        
        result = categorizer.categorize_all(comments)
        categories = list(result.keys())
        
        # Testing should be first (3 comments)
        assert categories[0] == 'Testing'
        assert len(result['Testing']) == 3
