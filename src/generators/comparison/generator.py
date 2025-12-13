"""Comparison Generator"""
from pathlib import Path
from .data_loader import DataLoader

class ComparisonGenerator:
    """Generate comparison hub page."""
    
    def __init__(self, data_dir: str = 'data'):
        self.loader = DataLoader(data_dir)
    
    def generate_hub(self, engineers: list, output_dir: str) -> None:
        """Generate comparison hub."""
        engineers_data = {}
        for eng in engineers:
            data = self.loader.load_engineer(eng['username'], eng.get('start_date'))
            engineers_data[eng['name']] = {**data, 'period': eng.get('period', 'N/A')}
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        html = f"<html><body><h1>Comparison Hub</h1><p>{len(engineers)} engineers</p></body></html>"
        (output_path / 'index.html').write_text(html)
        return str(output_path / 'index.html')
