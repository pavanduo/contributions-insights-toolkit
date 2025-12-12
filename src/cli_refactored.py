"""
Command-line interface for PR Analysis Toolkit.
Refactored to delegate to services (SRP).
"""

import click
import yaml
from pathlib import Path

from src.services.orchestrator import Orchestrator
from src.services.validation import ValidationService
from src.storage.user_data_manager import UserDataManager


def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "default.yaml"
    
    if not config_path.exists():
        return {
            'github': {'repo': 'duolingo/duolingo-android', 'since_date': '2024-06-09'},
            'jira': {'domain': 'duolingo.atlassian.net', 'email': ''}
        }
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


@click.group()
@click.version_option(version='1.0.0')
def main():
    """Contributions Insights Toolkit - Analyze engineering contributions."""
    pass


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--since', '-s', help='Start date (YYYY-MM-DD)')
@click.option('--repo', '-r', help='Repository (owner/repo)')
@click.option('--output', '-o', default='data', help='Output directory')
@click.option('--config', '-c', help='Config file path')
def fetch(user, since, repo, output, config):
    """Fetch PR comments from GitHub."""
    # Validate inputs
    is_valid, error = ValidationService.validate_username(user)
    if not is_valid:
        click.echo(f"❌ {error}")
        return
    
    if since:
        is_valid, error = ValidationService.validate_date(since)
        if not is_valid:
            click.echo(f"❌ {error}")
            return
    
    click.echo(f"🔍 Fetching comments for @{user}...")
    
    # Load config
    cfg = load_config(config)
    
    # Override with CLI args
    repo = repo or cfg['github']['repo']
    since = since or cfg['github']['since_date']
    
    # Execute via orchestrator
    orchestrator = Orchestrator(cfg)
    result = orchestrator.fetch_pr_comments(user, repo, since, output)
    
    click.echo(f"✅ Saved {len(result['comments'])} comments to {result['output_file']}")
    click.echo(f"   PRs: {result['metadata']['pr_count']}")


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--filter-ai/--keep-ai', default=False, help='Filter AI reviewers')
@click.option('--config', '-c', help='Config file path')
def analyze(user, data_dir, filter_ai, config):
    """Analyze PR comments and filter them."""
    # Validate data exists
    is_valid, error = ValidationService.validate_data_exists(user, data_dir, 'raw_comments')
    if not is_valid:
        click.echo(f"❌ {error}")
        click.echo(f"💡 Run: python -m src.cli fetch --user {user}")
        return
    
    click.echo(f"📊 Analyzing comments for @{user}...")
    
    # Load config
    cfg = load_config(config)
    
    # Execute via orchestrator
    orchestrator = Orchestrator(cfg)
    result = orchestrator.analyze_comments(user, data_dir, filter_ai)
    
    stats = result['stats']
    click.echo(f"✅ Analysis complete!")
    click.echo(f"   Valid: {stats.get('valid', 0)}")
    click.echo(f"   Ignored: {stats.get('ignored', 0)}")
    click.echo(f"   Saved to: {result['output_file']}")


@main.command('pr-breakdown')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--output', '-o', default='output', help='Output directory')
def pr_breakdown(user, data_dir, output):
    """Generate PR breakdown HTML."""
    # Validate data exists
    is_valid, error = ValidationService.validate_data_exists(user, data_dir, 'analyzed_comments')
    if not is_valid:
        click.echo(f"❌ {error}")
        return
    
    click.echo(f"📄 Generating PR breakdown for @{user}...")
    
    # Execute via orchestrator
    cfg = load_config()
    orchestrator = Orchestrator(cfg)
    output_file = orchestrator.generate_pr_breakdown(user, data_dir, output)
    
    click.echo(f"✅ Generated: {output_file}")


@main.command('code-review')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--output', '-o', default='output', help='Output directory')
def code_review(user, data_dir, output):
    """Generate code review analysis HTML."""
    # Validate data exists
    is_valid, error = ValidationService.validate_data_exists(user, data_dir, 'analyzed_comments')
    if not is_valid:
        click.echo(f"❌ {error}")
        return
    
    click.echo(f"📚 Generating code review analysis for @{user}...")
    
    # Execute via orchestrator
    cfg = load_config()
    orchestrator = Orchestrator(cfg)
    output_file = orchestrator.generate_code_review_analysis(user, data_dir, output)
    
    click.echo(f"✅ Generated: {output_file}")


@main.command('serve')
@click.option('--port', '-p', default=8000, help='Port number')
@click.option('--directory', '-d', default='output', help='Directory to serve')
def serve(port, directory):
    """Start local HTTP server to view reports."""
    is_valid, error = ValidationService.validate_port(port)
    if not is_valid:
        click.echo(f"❌ {error}")
        return
    
    import http.server
    import socketserver
    import os
    
    os.chdir(directory)
    
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), Handler) as httpd:
        click.echo(f"🌐 Serving at http://localhost:{port}")
        click.echo(f"   Directory: {directory}")
        click.echo(f"   Press Ctrl+C to stop")
        httpd.serve_forever()


if __name__ == '__main__':
    main()
