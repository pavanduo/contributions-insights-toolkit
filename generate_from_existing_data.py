#!/usr/bin/env python3
"""
Generate HTML reports from existing pavanduo data
Uses the data fetched yesterday to generate reports with restored templates
"""

from pathlib import Path
from src.services.core.dependency_factory import DependencyFactory

def main():
    print("=" * 60)
    print("🎨 Generating HTML Reports from Existing Data")
    print("=" * 60)
    
    username = "pavanduo"
    repo = "duolingo/duolingo-android"
    data_dir = "data"
    output_dir = "output"
    
    # Check if data exists
    data_path = Path(data_dir) / username
    if not data_path.exists():
        print(f"\n❌ No data found for {username} in {data_dir}")
        return 1
    
    print(f"\n📂 Found existing data for {username}:")
    for file in data_path.iterdir():
        if file.is_file():
            size = file.stat().st_size
            print(f"   ✅ {file.name} ({size:,} bytes)")
    
    # Create generators
    factory = DependencyFactory()
    pr_gen = factory.create_pr_generator(repo)
    review_gen = factory.create_review_generator()
    
    # Load analyzed data
    from src.infrastructure.storage.user_data_manager import UserDataManager
    data_manager = UserDataManager(data_dir)
    
    print(f"\n📊 Loading analyzed data...")
    analyzed_data = data_manager.load_analyzed_comments(username)
    print(f"   ✅ Loaded analysis data")
    
    # Generate PR Breakdown
    print(f"\n📄 Generating PR Breakdown...")
    from src.domain.models.breakdown_request import BreakdownRequest
    import json
    
    # Load pr_list (includes all PRs, even those with 0 comments)
    pr_list_file = data_path / "pr_list.json"
    with open(pr_list_file) as f:
        pr_list_data = json.load(f)
    print(f"   📊 Loaded {len(pr_list_data)} PRs from pr_list.json")
    
    # Use cleaned_comments as raw input since raw_comments.json is empty
    # For PR breakdown, we need all comments (valid + ignored) to show the full picture
    cleaned_file = data_path / "cleaned_comments.json"
    with open(cleaned_file) as f:
        cleaned_comments = json.load(f)
    print(f"   📊 Loaded {len(cleaned_comments)} cleaned comments")
    
    user_output_dir = f"{output_dir}/{username}"
    Path(user_output_dir).mkdir(parents=True, exist_ok=True)
    pr_breakdown_file = f"{user_output_dir}/pr_breakdown.html"
    
    breakdown_request = BreakdownRequest(
        username=username,
        raw_comments=cleaned_comments,  # Using cleaned as raw
        analyzed_data=analyzed_data,
        output_path=pr_breakdown_file,
        pr_list=pr_list_data  # Pass full PR list to show all PRs
    )
    pr_breakdown_path = pr_gen.generate_breakdown(breakdown_request)
    print(f"   ✅ Generated: {pr_breakdown_path}")
    
    # Generate Code Review Analysis
    print(f"\n📄 Generating Code Review Analysis...")
    analysis_output_dir = f"{output_dir}/analysis"
    Path(analysis_output_dir).mkdir(parents=True, exist_ok=True)
    
    # Use 'valid' comments from analyzed_data (these are the cleaned comments)
    cleaned_comments = analyzed_data.get('valid', analyzed_data.get('cleaned_comments', []))
    review_path = review_gen.generate_analysis(username, cleaned_comments, analysis_output_dir)
    print(f"   ✅ Generated: {review_path}")
    
    print("\n" + "=" * 60)
    print("🎉 SUCCESS! Both reports generated")
    print("=" * 60)
    
    print(f"\n📁 Generated files:")
    print(f"   1. PR Breakdown: {pr_breakdown_path}")
    print(f"   2. Code Review:  {review_path}")
    
    # Open in browser
    print("\n🌐 Opening PR Breakdown in browser...")
    import os
    os.system(f"open '{pr_breakdown_path}'")
    
    return 0

if __name__ == "__main__":
    exit(main())
