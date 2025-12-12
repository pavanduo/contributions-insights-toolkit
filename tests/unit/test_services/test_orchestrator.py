"""
Tests for Orchestrator - Updated for new module structure
"""

import pytest
from unittest.mock import Mock, patch
from src.services.orchestrator import Orchestrator


class TestOrchestrator:
    """Test orchestrator workflows."""
    
    def test_initialization(self):
        """Should initialize with default paths."""
        orch = Orchestrator("test/repo")
        assert orch.data_dir.name == 'data'
        assert orch.output_dir.name == 'output'
    
    @patch('src.services.orchestrator.GitHubFetcher')
    def test_has_fetcher(self, mock_fetcher_class):
        """Should have fetcher initialized."""
        orch = Orchestrator("test/repo")
        assert orch.fetcher is not None
    
    @patch('src.services.orchestrator.CommentAnalyzer')
    def test_has_analyzer(self, mock_analyzer_class):
        """Should have analyzer initialized."""
        orch = Orchestrator("test/repo")
        assert orch.analyzer is not None
