#!/usr/bin/env python3
"""
Fetch fresh data for pavanduo with URL support
This will test the updated GraphQL query and parsers
"""

import os
from pathlib import Path
from datetime import datetime, timedelta
from src.infrastructure.github.github_fetcher import GitHubFetcher
from src.features.code_review.analyzers.comment_analyzer import CommentAnalyzer
from src.infrastructure.storage.user_data_manager import UserDataManager
from src.services.core.dependency_factory import DependencyFactory
import json

def main():
    print("=" * 60)
    print("🚀 Fetching Fresh Data with URL Support")
    print("=" * 60)
    
    # Configuration
    repo = "duolingo/duolingo-android"
    username = "pavanduo"
    data_dir = "data"
    output_dir = "output"
    
    # Check for GitHub token
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("\n❌ No GITHUB_TOKEN set!")
        print("Please run: export GITHUB_TOKEN=$(duo_internal login-github)")
        return 1
    
    print(f"✅ Using token: {token[:15]}...{token[-4:]}")
    
    # Create fetcher and data manager
    print(f"\n📊 Configuration:")
    print(f"   Repo: {repo}")
    print(f"   User: {username}")
    
    fetcher = GitHubFetcher(repo)
    data_manager = UserDataManager(data_dir)
    
    # Fetch PRs
    print(f"\n📡 Step 1: Fetching PRs from GitHub...")
    from src.domain.models.fetch_options import FetchOptions
    options = FetchOptions(limit=100)
    
    try:
        prs = fetcher.fetch_user_prs(username, options)
        print(f"   ✅ Found {len(prs)} PRs")
        
        if len(prs) == 0:
            print("\n❌ No PRs found. Cannot proceed.")
            return 1
        
        # Fetch comments for ALL PRs
        print(f"\n📡 Step 2: Fetching comments from ALL PRs with URL support...")
        all_comments = []
        test_limit = len(prs)
        
        for i, pr in enumerate(prs[:test_limit], 1):
            pr_num = pr['number']
            print(f"   Fetching PR #{pr_num} ({i}/{test_limit})...")
            try:
                comments = fetcher.fetch_pr_comments(pr_num)
                
                # Process all comment types
                pr_author = pr['author']['login'] if isinstance(pr.get('author'), dict) else pr.get('author', 'unknown')
                
                for review in comments.get('reviews', []):
                    review['pr_number'] = pr_num
                    review['pr_title'] = pr['title']
                    review['pr_url'] = pr['url']
                    review['pr_author'] = pr_author
                    review['type'] = 'review'
                    all_comments.append(review)
                
                for inline in comments.get('inline', []):
                    inline['pr_number'] = pr_num
                    inline['pr_title'] = pr['title']
                    inline['pr_url'] = pr['url']
                    inline['pr_author'] = pr_author
                    inline['type'] = 'inline'
                    all_comments.append(inline)
                
                for general in comments.get('general', []):
                    general['pr_number'] = pr_num
                    general['pr_title'] = pr['title']
                    general['pr_url'] = pr['url']
                    general['pr_author'] = pr_author
                    general['type'] = 'general'
                    all_comments.append(general)
                
                print(f"      → {len(comments.get('reviews', []))} reviews, {len(comments.get('inline', []))} inline, {len(comments.get('general', []))} general")
                
            except Exception as e:
                print(f"      ⚠️  Error fetching PR #{pr_num}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"\n   ✅ Total comments fetched: {len(all_comments)}")
        
        # Check if URLs are present
        print(f"\n🔍 Checking for URL fields...")
        comments_with_urls = sum(1 for c in all_comments if c.get('url'))
        print(f"   Comments with URLs: {comments_with_urls}/{len(all_comments)}")
        
        if comments_with_urls > 0:
            print(f"\n✅ SUCCESS! URLs are being fetched!")
            print(f"\n   Example URLs:")
            for comment in all_comments[:3]:
                if comment.get('url'):
                    print(f"   - {comment['type']}: {comment['url'][:80]}...")
        else:
            print(f"\n⚠️  WARNING: No URLs found in comments!")
        
        # Save to new directory
        test_data_dir = f"{data_dir}/{username}_test"
        Path(test_data_dir).mkdir(parents=True, exist_ok=True)
        
        test_file = f"{test_data_dir}/comments_with_urls.json"
        with open(test_file, 'w') as f:
            json.dump(all_comments, f, indent=2)
        
        print(f"\n💾 Saved test data to: {test_file}")
        print(f"   File size: {Path(test_file).stat().st_size:,} bytes")
        
        # Analyze comments with proper bot filtering
        print(f"\n🧹 Step 3: Analyzing comments (with bot filtering)...")
        from src.domain.models.analyzer_config import AnalyzerConfig
        from src.infrastructure.config.filter_config import BOT_AUTHORS, IGNORED_PATTERNS
        
        config = AnalyzerConfig(
            ignored_authors=BOT_AUTHORS,
            ignored_patterns=IGNORED_PATTERNS,
            filter_ai_reviewers=True  # Filter AI reviewers (copilot, graphite)
        )
        analyzer = CommentAnalyzer(config)
        analysis = analyzer.analyze_comments(all_comments, pr_count=len(prs))
        
        analysis_file = f"{test_data_dir}/analyzed_with_urls.json"
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        print(f"   ✅ Analysis saved to: {analysis_file}")
        print(f"\n📊 Filtering Results:")
        print(f"   Total comments: {len(all_comments)}")
        print(f"   Valid comments: {len(analysis['valid'])}")
        print(f"   Ignored comments: {len(analysis['ignored'])}")
        print(f"   Filtered out: {len(all_comments) - len(analysis['valid'])} ({100*(len(all_comments) - len(analysis['valid']))/len(all_comments):.1f}%)")
        
        # Generate HTML
        print(f"\n📄 Step 4: Generating HTML with URL-enabled comments...")
        
        # Code Review Analysis
        review_gen = DependencyFactory.create_review_generator()
        analysis_output = f"{output_dir}/test_with_urls"
        Path(analysis_output).mkdir(parents=True, exist_ok=True)
        
        review_path = review_gen.generate_analysis(
            f"{username}_test",
            analysis.get('valid', []),
            analysis_output
        )
        print(f"   ✅ Generated: {review_path}")
        
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! Fresh data fetched with URLs")
        print("=" * 60)
        
        print(f"\n🌐 Opening in browser...")
        os.system(f"open '{review_path}'")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit(main())
