"""
Tests for Orchestrator
Uses mocking to isolate unit tests.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.services.orchestrator import Orchestrator


class TestOrchestrator:
    """Test orchestrator workflows."""
    
    @patch('src.services.orchestrator.GitHubFetcher')
    @patch('src.services.orchestrator.UserDataManager')
    def test_fetch_pr_comments(self, mock_manager_class, mock_fetcher_class):
        """Should orchestrate PR comment fetching."""
        # Setup mocks
        mock_fetcher = Mock()
        mock_fetcher.fetch_all_comments_for_user.return_value = [
            {'pr_number': 1, 'author': 'user1', 'body': 'comment1'},
            {'pr_number': 2, 'author': 'user2', 'body': 'comment2'}
        ]
        mock_fetcher_class.return_value = mock_fetcher
        
        mock_manager = Mock()
        mock_manager.save_raw_comments.return_value = 'data/test/raw_comments.json'
        mock_manager_class.return_value = mock_manager
        
        # Execute
        config = {'github': {}, 'jira': {}}
        orchestrator = Orchestrator(config)
        result = orchestrator.fetch_pr_comments(
            username='testuser',
            repo='owner/repo',
            since_date='2024-01-01',
            output_dir='data'
        )
        
        # Verify calls
        mock_fetcher_class.assert_called_once_with(repo='owner/repo')
        mock_fetcher.fetch_all_comments_for_user.assert_called_once_with('testuser', '2024-01-01')
        mock_manager.save_raw_comments.assert_called_once()
        
        # Verify result
        assert len(result['comments']) == 2
        assert result['output_file'] == 'data/test/raw_comments.json'
        assert result['metadata']['pr_count'] == 2
    
    @patch('src.services.orchestrator.CommentAnalyzer')
    @patch('src.services.orchestrator.UserDataManager')
    def test_analyze_comments(self, mock_manager_class, mock_analyzer_class):
        """Should orchestrate comment analysis."""
        # Setup mocks
        mock_manager = Mock()
        mock_manager.load_raw_comments.return_value = [
            {'pr_number': 1, 'author': 'user1', 'body': 'test'}
        ]
        mock_manager.save_analyzed_comments.return_value = 'data/test/analyzed.json'
        mock_manager_class.return_value = mock_manager
        
        mock_analyzer = Mock()
        mock_analyzer.analyze_comments.return_value = {
            'valid': [{'pr_number': 1}],
            'ignored': [],
            'stats': {'valid': 1, 'ignored': 0}
        }
        mock_analyzer_class.return_value = mock_analyzer
        
        # Execute
        config = {}
        orchestrator = Orchestrator(config)
        result = orchestrator.analyze_comments(
            username='testuser',
            data_dir='data',
            filter_ai=False
        )
        
        # Verify
        mock_analyzer.analyze_comments.assert_called_once()
        assert result['stats']['valid'] == 1
        assert result['output_file'] == 'data/test/analyzed.json'
    
    @patch('src.services.orchestrator.PRBreakdownGenerator')
    @patch('src.services.orchestrator.UserDataManager')
    def test_generate_pr_breakdown(self, mock_manager_class, mock_generator_class):
        """Should orchestrate PR breakdown generation."""
        # Setup mocks
        mock_manager = Mock()
        mock_manager.load_raw_comments.return_value = []
        mock_manager.load_analyzed_comments.return_value = {'valid': [], 'ignored': []}
        mock_manager_class.return_value = mock_manager
        
        mock_generator = Mock()
        mock_generator.generate_breakdown.return_value = 'output/pr_breakdown.html'
        mock_generator_class.return_value = mock_generator
        
        # Execute
        config = {}
        orchestrator = Orchestrator(config)
        result = orchestrator.generate_pr_breakdown(
            username='testuser',
            data_dir='data',
            output_dir='output'
        )
        
        # Verify
        mock_generator.generate_breakdown.assert_called_once()
        assert result == 'output/pr_breakdown.html'
    
    @patch('src.services.orchestrator.CodeReviewAnalysisGenerator')
    @patch('src.services.orchestrator.UserDataManager')
    def test_generate_code_review_analysis(self, mock_manager_class, mock_generator_class):
        """Should orchestrate code review analysis generation."""
        # Setup mocks
        mock_manager = Mock()
        mock_manager.load_analyzed_comments.return_value = {
            'valid': [{'body': 'test'}],
            'ignored': []
        }
        mock_manager_class.return_value = mock_manager
        
        mock_generator = Mock()
        mock_generator.generate.return_value = 'output/analysis.html'
        mock_generator_class.return_value = mock_generator
        
        # Execute
        config = {}
        orchestrator = Orchestrator(config)
        result = orchestrator.generate_code_review_analysis(
            username='testuser',
            data_dir='data',
            output_dir='output'
        )
        
        # Verify
        mock_generator.generate.assert_called_once()
        assert result == 'output/analysis.html'
