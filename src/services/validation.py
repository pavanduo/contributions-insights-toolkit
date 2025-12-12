"""
Validation Service - Refactored for <15 lines per method
"""

from pathlib import Path
from typing import Optional, Tuple
import re
from datetime import datetime


class ValidationService:
    """Validates inputs. All methods < 15 lines (SLAP)."""
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, Optional[str]]:
        """Validate GitHub username."""
        if not username:
            return False, "Username cannot be empty"
        if len(username) > 39:
            return False, "Username too long (max 39 characters)"
        if not re.match(r'^[a-zA-Z0-9-]+$', username):
            return False, "Username can only contain alphanumeric characters and hyphens"
        if username.startswith('-') or username.endswith('-'):
            return False, "Username cannot start or end with a hyphen"
        return True, None
    
    @staticmethod
    def validate_date(date_string: str) -> Tuple[bool, Optional[str]]:
        """Validate date format."""
        if not date_string:
            return False, "Date cannot be empty"
        try:
            datetime.strptime(date_string, '%Y-%m-%d')
            return True, None
        except ValueError:
            return False, f"Invalid date format: {date_string}. Expected YYYY-MM-DD"
    
    @staticmethod
    def validate_repo(repo: str) -> Tuple[bool, Optional[str]]:
        """Validate repository format."""
        if not repo:
            return False, "Repository cannot be empty"
        if '/' not in repo or repo.count('/') != 1:
            return False, "Repository must be in format 'owner/repo'"
        owner, name = repo.split('/')
        if not owner or not name:
            return False, "Both owner and repository name must be provided"
        return True, None
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """Validate email format."""
        if not email:
            return False, "Email cannot be empty"
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, f"Invalid email format: {email}"
        return True, None
    
    @staticmethod
    def validate_path_exists(path: str, path_type: str = "file") -> Tuple[bool, Optional[str]]:
        """Validate path exists."""
        if not path:
            return False, f"{path_type.capitalize()} path cannot be empty"
        path_obj = Path(path)
        if not path_obj.exists():
            return False, f"{path_type.capitalize()} not found: {path}"
        if path_type == "file" and not path_obj.is_file():
            return False, f"Path is not a file: {path}"
        if path_type == "directory" and not path_obj.is_dir():
            return False, f"Path is not a directory: {path}"
        return True, None
    
    @staticmethod
    def validate_data_exists(username: str, data_dir: str, data_type: str = "raw_comments") -> Tuple[bool, Optional[str]]:
        """Validate user data exists."""
        user_dir = Path(data_dir) / username
        if not user_dir.exists():
            return False, f"No data found for user: {username}. Run 'fetch' command first."
        
        filename = f"{data_type}.json"
        data_file = user_dir / filename
        if not data_file.exists():
            cmd_hint = "fetch" if data_type == "raw_comments" else "analyze"
            return False, f"No {data_type} found for {username}. Run '{cmd_hint}' command first."
        return True, None
    
    @staticmethod
    def validate_port(port: int) -> Tuple[bool, Optional[str]]:
        """Validate port number."""
        if port < 1024:
            return False, "Port must be >= 1024 (privileged ports require root)"
        if port > 65535:
            return False, "Port must be <= 65535"
        return True, None
