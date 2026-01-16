"""Tests for pre-checks determinism validation."""
import pytest
import json
import hashlib
from pathlib import Path
from src.features.pre_checks.services.determinism_validator import (
    calculate_hash,
    verify_determinism,
    save_determinism_check
)


class TestDeterminism:
    """Test determinism validation for pre-commit checklists."""
    
    def test_calculate_hash_consistency(self):
        """Test hash calculation is consistent."""
        data = {"key": "value", "list": [1, 2, 3]}
        hash1 = calculate_hash(data)
        hash2 = calculate_hash(data)
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex digest length
    
    def test_calculate_hash_different_data(self):
        """Test different data produces different hashes."""
        data1 = {"key": "value1"}
        data2 = {"key": "value2"}
        hash1 = calculate_hash(data1)
        hash2 = calculate_hash(data2)
        assert hash1 != hash2
    
    def test_calculate_hash_order_independence(self):
        """Test hash is independent of dict key order."""
        data1 = {"a": 1, "b": 2, "c": 3}
        data2 = {"c": 3, "a": 1, "b": 2}
        hash1 = calculate_hash(data1)
        hash2 = calculate_hash(data2)
        assert hash1 == hash2
    
    def test_verify_determinism_match(self, tmp_path):
        """Test determinism verification with matching data."""
        data = [{"advice": "Test advice", "confidence": "HIGH"}]
        hash_val = calculate_hash(data)
        
        # Save reference hash
        hash_file = tmp_path / "test_hash.txt"
        hash_file.write_text(hash_val)
        
        # Verify should pass
        result = verify_determinism(data, str(hash_file))
        assert result is True
    
    def test_verify_determinism_mismatch(self, tmp_path):
        """Test determinism verification with non-matching data."""
        data = [{"advice": "Test advice", "confidence": "HIGH"}]
        
        # Save different hash
        hash_file = tmp_path / "test_hash.txt"
        hash_file.write_text("different_hash_value")
        
        # Verify should fail
        result = verify_determinism(data, str(hash_file))
        assert result is False
    
    def test_save_determinism_check(self, tmp_path):
        """Test saving determinism check data."""
        data = [{"item": 1}, {"item": 2}]
        output_file = tmp_path / "determinism_check.txt"
        
        save_determinism_check(data, str(output_file))
        
        assert output_file.exists()
        saved_hash = output_file.read_text().strip()
        expected_hash = calculate_hash(data)
        assert saved_hash == expected_hash
