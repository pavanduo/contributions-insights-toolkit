"""User data manager - Repository pattern."""
from pathlib import Path
from typing import Any, List, Dict
from src.infrastructure.storage.json_handler import JSONHandler


class UserDataManager:
    """Manages user data storage. All methods ≤5 lines."""
    
    def __init__(self, data_dir: str = "data") -> None:
        """Initialize with data directory."""
        self.data_dir = Path(data_dir)
        self.json_handler = JSONHandler()
    
    def save_raw_comments(self, username: str, comments: List) -> None:
        """Save raw comments."""
        path = self._get_path(username, "raw_comments.json")
        self._write(path, comments)
    
    def save_analyzed_comments(self, username: str, data: Dict) -> None:
        """Save analyzed comments."""
        path = self._get_path(username, "analyzed_comments.json")
        self._write(path, data)
    
    def save_jira_tickets(self, username: str, tickets: List) -> None:
        """Save Jira tickets."""
        path = self._get_path(username, "jira_tickets.json")
        self._write(path, tickets)
    
    def load_raw_comments(self, username: str) -> List:
        """Load raw comments."""
        path = self._get_path(username, "raw_comments.json")
        return self._read(path)
    
    def load_analyzed_comments(self, username: str) -> Dict:
        """Load analyzed comments."""
        path = self._get_path(username, "analyzed_comments.json")
        return self._read(path)
    
    # Private helpers
    
    def _get_path(self, username: str, filename: str) -> Path:
        """Get path for user file."""
        user_dir = self.data_dir / username
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir / filename
    
    def _write(self, path: Path, data) -> None:
        """Write data to file."""
        self.json_handler.write(path, data)
    
    def _read(self, path: Path) -> Any:
        """Read data from file."""
        return self.json_handler.read(path)
