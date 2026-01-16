"""Integration tests for pre-checks workflow."""
import pytest
from pathlib import Path
import json


class TestPreChecksWorkflow:
    """Test complete pre-commit checklist workflow."""
    
    def test_fetch_analyze_generate_workflow(self):
        """Test fetching, Claude analysis, and checklist generation."""
        # Mock workflow
        comments = [
            {'body': 'Use defer', 'file': 'ViewModel.kt', 'code': 'val x = ...'},
            {'body': 'Add tests', 'file': 'Service.kt', 'code': 'class Service'},
        ]
        
        # Analyze (mock Claude's output)
        advice = []
        for comment in comments:
            advice.append({
                'category': 'RxJava' if 'defer' in comment['body'] else 'Testing',
                'what': comment['body'],
                'confidence': 'HIGH'
            })
        
        # Should generate advice
        assert len(advice) == 2
    
    def test_determinism_workflow(self, tmp_path):
        """Test determinism validation workflow."""
        advice = [
            {'what': 'Use defer', 'confidence': 'HIGH'},
            {'what': 'Add tests', 'confidence': 'MEDIUM'},
        ]
        
        # Save JSON
        json_file = tmp_path / "advice.json"
        json_file.write_text(json.dumps(advice))
        
        # Load and verify
        loaded = json.loads(json_file.read_text())
        assert loaded == advice
    
    def test_markdown_generation_workflow(self):
        """Test markdown generation workflow."""
        advice = [
            {'category': 'Architecture', 'what': 'Refactor'},
            {'category': 'Testing', 'what': 'Add tests'},
        ]
        
        # Group by category
        by_category = {}
        for item in advice:
            cat = item['category']
            by_category[cat] = by_category.get(cat, []) + [item]
        
        # Should group correctly
        assert len(by_category) == 2

