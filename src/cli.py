"""
Command-line interface for PR Analysis Toolkit.
"""

import click
import json
import yaml
import os
from pathlib import Path

from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.jira_fetcher import JiraFetcher
from src.analyzers.comment_analyzer import CommentAnalyzer
from src.generators.html_generator import HTMLGenerator
from src.generators.pr_breakdown_generator import PRBreakdownGenerator
from src.generators.code_review_analysis_generator import CodeReviewAnalysisGenerator
from src.storage.user_data_manager import UserDataManager


def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "default.yaml"
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


@click.group()
@click.version_option(version='1.0.0')
def main():
    """Contributions Insights Toolkit - Analyze engineering contributions across PRs, code reviews, and Jira tickets."""
    pass


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--since', '-s', help='Start date (YYYY-MM-DD)')
@click.option('--repo', '-r', help='Repository (owner/repo)')
@click.option('--output', '-o', default='data', help='Output directory')
@click.option('--config', '-c', help='Config file path')
def fetch(user, since, repo, output, config):
    """Fetch PR comments from GitHub."""
    click.echo(f"🔍 Fetching comments for @{user}...")
    
    # Load config
    cfg = load_config(config)
    
    # Override with CLI args
    repo = repo or cfg['github']['repo']
    since = since or cfg['github']['since_date']
    
    # Create fetcher
    fetcher = GitHubFetcher(repo=repo)
    
    # Fetch comments
    comments = fetcher.fetch_all_comments_for_user(user, since)
    
    # Create data manager
    manager = UserDataManager(base_dir=output)
    
    # Save to user folder with metadata
    output_file = manager.save_raw_comments(
        username=user,
        comments=comments,
        metadata={
            'since_date': since,
            'repo': repo,
            'pr_count': len(set(c['pr_number'] for c in comments)),
            'total_comments': len(comments)
        }
    )
    
    click.echo(f"✅ Saved {len(comments)} comments to {output_file}")


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
@click.option('--filter-ai/--keep-ai', default=False, help='Filter all AI reviewers')
@click.option('--config', '-c', help='Config file path')
def analyze(user, data_dir, filter_ai, config):
    """Analyze PR comments and filter them."""
    click.echo(f"📊 Analyzing comments for @{user}...")
    
    # Load config
    cfg = load_config(config)
    
    # Create data manager
    manager = UserDataManager(base_dir=data_dir)
    
    # Load raw comments from user folder
    try:
        comments = manager.load_raw_comments(user)
    except FileNotFoundError as e:
        click.echo(f"❌ {e}")
        click.echo(f"💡 Run: cit fetch --user {user} --since YYYY-MM-DD")
        return
    
    # Create analyzer
    analyzer = CommentAnalyzer(
        ignored_authors=cfg['filters']['ignored_authors'],
        ignored_patterns=cfg['filters']['ignored_patterns'],
        filter_ai=filter_ai,
        filter_empty_graphite=cfg['filters']['filter_empty_graphite'],
        filter_empty_comments=cfg['filters']['filter_empty_comments'],
        filter_copilot_summaries=cfg['filters']['filter_copilot_summaries'],
        filter_ai_on_deleted_commits=cfg['filters']['filter_ai_on_deleted_commits']
    )
    
    # Determine PR author from comments (should be consistent)
    pr_author = None
    if comments and 'pr_author' in comments[0]:
        pr_author = comments[0]['pr_author']
    
    # Fetch PR commits if filtering AI on deleted commits
    pr_commits_map = None
    if cfg['filters']['filter_ai_on_deleted_commits']:
        click.echo("\n📊 Fetching PR commits for deleted commit detection...")
        from src.fetchers.github_fetcher import GitHubFetcher
        
        fetcher = GitHubFetcher(repo=cfg['github']['repo'])
        pr_commits_map = {}
        
        # Get unique PR numbers
        pr_numbers = set(c.get('pr_number') for c in comments if c.get('pr_number'))
        
        for i, pr_num in enumerate(sorted(pr_numbers), 1):
            if i % 10 == 0:
                click.echo(f"   Progress: {i}/{len(pr_numbers)} PRs...")
            pr_commits_map[pr_num] = fetcher.fetch_pr_commits(pr_num)
        
        click.echo(f"   ✅ Fetched commits for {len(pr_commits_map)} PRs")
    
    # Analyze (with pr_author for self-comment filtering and pr_commits_map for deleted commit filtering)
    result = analyzer.filter_comments(comments, pr_author=pr_author, pr_commits_map=pr_commits_map)
    
    # Save to user folder
    output_file = manager.save_analyzed_comments(user, result)
    
    click.echo(f"\n✅ Analysis complete:")
    click.echo(f"   Valid: {result['stats']['valid']}")
    click.echo(f"   Ignored: {result['stats']['ignored']}")
    click.echo(f"   Unique authors: {result['stats']['unique_authors']}")
    click.echo(f"\n💾 Saved to {output_file}")


