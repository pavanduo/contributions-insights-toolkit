"""JSON File Handler"""
import json
from pathlib import Path

class JSONHandler:
    """Handles JSON file I/O."""
    
    @staticmethod
    def read(file_path: Path) -> dict:
        """Read JSON file."""
        with open(file_path, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def write(file_path: Path, data: dict) -> None:
        """Write JSON file."""
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def exists(file_path: Path) -> bool:
        """Check if file exists."""
        return file_path.exists()
