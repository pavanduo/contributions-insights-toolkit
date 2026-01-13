#!/usr/bin/env python3
"""
Direct script to generate PR breakdown and code review analysis for pavanduo
Bypasses buggy CLI to test restored functionality with real data
"""

import os
from pathlib import Path
from datetime import datetime, timedelta
from src.services.core.orchestrator import Orchestrator
from src.domain.models.orchestrator_config import OrchestratorConfig
from src.domain.models.fetch_options import FetchOptions

def main():
    print("=" * 60)
    print("🚀 Generating Real Data Analysis for pavanduo")
    print("=" * 60)
    
    # Configuration
    repo = "duolingo/duolingo-android"
    username = "pavanduo"
    start_date = "2024-06-09"  # Fixed: was 2025 (future date!)
    weeks = 26
    output_dir = "output"
    
    # Calculate end date
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = start + timedelta(weeks=weeks)
    end_date = end.strftime("%Y-%m-%d")
    
    print(f"\n📊 Configuration:")
    print(f"   Repo: {repo}")
    print(f"   User: {username}")
    print(f"   Period: {start_date} to {end_date} ({weeks} weeks)")
    print(f"   Output: {output_dir}")
    
    # Check for GitHub token
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("\n⚠️  WARNING: GITHUB_TOKEN not set!")
        print("   Set it with: export GITHUB_TOKEN='your_token_here'")
        print("   Or the script will fail when fetching from GitHub")
        return 1
    
    print(f"\n✅ GitHub token found: {token[:8]}...{token[-4:]}")
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Create configuration
    config = OrchestratorConfig(
        repo=repo,
        data_dir='data',
        output_dir=output_dir
    )
    
    # Try without date filter first to see if we get any PRs
    fetch_options = FetchOptions(limit=100)
    
    # Create orchestrator and run
    print("\n🔄 Starting orchestration...")
    orchestrator = Orchestrator(config)
    
    try:
        print("\n📡 Step 1: Fetching PRs from GitHub...")
        prs = orchestrator.fetcher.fetch_user_prs(username, fetch_options)
        print(f"   ✅ Found {len(prs)} PRs")
        
        print("\n📡 Step 2: Fetching comments for each PR...")
        all_comments = []
        for i, pr in enumerate(prs, 1):
            pr_num = pr['number']
            print(f"   Fetching PR #{pr_num} ({i}/{len(prs)})...")
            comments = orchestrator.fetcher.fetch_pr_comments(pr_num)
            all_comments.append({
                'pr_number': pr_num,
                'pr_title': pr['title'],
                'pr_url': pr['url'],
                **comments
            })
        print(f"   ✅ Fetched comments from {len(all_comments)} PRs")
        
        print("\n📡 Step 3: Saving raw comments...")
        orchestrator.data_manager.save_raw_comments(username, all_comments)
        print("   ✅ Data saved")
        
        print("\n🧹 Step 4: Analyzing comments...")
        analysis = orchestrator.analyzer.analyze(all_comments)
        orchestrator.data_manager.save_analyzed_comments(username, analysis)
        print("   ✅ Analysis complete")
        
        print("\n📄 Step 5: Generating PR Breakdown...")
        orchestrator.generate_pr_breakdown(username)
        print("   ✅ PR Breakdown generated")
        
        print("\n📄 Step 6: Generating Code Review Analysis...")
        orchestrator.generate_code_review_analysis(username)
        print("   ✅ Code Review Analysis generated")
        
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! Analysis Complete")
        print("=" * 60)
        
        # Show generated files
        print("\n📁 Generated Files:")
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                if file.endswith('.html'):
                    filepath = os.path.join(root, file)
                    size = os.path.getsize(filepath)
                    print(f"   ✅ {filepath} ({size:,} bytes)")
        
        print("\n🌐 Opening in browser...")
        pr_breakdown = f"{output_dir}/{username}/pr_breakdown.html"
        if os.path.exists(pr_breakdown):
            os.system(f"open {pr_breakdown}")
            print(f"   Opened: {pr_breakdown}")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit(main())