@main.command()
@click.option('--input', '-i', required=True, help='Input JSON file (analyzed)')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--name', '-n', required=True, help='Full name')
@click.option('--email', '-e', required=True, help='Email address')
@click.option('--pr-count', '-p', type=int, required=True, help='Number of PRs')
@click.option('--output', '-o', default='output', help='Output directory')
def generate(input, user, name, email, pr_count, output):
    """Generate HTML dashboard from analyzed comments."""
    click.echo(f"🎨 Generating dashboard for @{user}...")
    
    # Load analyzed comments
    with open(input, 'r') as f:
        data = json.load(f)
    
    comments = data['valid']
    stats = data['stats']
    stats['pr_count'] = pr_count
    
    # Calculate metrics
    analyzer = CommentAnalyzer()
    metrics = analyzer.calculate_metrics(comments, pr_count)
    stats.update(metrics)
    
    # Generate HTML
    os.makedirs(output, exist_ok=True)
    output_file = os.path.join(output, f"comments_{user}.html")
    
    generator = HTMLGenerator()
    generator.generate_comment_browser(
        user_name=name,
        user_email=email,
        github_username=user,
        comments=comments,
        stats=stats,
        output_path=output_file
    )
    
    click.echo(f"✅ Dashboard generated: {output_file}")


@main.command()
@click.option('--email', '-e', required=True, help='Jira email')
@click.option('--token', '-t', required=True, help='Jira API token')
@click.option('--user', '-u', required=True, help='User email to fetch tickets for')
@click.option('--output', '-o', default='data', help='Output directory')
@click.option('--config', '-c', help='Config file path')
def fetch_jira(email, token, user, output, config):
    """Fetch Jira tickets."""
    click.echo(f"🎫 Fetching Jira tickets for {user}...")
    
    # Load config
    cfg = load_config(config)
    
    # Create fetcher
    fetcher = JiraFetcher(
        email=email,
        api_token=token,
        base_url=cfg['jira']['base_url']
    )
    
    # Verify auth
    if not fetcher.verify_auth():
        click.echo("❌ Authentication failed")
        return
    
    # Fetch tickets
    tickets = fetcher.fetch_tickets_for_user(
        user_email=user,
        max_results=cfg['jira']['max_results']
    )
    
    # Save to file
    os.makedirs(output, exist_ok=True)
    output_file = os.path.join(output, f"jira_{user.split('@')[0]}.json")
    
    with open(output_file, 'w') as f:
        json.dump(tickets, f, indent=2)
    
    click.echo(f"✅ Saved {len(tickets)} tickets to {output_file}")


