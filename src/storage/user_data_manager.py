"""User Data Manager - Refactored"""
from typing import Optional, Dict, List
from .user_data_paths import UserDataPaths
from .json_handler import JSONHandler

class UserDataManager:
    """Manages user data storage. All methods < 15 lines."""
    
    def __init__(self, data_dir: str = 'data'):
        self.paths = UserDataPaths(data_dir)
        self.json = JSONHandler()
    
    def save_raw_comments(self, username: str, comments: List[Dict]) -> str:
        """Save raw comments."""
        path = self.paths.get_raw_comments_path(username)
        self.paths.ensure_user_dir(username)
        self.json.write(path, comments)
        return str(path)
    
    def save_analyzed_comments(self, username: str, data: Dict) -> str:
        """Save analyzed comments."""
        path = self.paths.get_analyzed_comments_path(username)
        self.paths.ensure_user_dir(username)
        self.json.write(path, data)
        return str(path)
    
    def save_jira_tickets(self, username: str, tickets: List[Dict]) -> str:
        """Save Jira tickets."""
        path = self.paths.get_jira_tickets_path(username)
        self.paths.ensure_user_dir(username)
        self.json.write(path, tickets)
        return str(path)
    
    def load_raw_comments(self, username: str) -> Optional[List[Dict]]:
        """Load raw comments."""
        path = self.paths.get_raw_comments_path(username)
        return self.json.read(path) if self.json.exists(path) else None
    
    def load_analyzed_comments(self, username: str) -> Optional[Dict]:
        """Load analyzed comments."""
        path = self.paths.get_analyzed_comments_path(username)
        return self.json.read(path) if self.json.exists(path) else None
    
    def load_jira_tickets(self, username: str) -> Optional[List[Dict]]:
        """Load Jira tickets."""
        path = self.paths.get_jira_tickets_path(username)
        return self.json.read(path) if self.json.exists(path) else None
    
    def has_raw_data(self, username: str) -> bool:
        """Check if raw data exists."""
        return self.json.exists(self.paths.get_raw_comments_path(username))
    
    def has_analyzed_data(self, username: str) -> bool:
        """Check if analyzed data exists."""
        return self.json.exists(self.paths.get_analyzed_comments_path(username))
    
    def get_user_dir(self, username: str) -> str:
        """Get user directory path."""
        return str(self.paths.get_user_dir(username))
