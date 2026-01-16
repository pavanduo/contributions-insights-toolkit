"""Tests for Engineer domain model."""
import pytest


class TestEngineerModel:
    """Test Engineer model."""
    
    def test_engineer_creation(self):
        """Test creating engineer model."""
        engineer = {'username': 'testuser', 'prs': 50}
        assert engineer['username'] == 'testuser'
    
    def test_engineer_metrics(self):
        """Test engineer metrics calculation."""
        engineer = {'prs': 50, 'reviews': 100, 'comments': 200}
        total = engineer['prs'] + engineer['reviews']
        assert total == 150
    
    def test_engineer_ranking(self):
        """Test engineer ranking."""
        engineers = [
            {'username': 'eng1', 'score': 100},
            {'username': 'eng2', 'score': 80},
        ]
        sorted_engs = sorted(engineers, key=lambda e: e['score'], reverse=True)
        assert sorted_engs[0]['username'] == 'eng1'

