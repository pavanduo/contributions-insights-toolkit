"""User Data Path Management"""
from pathlib import Path

class UserDataPaths:
    """Manages user data directory paths."""
    
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
    
    def get_user_dir(self, username: str) -> Path:
        """Get user directory."""
        return self.base_dir / username
    
    def get_raw_comments_path(self, username: str) -> Path:
        """Get raw comments file path."""
        return self.get_user_dir(username) / 'raw_comments.json'
    
    def get_analyzed_comments_path(self, username: str) -> Path:
        """Get analyzed comments path."""
        return self.get_user_dir(username) / 'analyzed_comments.json'
    
    def get_jira_tickets_path(self, username: str) -> Path:
        """Get jira tickets path."""
        return self.get_user_dir(username) / 'jira_tickets.json'
    
    def ensure_user_dir(self, username: str) -> Path:
        """Ensure user directory exists."""
        user_dir = self.get_user_dir(username)
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir
