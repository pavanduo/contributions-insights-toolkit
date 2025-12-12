"""
CLI - Refactored for <15 lines per method
"""

import click
import yaml
import http.server
import socketserver
import os
from pathlib import Path
from src.services.orchestrator import Orchestrator
from src.services.validation import ValidationService


def load_config(config_path: str = None) -> dict:
    """Load config or return defaults."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "default.yaml"
    if not config_path.exists():
        return {'github': {'repo': 'duolingo/duolingo-android', 'since_date': '2024-06-09'}, 'jira': {'domain': '', 'email': ''}}
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


@click.group()
@click.version_option(version='1.0.0')
def main():
    """Contributions Insights Toolkit."""
    pass


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--since', '-s', help='Start date (YYYY-MM-DD)')
@click.option('--repo', '-r', help='Repository (owner/repo)')
@click.option('--output', '-o', default='data', help='Output directory')
@click.option('--config', '-c', help='Config file path')
def fetch(user, since, repo, output, config):
    """Fetch PR comments."""
    if not _validate_and_echo(user, since):
        return
    click.echo(f"🔍 Fetching comments for @{user}...")
    cfg = load_config(config)
    result = Orchestrator(cfg).fetch_pr_comments(user, repo or cfg['github']['repo'], since or cfg['github']['since_date'], output)
    click.echo(f"✅ Saved {len(result['comments'])} comments")


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--filter-ai/--keep-ai', default=False, help='Filter AI')
@click.option('--config', '-c', help='Config file path')
def analyze(user, data_dir, filter_ai, config):
    """Analyze PR comments."""
    if not _check_data_exists(user, data_dir, 'raw_comments'):
        return
    click.echo(f"📊 Analyzing comments for @{user}...")
    result = Orchestrator(load_config(config)).analyze_comments(user, data_dir, filter_ai)
    click.echo(f"✅ Valid: {result['stats'].get('valid', 0)}, Ignored: {result['stats'].get('ignored', 0)}")


@main.command('pr-breakdown')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--output', '-o', default='output', help='Output directory')
def pr_breakdown(user, data_dir, output):
    """Generate PR breakdown."""
    if not _check_data_exists(user, data_dir, 'analyzed_comments'):
        return
    click.echo(f"📄 Generating PR breakdown for @{user}...")
    result = Orchestrator(load_config()).generate_pr_breakdown(user, data_dir, output)
    click.echo(f"✅ Generated: {result}")


@main.command('code-review')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--output', '-o', default='output', help='Output directory')
def code_review(user, data_dir, output):
    """Generate code review analysis."""
    if not _check_data_exists(user, data_dir, 'analyzed_comments'):
        return
    click.echo(f"📚 Generating code review analysis...")
    result = Orchestrator(load_config()).generate_code_review_analysis(user, data_dir, output)
    click.echo(f"✅ Generated: {result}")


@main.command('serve')
@click.option('--port', '-p', default=8000, help='Port')
@click.option('--directory', '-d', default='output', help='Directory')
def serve(port, directory):
    """Start HTTP server."""
    is_valid, error = ValidationService.validate_port(port)
    if not is_valid:
        click.echo(f"❌ {error}")
        return
    os.chdir(directory)
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), Handler) as httpd:
        click.echo(f"🌐 Serving at http://localhost:{port}")
        httpd.serve_forever()


# Helper functions (each < 15 lines)

def _validate_and_echo(user: str, since: str = None) -> bool:
    """Validate inputs and echo errors."""
    is_valid, error = ValidationService.validate_username(user)
    if not is_valid:
        click.echo(f"❌ {error}")
        return False
    if since:
        is_valid, error = ValidationService.validate_date(since)
        if not is_valid:
            click.echo(f"❌ {error}")
            return False
    return True


def _check_data_exists(user: str, data_dir: str, data_type: str) -> bool:
    """Check data exists and echo error if not."""
    is_valid, error = ValidationService.validate_data_exists(user, data_dir, data_type)
    if not is_valid:
        click.echo(f"❌ {error}")
        return False
    return True


if __name__ == '__main__':
    main()
