"""Comparison Generator"""
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
from .data_loader import DataLoader

class ComparisonGenerator:
    """Generate comparison hub page."""
    
    def __init__(self, data_dir: str = 'data'):
        self.loader = DataLoader(data_dir)
    
    def generate_hub(self, engineers: list, output_dir: str) -> None:
        """Generate comparison hub. SLAP: load data, generate, save."""
        engineers_data = self._load_all_engineers(engineers)
        html = self._generate_html(engineers_data)
        return self._save_html(html, output_dir)
    
    def _load_all_engineers(self, engineers: List[str]) -> List[Dict]:
        """Load data for all engineers."""
        engineers_data = {}
        for eng in engineers:
            data = self.loader.load_engineer(eng['username'], eng.get('start_date'))
            engineers_data[eng['name']] = {**data, 'period': eng.get('period', 'N/A')}
        return engineers_data
    
    def _generate_html(self, engineers_data: List[Dict]) -> str:
        """Generate HTML for comparison."""
        return f"<html><body><h1>Comparison Hub</h1><p>{len(engineers_data)} engineers</p></body></html>"
    
    def _save_html(self, html: str, output_dir: str) -> str:
        """Save HTML to file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        (output_path / 'index.html').write_text(html)
        return str(output_path / 'index.html')
