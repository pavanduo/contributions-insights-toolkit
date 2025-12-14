"""Validation helper functions (Part 2: Email, Path, Data, Port)."""

from pathlib import Path
import re
from src.exceptions import ValidationError


# Email validators

def check_email_not_empty(email: str) -> None:
    """Check email not empty."""
    if not email:
        raise ValidationError("Email cannot be empty")

def check_email_format(email: str) -> None:
    """Check email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError(f"Invalid email format: {email}")


# Path validators

def check_path_not_empty(path: str, path_type: str) -> None:
    """Check path not empty."""
    if not path:
        raise ValidationError(f"{path_type.capitalize()} path cannot be empty")

def check_path_exists(path: str, path_type: str) -> None:
    """Check path exists."""
    path_obj = Path(path)
    if not path_obj.exists():
        raise ValidationError(f"{path_type.capitalize()} not found: {path}")
    if path_type == "file" and not path_obj.is_file():
        raise ValidationError(f"Path is not a file: {path}")
    if path_type == "directory" and not path_obj.is_dir():
        raise ValidationError(f"Path is not a directory: {path}")


# User data validators

def check_user_dir_exists(username: str, user_dir: Path) -> None:
    """Check user directory exists."""
    if not user_dir.exists():
        raise ValidationError(f"No data found for user: {username}. Run 'fetch' command first.")

def check_data_file_exists(username: str, user_dir: Path, data_type: str) -> None:
    """Check data file exists. SLAP: build path then validate."""
    data_file = _build_data_file_path(user_dir, data_type)
    _validate_data_file(data_file, username, data_type)


def _build_data_file_path(user_dir: Path, data_type: str) -> Path:
    """Build data file path."""
    filename = f"{data_type}.json"
    return user_dir / filename


def _validate_data_file(data_file: Path, username: str, data_type: str) -> None:
    """Validate data file exists."""
    if not data_file.exists():
        cmd_hint = "fetch" if data_type == "raw_comments" else "analyze"
        raise ValidationError(f"No {data_type} found for {username}. Run '{cmd_hint}' command first.")


# Port validators

def check_port_min(port: int) -> None:
    """Check port minimum."""
    if port < 1024:
        raise ValidationError("Port must be >= 1024 (privileged ports require root)")

def check_port_max(port: int) -> None:
    """Check port maximum."""
    if port > 65535:
        raise ValidationError("Port must be <= 65535")
