"""Orchestrator loader utility."""
import yaml
from pathlib import Path
from src.services.core.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig

def load_orchestrator() -> Orchestrator:
    """Load orchestrator from config file."""
    data = _load_config()
    config = _create_config(data)
    return Orchestrator(config)

def _load_config() -> dict:
    """Load config file."""
    config_path = Path('.toolkit-config.yaml')
    if not config_path.exists():
        raise FileNotFoundError("Run 'toolkit init' first")
    with open(config_path) as f:
        return yaml.safe_load(f)

def _create_config(data: dict) -> OrchestratorConfig:
    """Create orchestrator config from data."""
    return OrchestratorConfig(
        repo=data['repo'],
        data_dir=data.get('data_dir', 'data'),
        output_dir=data.get('output_dir', 'output')
    )
