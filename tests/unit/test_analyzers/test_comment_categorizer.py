"""
Tests for CommentCategorizer
"""

import pytest
from src.analyzers.comment_categorizer import CommentCategorizer


class TestCommentCategorizer:
    """Test comment categorization logic."""
    
    @pytest.fixture
    def category_definitions(self):
        """Standard category definitions."""
        return {
            'RxJava & Reactive': ['rxjava', 'switchmap', 'flatmap', 'observable'],
            'Coroutines & Flow': ['coroutine', 'viewmodelscope', 'launch', 'flow'],
            'Experiments': ['experiment', 'treatment', 'control'],
            'Naming': ['rename', 'naming', 'name'],
            'Testing': ['test', 'mock', 'verify'],
            'Documentation': ['documentation', 'kdoc', 'javadoc']
        }
    
    @pytest.fixture
    def categorizer(self, category_definitions):
        """Create categorizer with definitions."""
        return CommentCategorizer(category_definitions)
    
    def test_categorize_rxjava(self, categorizer):
        """Should categorize RxJava comments."""
        result = categorizer.categorize('Please use switchMap instead of flatMap here')
        assert result == 'RxJava & Reactive'
    
    def test_categorize_coroutines(self, categorizer):
        """Should categorize Coroutines comments."""
        result = categorizer.categorize('Use viewModelScope.launch for this coroutine')
        assert result == 'Coroutines & Flow'
    
    def test_categorize_experiments(self, categorizer):
        """Should categorize Experiment comments."""
        result = categorizer.categorize('This experiment treatment needs update')
        assert result == 'Experiments'
    
    def test_categorize_naming(self, categorizer):
        """Should categorize Naming comments."""
        result = categorizer.categorize('Please rename this variable')
        assert result == 'Naming'
    
    def test_categorize_testing(self, categorizer):
        """Should categorize Testing comments."""
        result = categorizer.categorize('Add unit test for this function')
        assert result == 'Testing'
    
    def test_categorize_documentation(self, categorizer):
        """Should categorize Documentation comments."""
        result = categorizer.categorize('Add documentation for this method')
        assert result == 'Documentation'
    
    def test_categorize_other(self, categorizer):
        """Should categorize unmatched as Other."""
        result = categorizer.categorize('Looks good to me!')
        assert result == 'Other'
    
    def test_categorize_all(self, categorizer):
        """Should categorize all comments."""
        comments = [
            {'body': 'Use switchMap here'},
            {'body': 'Add test coverage'},
            {'body': 'Looks good!'}
        ]
        result = categorizer.categorize_all(comments)
        
        assert 'RxJava & Reactive' in result
        assert 'Testing' in result
        assert 'Other' in result
        assert len(result['RxJava & Reactive']) == 1
        assert len(result['Testing']) == 1
        assert len(result['Other']) == 1
    
    def test_sorted_by_count(self, categorizer):
        """Should sort categories by count."""
        comments = [
            {'body': 'test 1'}, {'body': 'test 2'}, {'body': 'test 3'},
            {'body': 'rename var'}, {'body': 'rename func'},
            {'body': 'xyz'}
        ]
        categorized = categorizer.categorize_all(comments)
        sorted_cats = categorizer.get_sorted_categories(categorized)
        
        # Testing should be first (3 comments)
        assert sorted_cats[0][0] == 'Testing'
        assert len(sorted_cats[0][1]) == 3
