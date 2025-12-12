"""
Validation Service

Validates user inputs before processing.
Provides clear error messages and suggestions.
"""

from pathlib import Path
from typing import Optional, Tuple
import re
from datetime import datetime


class ValidationService:
    """
    Validates inputs for CLI commands.
    
    Separates validation logic from CLI and business logic (SRP).
    """
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, Optional[str]]:
        """
        Validate GitHub username format.
        
        Returns:
            (is_valid, error_message)
        """
        if not username:
            return False, "Username cannot be empty"
        
        # GitHub username rules: alphanumeric, hyphens, max 39 chars
        if len(username) > 39:
            return False, "Username too long (max 39 characters)"
        
        if not re.match(r'^[a-zA-Z0-9-]+$', username):
            return False, "Username can only contain alphanumeric characters and hyphens"
        
        if username.startswith('-') or username.endswith('-'):
            return False, "Username cannot start or end with a hyphen"
        
        return True, None
    
    @staticmethod
    def validate_date(date_string: str) -> Tuple[bool, Optional[str]]:
        """
        Validate date format (YYYY-MM-DD).
        
        Returns:
            (is_valid, error_message)
        """
        if not date_string:
            return False, "Date cannot be empty"
        
        try:
            datetime.strptime(date_string, '%Y-%m-%d')
            return True, None
        except ValueError:
            return False, f"Invalid date format: {date_string}. Expected YYYY-MM-DD"
    
    @staticmethod
    def validate_repo(repo: str) -> Tuple[bool, Optional[str]]:
        """
        Validate repository format (owner/repo).
        
        Returns:
            (is_valid, error_message)
        """
        if not repo:
            return False, "Repository cannot be empty"
        
        if '/' not in repo:
            return False, "Repository must be in format 'owner/repo'"
        
        parts = repo.split('/')
        if len(parts) != 2:
            return False, "Repository must be in format 'owner/repo'"
        
        owner, name = parts
        if not owner or not name:
            return False, "Both owner and repository name must be provided"
        
        return True, None
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """
        Validate email format.
        
        Returns:
            (is_valid, error_message)
        """
        if not email:
            return False, "Email cannot be empty"
        
        # Basic email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return False, f"Invalid email format: {email}"
        
        return True, None
    
    @staticmethod
    def validate_path_exists(path: str, path_type: str = "file") -> Tuple[bool, Optional[str]]:
        """
        Validate that a path exists.
        
        Args:
            path: Path to validate
            path_type: "file" or "directory"
            
        Returns:
            (is_valid, error_message)
        """
        if not path:
            return False, f"{path_type.capitalize()} path cannot be empty"
        
        path_obj = Path(path)
        
        if path_type == "file":
            if not path_obj.exists():
                return False, f"File not found: {path}"
            if not path_obj.is_file():
                return False, f"Path is not a file: {path}"
        elif path_type == "directory":
            if not path_obj.exists():
                return False, f"Directory not found: {path}"
            if not path_obj.is_dir():
                return False, f"Path is not a directory: {path}"
        
        return True, None
    
    @staticmethod
    def validate_data_exists(
        username: str,
        data_dir: str,
        data_type: str = "raw_comments"
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate that data exists for a user.
        
        Args:
            username: GitHub username
            data_dir: Base data directory
            data_type: Type of data to check ("raw_comments", "analyzed_comments")
            
        Returns:
            (is_valid, error_message)
        """
        user_dir = Path(data_dir) / username
        
        if not user_dir.exists():
            return False, f"No data found for user: {username}. Run 'fetch' command first."
        
        if data_type == "raw_comments":
            data_file = user_dir / "raw_comments.json"
            if not data_file.exists():
                return False, f"No raw comments found for {username}. Run 'fetch' command first."
        
        elif data_type == "analyzed_comments":
            data_file = user_dir / "analyzed_comments.json"
            if not data_file.exists():
                return False, f"No analyzed comments found for {username}. Run 'analyze' command first."
        
        return True, None
    
    @staticmethod
    def validate_port(port: int) -> Tuple[bool, Optional[str]]:
        """
        Validate port number.
        
        Returns:
            (is_valid, error_message)
        """
        if port < 1024:
            return False, "Port must be >= 1024 (privileged ports require root)"
        
        if port > 65535:
            return False, "Port must be <= 65535"
        
        return True, None

