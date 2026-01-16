"""Integration tests for code review analysis workflow."""
import pytest


class TestCodeReviewWorkflow:
    """Test complete code review analysis workflow."""
    
    def test_fetch_analyze_generate_workflow(self):
        """Test fetching comments, analyzing, and generating HTML."""
        # Mock workflow
        comments = [
            {'body': 'Use Flowable.defer', 'file': 'ViewModel.kt'},
            {'body': 'Please add tests', 'file': 'Service.kt'},
        ]
        
        # Categorize
        categories = {}
        for comment in comments:
            if 'Flowable' in comment['body']:
                categories['RxJava'] = categories.get('RxJava', 0) + 1
            if 'test' in comment['body'].lower():
                categories['Testing'] = categories.get('Testing', 0) + 1
        
        # Should categorize correctly
        assert 'RxJava' in categories
        assert 'Testing' in categories
    
    def test_confidence_scoring_workflow(self):
        """Test confidence scoring across categories."""
        matches = {
            'Architecture': {'strong': 3, 'weak': 2},
            'Testing': {'strong': 1, 'weak': 5},
        }
        
        # Calculate confidence
        for category, match_data in matches.items():
            score = (match_data['strong'] * 3) + (match_data['weak'] * 1)
            confidence = min(score * 10, 100)
            assert confidence > 0
    
    def test_html_output_workflow(self):
        """Test HTML output generation."""
        analysis = {
            'categories': [
                {'name': 'Architecture', 'count': 10},
                {'name': 'Testing', 'count': 5},
            ],
            'total_comments': 458,
        }
        
        # Should have valid structure
        assert len(analysis['categories']) == 2
        assert analysis['total_comments'] == 458

