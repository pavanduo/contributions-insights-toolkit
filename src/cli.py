"""CLI entry point - exports main for setup.py console_scripts."""
from src.infrastructure.cli.cli_commands import cli

main = cli

if __name__ == '__main__':
    main()
