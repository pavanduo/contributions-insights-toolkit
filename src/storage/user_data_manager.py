"""
User Data Manager - Refactored for <15 lines per method
"""

from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List, Optional, Any


class UserDataManager:
    """Manages user data. All methods < 15 lines (SLAP)."""
    
    def __init__(self, base_dir: str = 'data'):
        """Initialize manager."""
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
    
    def get_user_dir(self, username: str) -> Path:
        """Get/create user directory."""
        user_dir = self.base_dir / username
        user_dir.mkdir(exist_ok=True)
        return user_dir
    
    # Save methods
    
    def save_raw_comments(self, username: str, comments: List[Dict], metadata: Optional[Dict] = None) -> Path:
        """Save raw comments."""
        file_path = self._get_file_path(username, 'raw_comments.json')
        self._write_json(file_path, comments)
        if metadata:
            self._save_metadata(username, metadata)
        return file_path
    
    def save_analyzed_comments(self, username: str, analyzed_data: Dict) -> Path:
        """Save analyzed comments."""
        file_path = self._get_file_path(username, 'analyzed_comments.json')
        self._write_json(file_path, analyzed_data)
        return file_path
    
    def save_coding_guide(self, username: str, guide_data: Dict) -> Path:
        """Save coding guide."""
        file_path = self._get_file_path(username, 'coding_guide.json')
        self._write_json(file_path, guide_data)
        return file_path
    
    def save_case_study(self, username: str, study_data: Dict) -> Path:
        """Save case study."""
        file_path = self._get_file_path(username, 'case_study.json')
        self._write_json(file_path, study_data)
        return file_path
    
    def save_jira_tickets(self, username: str, tickets: List[Dict]) -> Path:
        """Save Jira tickets."""
        file_path = self._get_file_path(username, 'jira_tickets.json')
        self._write_json(file_path, tickets)
        return file_path
    
    # Load methods
    
    def load_raw_comments(self, username: str) -> List[Dict]:
        """Load raw comments."""
        file_path = self._get_file_path(username, 'raw_comments.json')
        self._check_file_exists(file_path, "raw comments")
        return self._read_json(file_path)
    
    def load_cleaned_comments(self, username: str) -> List[Dict]:
        """Load cleaned comments."""
        file_path = self._get_file_path(username, 'cleaned_comments.json')
        self._check_file_exists(file_path, "cleaned comments")
        return self._read_json(file_path)
    
    def load_analyzed_comments(self, username: str) -> Dict:
        """Load analyzed comments."""
        file_path = self._get_file_path(username, 'analyzed_comments.json')
        self._check_file_exists(file_path, "analyzed comments")
        return self._read_json(file_path)
    
    def load_coding_guide(self, username: str) -> Dict:
        """Load coding guide."""
        file_path = self._get_file_path(username, 'coding_guide.json')
        self._check_file_exists(file_path, "coding guide")
        return self._read_json(file_path)
    
    def load_case_study(self, username: str) -> Dict:
        """Load case study."""
        file_path = self._get_file_path(username, 'case_study.json')
        self._check_file_exists(file_path, "case study")
        return self._read_json(file_path)
    
    def load_jira_tickets(self, username: str) -> List[Dict]:
        """Load Jira tickets."""
        file_path = self._get_file_path(username, 'jira_tickets.json')
        self._check_file_exists(file_path, "Jira tickets")
        return self._read_json(file_path)
    
    # Utility methods
    
    def list_users(self) -> List[str]:
        """List all users with data."""
        if not self.base_dir.exists():
            return []
        return [d.name for d in self.base_dir.iterdir() if d.is_dir()]
    
    def get_user_summary(self, username: str) -> Dict[str, Any]:
        """Get user data summary."""
        user_dir = self.get_user_dir(username)
        
        summary = {'username': username, 'files': {}}
        files_to_check = ['raw_comments.json', 'analyzed_comments.json', 'coding_guide.json', 'case_study.json', 'jira_tickets.json', 'metadata.json']
        
        for filename in files_to_check:
            file_path = user_dir / filename
            if file_path.exists():
                summary['files'][filename] = {'exists': True, 'size_kb': file_path.stat().st_size // 1024}
        
        return summary
    
    def delete_user_data(self, username: str, confirm: bool = False) -> bool:
        """Delete user data (requires confirmation)."""
        if not confirm:
            return False
        user_dir = self.get_user_dir(username)
        if user_dir.exists():
            self._delete_dir_recursive(user_dir)
            return True
        return False
    
    # Private helper methods (each < 15 lines)
    
    def _get_file_path(self, username: str, filename: str) -> Path:
        """Build file path for user."""
        return self.get_user_dir(username) / filename
    
    def _write_json(self, file_path: Path, data: Any) -> None:
        """Write JSON to file."""
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _read_json(self, file_path: Path) -> Any:
        """Read JSON from file."""
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def _check_file_exists(self, file_path: Path, data_type: str) -> None:
        """Check file exists, raise if not."""
        if not file_path.exists():
            raise FileNotFoundError(f"No {data_type} found at {file_path}")
    
    def _save_metadata(self, username: str, metadata: Dict) -> None:
        """Save metadata file."""
        metadata['updated_at'] = datetime.now().isoformat()
        file_path = self._get_file_path(username, 'metadata.json')
        self._write_json(file_path, metadata)
    
    def _delete_dir_recursive(self, path: Path) -> None:
        """Recursively delete directory."""
        if path.is_file():
            path.unlink()
        elif path.is_dir():
            for child in path.iterdir():
                self._delete_dir_recursive(child)
            path.rmdir()
