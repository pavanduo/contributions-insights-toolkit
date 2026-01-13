"""Validation Service - Type-safe with custom exceptions."""

from src.services.core.validation_checkers import *
from src.services.core.validation_helpers import *
from src.exceptions import ValidationError


class ValidationService:
    """Validates inputs. All public ≤5 lines (SLAP)."""
    
    @staticmethod
    def validate_username(username: str) -> None:
        """Validate GitHub username. SLAP: 4 checks."""
        check_username_not_empty(username)
        check_username_length(username)
        check_username_format(username)
        check_username_edges(username)
    
    @staticmethod
    def validate_date(date_string: str) -> None:
        """Validate date format."""
        check_date_not_empty(date_string)
        check_date_format(date_string)
    
    @staticmethod
    def validate_repo(repo: str) -> None:
        """Validate repository format."""
        check_repo_not_empty(repo)
        check_repo_format(repo)
        check_repo_parts(repo)
    
    @staticmethod
    def validate_email(email: str) -> None:
        """Validate email format."""
        check_email_not_empty(email)
        check_email_format(email)
    
    @staticmethod
    def validate_path_exists(path: str, path_type: str = "file") -> None:
        """Validate path exists."""
        check_path_not_empty(path, path_type)
        check_path_exists(path, path_type)
    
    @staticmethod
    def validate_data_exists(username: str, data_dir: str, data_type: str = "raw_comments") -> None:
        """Validate user data exists. SLAP: check dir then file."""
        from pathlib import Path
        user_dir = Path(data_dir) / username
        _check_user_data(username, user_dir, data_type)
    
    @staticmethod
    def validate_port(port: int) -> None:
        """Validate port number."""
        check_port_min(port)
        check_port_max(port)


def _check_user_data(username: str, user_dir, data_type: str) -> None:
    """Check user directory and data file exist."""
    check_user_dir_exists(username, user_dir)
    check_data_file_exists(username, user_dir, data_type)
