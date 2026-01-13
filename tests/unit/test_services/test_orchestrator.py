"""
Tests for Orchestrator - Dependency Injection Pattern
"""

import pytest
from unittest.mock import Mock
from src.services.core.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig


class TestOrchestrator:
    """Test orchestrator workflows."""
    
    def test_initialization(self):
        """Should initialize with default paths."""
        orch = Orchestrator(OrchestratorConfig(repo="test/repo"))
        assert orch.data_dir.name == 'data'
        assert orch.output_dir.name == 'output'
    
    def test_has_fetcher(self):
        """Should have fetcher initialized."""
        mock_fetcher = Mock()
        orch = Orchestrator(OrchestratorConfig(repo="test/repo", fetcher=mock_fetcher))
        assert orch.fetcher == mock_fetcher
    
    def test_has_analyzer(self):
        """Should have analyzer initialized."""
        mock_analyzer = Mock()
        orch = Orchestrator(OrchestratorConfig(repo="test/repo", analyzer=mock_analyzer))
        assert orch.analyzer == mock_analyzer
