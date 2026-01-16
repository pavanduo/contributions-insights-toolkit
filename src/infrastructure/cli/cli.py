"""CLI Entry Point - Minimal orchestration"""
from typing import Any
from src.infrastructure.cli.cli_commands import cli

def main() -> Any:
    """Main entry point for console scripts."""
    cli()

if __name__ == '__main__':
    main()
