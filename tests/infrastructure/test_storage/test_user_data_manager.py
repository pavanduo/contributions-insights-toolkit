"""Tests for user data management."""
import pytest
from pathlib import Path
from src.infrastructure.storage.user_data_manager import UserDataManager


class TestUserDataManager:
    """Test user data storage and retrieval."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        """Create data manager with temp directory."""
        return UserDataManager(base_path=tmp_path)
    
    def test_manager_initialization(self, manager):
        """Test manager initializes correctly."""
        assert manager is not None
    
    def test_save_and_load_data(self, manager, tmp_path):
        """Test saving and loading data."""
        test_data = {"test": "data"}
        manager.save_data("testuser", "test.json", test_data)
        loaded = manager.load_data("testuser", "test.json")
        assert loaded == test_data
    
    def test_get_user_directory(self, manager):
        """Test getting user directory path."""
        user_dir = manager.get_user_directory("testuser")
        assert "testuser" in str(user_dir)

