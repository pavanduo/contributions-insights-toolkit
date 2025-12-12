"""Validation Service - Type-safe with custom exceptions."""

from pathlib import Path
import re
from datetime import datetime
from src.exceptions import ValidationError


class ValidationService:
    """Validates inputs using custom exceptions. All methods < 15 lines."""
    
    @staticmethod
    def validate_username(username: str) -> None:
        """Validate GitHub username. Raises ValidationError."""
        if not username:
            raise ValidationError("Username cannot be empty")
        if len(username) > 39:
            raise ValidationError("Username too long (max 39 characters)")
        if not re.match(r'^[a-zA-Z0-9-]+$', username):
            raise ValidationError("Username can only contain alphanumeric characters and hyphens")
        if username.startswith('-') or username.endswith('-'):
            raise ValidationError("Username cannot start or end with a hyphen")
    
    @staticmethod
    def validate_date(date_string: str) -> None:
        """Validate date format. Raises ValidationError."""
        if not date_string:
            raise ValidationError("Date cannot be empty")
        try:
            datetime.strptime(date_string, '%Y-%m-%d')
        except ValueError:
            raise ValidationError(f"Invalid date format: {date_string}. Expected YYYY-MM-DD")
    
    @staticmethod
    def validate_repo(repo: str) -> None:
        """Validate repository format. Raises ValidationError."""
        if not repo:
            raise ValidationError("Repository cannot be empty")
        if '/' not in repo or repo.count('/') != 1:
            raise ValidationError("Repository must be in format 'owner/repo'")
        owner, name = repo.split('/')
        if not owner or not name:
            raise ValidationError("Both owner and repository name must be provided")
    
    @staticmethod
    def validate_email(email: str) -> None:
        """Validate email format. Raises ValidationError."""
        if not email:
            raise ValidationError("Email cannot be empty")
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValidationError(f"Invalid email format: {email}")
    
    @staticmethod
    def validate_path_exists(path: str, path_type: str = "file") -> None:
        """Validate path exists. Raises ValidationError."""
        if not path:
            raise ValidationError(f"{path_type.capitalize()} path cannot be empty")
        path_obj = Path(path)
        if not path_obj.exists():
            raise ValidationError(f"{path_type.capitalize()} not found: {path}")
        if path_type == "file" and not path_obj.is_file():
            raise ValidationError(f"Path is not a file: {path}")
        if path_type == "directory" and not path_obj.is_dir():
            raise ValidationError(f"Path is not a directory: {path}")
    
    @staticmethod
    def validate_data_exists(username: str, data_dir: str, data_type: str = "raw_comments") -> None:
        """Validate user data exists. Raises ValidationError."""
        user_dir = Path(data_dir) / username
        if not user_dir.exists():
            raise ValidationError(f"No data found for user: {username}. Run 'fetch' command first.")
        
        filename = f"{data_type}.json"
        data_file = user_dir / filename
        if not data_file.exists():
            cmd_hint = "fetch" if data_type == "raw_comments" else "analyze"
            raise ValidationError(f"No {data_type} found for {username}. Run '{cmd_hint}' command first.")
    
    @staticmethod
    def validate_port(port: int) -> None:
        """Validate port number. Raises ValidationError."""
        if port < 1024:
            raise ValidationError("Port must be >= 1024 (privileged ports require root)")
        if port > 65535:
            raise ValidationError("Port must be <= 65535")
