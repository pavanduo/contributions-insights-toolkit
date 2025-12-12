"""
Tests for Orchestrator - Dependency Injection Pattern
"""

import pytest
from unittest.mock import Mock
from src.services.orchestrator import Orchestrator


class TestOrchestrator:
    """Test orchestrator workflows."""
    
    def test_initialization(self):
        """Should initialize with default paths."""
        orch = Orchestrator("test/repo")
        assert orch.data_dir.name == 'data'
        assert orch.output_dir.name == 'output'
    
    def test_has_fetcher(self):
        """Should have fetcher initialized."""
        mock_fetcher = Mock()
        orch = Orchestrator("test/repo", fetcher=mock_fetcher)
        assert orch.fetcher == mock_fetcher
    
    def test_has_analyzer(self):
        """Should have analyzer initialized."""
        mock_analyzer = Mock()
        orch = Orchestrator("test/repo", analyzer=mock_analyzer)
        assert orch.analyzer == mock_analyzer