@main.command()
@click.option('--port', '-p', default=8000, help='Port to serve on')
@click.option('--directory', '-d', default='output', help='Directory to serve')
def serve(port, directory):
    """Serve HTML dashboards locally."""
    import http.server
    import socketserver
    
    os.chdir(directory)
    
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", port), Handler) as httpd:
        click.echo(f"🌐 Serving at http://localhost:{port}/")
        click.echo(f"📁 Directory: {directory}")
        click.echo("Press Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            click.echo("\n👋 Stopped")


@main.command('coding-guide')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Data directory')
def coding_guide(user, data_dir):
    """Generate coding standards guide from comments."""
    from src.analyzers.coding_guide_generator import CodingGuideGenerator
    
    click.echo(f"📚 Generating coding standards guide for @{user}...")
    
    # Create data manager
    manager = UserDataManager(base_dir=data_dir)
    
    # Load analyzed comments from user folder
    try:
        data = manager.load_analyzed_comments(user)
    except FileNotFoundError as e:
        click.echo(f"❌ {e}")
        click.echo(f"💡 Run: cit analyze --user {user}")
        return
    
    comments = data.get('valid', [])
    
    # Categorize comments
    generator = CodingGuideGenerator()
    categorized = generator.categorize_all_comments(comments)
    deduped = generator.deduplicate_comments(categorized)
    stats = generator.generate_category_stats(deduped)
    
    # Save to user folder
    output_file = manager.save_coding_guide(user, {
        'categorized': deduped,
        'stats': stats
    })
    
    click.echo(f"\n✅ Coding guide data generated:")
    click.echo(f"   Total categories: {len(deduped)}")
    click.echo(f"   Total comments: {sum(len(c) for c in deduped.values())}")
    click.echo(f"   Saved to: {output_file}")
    click.echo(f"\n💡 Next: Use this data to generate HTML guide")


@main.command('compare')
@click.option('--users', '-u', required=True, help='Comma-separated GitHub usernames')
@click.option('--metric', '-m', default='avg_comments_per_pr', help='Comparison metric')
@click.option('--output', '-o', default='output', help='Output directory')
def compare(users, metric, output):
    """Compare multiple engineers."""
    from src.analyzers.comparison_analyzer import ComparisonAnalyzer
    
    user_list = [u.strip() for u in users.split(',')]
    click.echo(f"⚖️  Comparing engineers: {', '.join(user_list)}")
    click.echo(f"   Metric: {metric}")
    
    # Create analyzer
    analyzer = ComparisonAnalyzer()
    
    # Load data for each user
    for username in user_list:
        data_file = os.path.join(output, f"analyzed_comments_{username}.json")
        
        if not os.path.exists(data_file):
            click.echo(f"⚠️  No data found for {username} at {data_file}")
            continue
        
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        analyzer.add_engineer_data(username, username, data)
    
    # Generate comparison
    comparison = analyzer.compare_engineers(user_list, metric)
    
    # Save comparison
    os.makedirs(output, exist_ok=True)
    output_file = os.path.join(output, "engineer_comparison.json")
    
    with open(output_file, 'w') as f:
        json.dump(comparison, f, indent=2)
    
    click.echo(f"\n✅ Comparison generated:")
    for engineer in comparison['engineers']:
        click.echo(f"   {engineer['name']}: {engineer.get(metric, 0)}")
    click.echo(f"\n💾 Saved to {output_file}")


@main.command('case-study')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--name', '-n', required=True, help='Full name')
@click.option('--start', '-s', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end', '-e', required=True, help='End date (YYYY-MM-DD)')
@click.option('--weeks', '-w', default=26, type=int, help='Analysis period in weeks')
@click.option('--repo', '-r', help='Repository (owner/repo)')
@click.option('--output', '-o', default='output', help='Output directory')
@click.option('--config', '-c', help='Config file path')
def case_study(user, name, start, end, weeks, repo, output, config):
    """Generate case study analysis for an engineer."""
    from src.analyzers.comparison_analyzer import ComparisonAnalyzer
    
    click.echo(f"📊 Generating case study for {name} (@{user})")
    click.echo(f"   Period: {start} to {end} ({weeks} weeks)")
    
    # Load config
    cfg = load_config(config)
    repo = repo or cfg['github']['repo']
    
    # Fetch PRs for the period
    fetcher = GitHubFetcher(repo=repo)
    prs = fetcher.fetch_user_prs(user, since_date=start)
    
    click.echo(f"   Found {len(prs)} PRs")
    
    # Fetch comments for these PRs
    all_comments = []
    for pr in prs:
        pr_comments = fetcher.fetch_pr_comments(pr['number'])
        for comment_type in ['reviews', 'inline', 'general']:
            all_comments.extend(pr_comments[comment_type])
    
    click.echo(f"   Found {len(all_comments)} comments")
    
    # Analyze
    analyzer = ComparisonAnalyzer()
    analyzer.add_engineer_data(user, name, {
        'prs': prs,
        'comments': all_comments
    })
    
    study = analyzer.generate_case_study(user, start, end, weeks)
    
    # Save case study
    os.makedirs(output, exist_ok=True)
    output_file = os.path.join(output, f"case_study_{user}.json")
    
    with open(output_file, 'w') as f:
        json.dump(study, f, indent=2)
    
    click.echo(f"\n✅ Case study generated:")
    click.echo(f"   PRs: {study['total_prs']}")
    click.echo(f"   Comments: {study['total_comments']}")
    click.echo(f"   Avg comments/PR: {study['avg_comments_per_pr']}")
    click.echo(f"   Improvement: {study['improvement']['improvement_pct']}%")
    click.echo(f"\n💾 Saved to {output_file}")


@main.command('list-users')
@click.option('--data-dir', '-d', default='data', help='Data directory')
def list_users(data_dir):
    """List all users with data."""
    manager = UserDataManager(base_dir=data_dir)
    
    users = manager.list_users()
    
    if not users:
        click.echo(f"\n⚠️  No users found in {data_dir}/")
        click.echo(f"💡 Fetch data for a user: cit fetch --user alice --since 2025-01-01")
        return
    
    click.echo(f"\n✅ Found {len(users)} user(s) with data in {data_dir}/:\n")
    
    for username in users:
        summary = manager.get_user_summary(username)
        
        click.echo(f"   📁 {username}/")
        
        if summary['has_raw']:
            size = summary.get('has_raw_size', '')
            click.echo(f"      ✓ Raw comments        {size}")
        
        if summary['has_analyzed']:
            size = summary.get('has_analyzed_size', '')
            click.echo(f"      ✓ Analyzed comments   {size}")
        
        if summary['has_coding_guide']:
            size = summary.get('has_coding_guide_size', '')
            click.echo(f"      ✓ Coding guide        {size}")
        
        if summary['has_case_study']:
            size = summary.get('has_case_study_size', '')
            click.echo(f"      ✓ Case study          {size}")
        
        if summary['has_jira']:
            size = summary.get('has_jira_size', '')
            click.echo(f"      ✓ Jira tickets        {size}")
        
        if 'metadata' in summary:
            meta = summary['metadata']
            click.echo(f"      📊 PRs: {meta.get('pr_count', 'N/A')} | Period: {meta.get('since_date', 'N/A')}")
            click.echo(f"      📅 Last updated: {meta.get('last_updated', 'N/A')[:10]}")
        
        click.echo()


@main.command('pr-breakdown')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--output-dir', '-o', default='output/dashboards', help='Output directory for HTML dashboard')
@click.option('--data-dir', '-d', default='data', help='Base directory for user data')
def pr_breakdown(user, output_dir, data_dir):
    """Generate PR breakdown dashboard HTML."""
    click.echo(f"📊 Generating PR breakdown for @{user}...")
    
    # Create data manager
    manager = UserDataManager(base_dir=data_dir)
    
    # Load data
    try:
        raw_comments = manager.load_raw_comments(user)
        analyzed_data = manager.load_analyzed_comments(user)
    except FileNotFoundError as e:
        click.echo(f"❌ {e}")
        click.echo(f"💡 Run: cit fetch --user {user} && cit analyze --user {user}")
        return
    
    # Get metadata
    summary = manager.get_user_summary(user)
    metadata = summary.get('metadata', {})
    
    # Create generator
    generator = PRBreakdownGenerator()
    
    # Generate HTML
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, f"pr_breakdown_{user}.html")
    
    generated_file = generator.generate_breakdown(
        username=user,
        raw_comments=raw_comments,
        analyzed_data=analyzed_data,
        output_path=output_file
    )
    
    click.echo(f"\n✅ PR breakdown generated:")
    click.echo(f"   File: {generated_file}")
    click.echo(f"   PRs: {metadata.get('pr_count', 'N/A')}")
    click.echo(f"   Valid: {len(analyzed_data['valid'])}")
    click.echo(f"   Avg: {len(analyzed_data['valid'])/metadata.get('pr_count', 1):.1f}/PR")
    
    # Open in browser (optional)
    try:
        import subprocess
        subprocess.run(['open', generated_file], check=False)
        click.echo(f"   🌐 Opened in browser")
    except Exception:
        pass


@main.command()
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--data-dir', '-d', default='data', help='Base directory for user data')
@click.option('--output', '-o', help='Output directory (default: output/analysis/)')
@click.option('--config', '-c', help='Config file path')
def code_review_analysis(user, data_dir, output, config):
    """Generate comprehensive code review analysis from CLEANED comments (674 for pavanduo)."""
    click.echo(f"📚 Generating code review analysis for @{user}...")
    
    cfg = load_config(config)
    manager = UserDataManager(base_dir=data_dir)
    
    # Load CLEANED comments (after basic cleaning, before quality filtering)
    # This includes self-comments, bots, etc. for learning purposes
    try:
        cleaned_comments = manager.load_cleaned_comments(user)
        click.echo(f"✅ Loaded {len(cleaned_comments)} cleaned comments (includes self-comments, bots)")
    except FileNotFoundError as e:
        click.echo(f"❌ {e}")
        click.echo(f"💡 Run: cit fetch --user {user} --since YYYY-MM-DD")
        return
    
    # Determine output directory
    if output is None:
        output = Path('output') / 'analysis'
    else:
        output = Path(output)
    
    # Generate analysis (using cleaned comments - 674 for pavanduo)
    generator = CodeReviewAnalysisGenerator()
    analysis_file = generator.generate_analysis(
        username=user,
        cleaned_comments=cleaned_comments,  # Using cleaned (674), not raw (1590)
        output_dir=str(output)
    )
    
    # Count stats
    total_comments = len(cleaned_comments)
    
    click.echo(f"\n✅ Code review analysis generated:")
    click.echo(f"   File: {analysis_file}")
    click.echo(f"   Total comments: {total_comments}")
    
    # Open in browser (optional)
    try:
        import subprocess
        subprocess.run(['open', analysis_file], check=False)
        click.echo(f"   🌐 Opened in browser")
    except Exception:
        pass


@main.command('compare')
@click.option('--config', '-c', help='Config file path')
@click.option('--output', '-o', default='output/comparison', help='Output directory')
def compare(config, output):
    """Generate case study comparison hub across multiple engineers."""
    click.echo("📊 Generating case study comparison hub...")
    
    from src.generators.comparison_generator import ComparisonGenerator
    
    # Define engineers to compare (excluding Yunze H2)
    engineers = [
        {
            'name': 'Pavan',
            'username': 'pavanduo',
            'start_date': '2025-06-09',
            'period': 'Jun 9 - Dec 8, 2025'
        },
        {
            'name': 'Abhijit',
            'username': 'abhijit90-eng',
            'start_date': '2024-08-09',
            'period': 'Aug 9, 2024 - Feb 6, 2025'
        },
        {
            'name': 'Bhumik',
            'username': 'Bhumik',
            'start_date': '2025-05-13',
            'period': 'May 13 - Nov 11, 2025'
        },
        {
            'name': 'Yunze H1',
            'username': 'Yunze-Li-H1',
            'start_date': '2022-06-02',
            'period': 'Jun 2 - Dec 1, 2022'
        }
    ]
    
    # Generate comparison hub
    generator = ComparisonGenerator()
    output_file = generator.generate_hub(engineers, output)
    
    click.echo(f"\n✅ Comparison hub generated:")
    click.echo(f"   Main hub: {output_file}")
    click.echo(f"   Engineers compared: {len(engineers)}")
    click.echo(f"   Pages created: index.html, comparison_detailed.html, weekly_progression.html")


@main.command('home')
@click.option('--user', '-u', required=True, help='GitHub username')
@click.option('--config', '-c', help='Config file path')
@click.option('--output', '-o', default='output', help='Output directory')
def home(user, config, output):
    """Generate home page dashboard."""
    click.echo(f"🏠 Generating home page dashboard for @{user}...")
    
    from src.generators.home_generator import HomeGenerator
    from src.storage.user_data_manager import UserDataManager
    
    # Load user data to get counts
    manager = UserDataManager()
    pr_count = 0
    jira_count = 0
    
    try:
        # Get PR count from raw comments
        raw_comments = manager.load_raw_comments(user)
        prs = set(c['pr_number'] for c in raw_comments)
        pr_count = len(prs)
    except Exception:
        pass
    
    try:
        # Check if Jira data exists
        import json
        jira_file = manager.user_dir(user) / 'jira_tickets.json'
        if jira_file.exists():
            with open(jira_file) as f:
                jira_data = json.load(f)
                jira_count = len(jira_data.get('tickets', []))
    except Exception:
        pass
    
    # Generate home page
    generator = HomeGenerator(output)
    output_file = generator.generate_home(user, pr_count, jira_count)
    
    click.echo(f"\n✅ Home page generated:")
    click.echo(f"   File: {output_file}")
    click.echo(f"   PRs: {pr_count}")
    click.echo(f"   Jira tickets: {jira_count if jira_count > 0 else 'N/A'}")


if __name__ == '__main__':
    main()

