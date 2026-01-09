#!/usr/bin/env python3
"""
Test script for restored functionality - bypasses buggy CLI glue layer.
Tests the generators directly with sample data.
"""

import json
from datetime import datetime
from pathlib import Path

def create_sample_data():
    """Create minimal sample data for testing."""
    
    # Sample PRs
    sample_prs = [12345, 12346, 12347]
    
    # Sample comments
    sample_comments = [
        {
            'pr_number': 12345,
            'author': 'reviewer1',
            'body': 'This coroutine should use withContext for better scope management',
            'url': 'https://github.com/duolingo/duolingo-android/pull/12345#comment1',
            'created_at': '2025-06-10T10:00:00Z',
            'pr_title': 'Add user authentication feature',
            'pr_url': 'https://github.com/duolingo/duolingo-android/pull/12345'
        },
        {
            'pr_number': 12345,
            'author': 'reviewer2',
            'body': 'Please rename this variable to be more descriptive',
            'url': 'https://github.com/duolingo/duolingo-android/pull/12345#comment2',
            'created_at': '2025-06-10T11:00:00Z',
            'pr_title': 'Add user authentication feature',
            'pr_url': 'https://github.com/duolingo/duolingo-android/pull/12345'
        },
        {
            'pr_number': 12346,
            'author': 'reviewer1',
            'body': 'We should add unit tests for this Observable subscription',
            'url': 'https://github.com/duolingo/duolingo-android/pull/12346#comment1',
            'created_at': '2025-06-11T10:00:00Z',
            'pr_title': 'Refactor network layer',
            'pr_url': 'https://github.com/duolingo/duolingo-android/pull/12346'
        },
        {
            'pr_number': 12347,
            'author': 'reviewer2',
            'body': 'This experiment treatment should check for null before accessing',
            'url': 'https://github.com/duolingo/duolingo-android/pull/12347#comment1',
            'created_at': '2025-06-12T10:00:00Z',
            'pr_title': 'Add A/B test for new feature',
            'pr_url': 'https://github.com/duolingo/duolingo-android/pull/12347'
        }
    ]
    
    return sample_prs, sample_comments


def test_pr_breakdown():
    """Test PR breakdown generator with restored templates."""
    print("\n🧪 Testing PR Breakdown Generator...")
    
    from src.generators.pr_breakdown.generator import PRBreakdownGenerator
    from src.domain.models.breakdown_request import BreakdownRequest
    
    sample_prs, sample_comments = create_sample_data()
    
    # Prepare data structure
    analyzed_data = {
        'valid': sample_comments,
        'ignored': []
    }
    
    # Create request
    request = BreakdownRequest(
        username='test_user',
        raw_comments=sample_comments,
        analyzed_data=analyzed_data,
        output_path='output/test_pr_breakdown.html'
    )
    
    # Generate
    generator = PRBreakdownGenerator('duolingo/duolingo-android')
    output_path = generator.generate_breakdown(request)
    
    # Validate
    output_file = Path(output_path)
    if output_file.exists():
        content = output_file.read_text()
        
        checks = {
            'HTML structure': '<html' in content and '</html>' in content,
            'Username': 'test_user' in content,
            'Table present': '<table' in content,
            'Search box': 'searchInput' in content,
            'Filter buttons': 'filterPRs' in content,
            'Tier distribution': 'Diamond' in content and 'Gold' in content,
            'Modal structure': 'prAnalysisModal' in content,
            'JavaScript': 'function openPRAnalysis' in content,
        }
        
        print(f"✅ Generated: {output_path}")
        print(f"   File size: {len(content):,} characters")
        for check, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"   {status} {check}")
        
        return all(checks.values())
    else:
        print(f"❌ File not generated: {output_path}")
        return False


def test_code_review_analysis():
    """Test code review analysis generator with restored categories."""
    print("\n🧪 Testing Code Review Analysis Generator...")
    
    from src.generators.code_review.generator import CodeReviewAnalysisGenerator
    from src.generators.code_review.category_config import CATEGORIES
    
    _, sample_comments = create_sample_data()
    
    # Generate
    generator = CodeReviewAnalysisGenerator()
    output_path = generator.generate_analysis(
        username='test_user',
        cleaned_comments=sample_comments,
        output_dir='output/test_analysis'
    )
    
    # Validate
    output_file = Path(output_path)
    if output_file.exists():
        content = output_file.read_text()
        
        checks = {
            'HTML structure': '<html' in content and '</html>' in content,
            'Username': 'test_user' in content,
            'Master-detail layout': 'sidebar' in content and 'category-item' in content,
            'Categories loaded': len(CATEGORIES) == 16,
            'RxJava category': 'RxJava' in content,
            'Coroutines category': 'Coroutines' in content,
            'Naming category': 'Naming' in content,
            'Confidence badges': 'confidence-badge' in content,
            'JavaScript navigation': 'function showCategory' in content,
        }
        
        print(f"✅ Generated: {output_path}")
        print(f"   File size: {len(content):,} characters")
        print(f"   Categories: {len(CATEGORIES)} (restored from 2)")
        for check, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"   {status} {check}")
        
        return all(checks.values())
    else:
        print(f"❌ File not generated: {output_path}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("🎯 Testing Restored Functionality (bypassing buggy CLI)")
    print("=" * 60)
    
    results = []
    
    # Test PR breakdown
    try:
        results.append(('PR Breakdown', test_pr_breakdown()))
    except Exception as e:
        print(f"❌ PR Breakdown test failed: {e}")
        import traceback
        traceback.print_exc()
        results.append(('PR Breakdown', False))
    
    # Test code review analysis
    try:
        results.append(('Code Review Analysis', test_code_review_analysis()))
    except Exception as e:
        print(f"❌ Code Review Analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        results.append(('Code Review Analysis', False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {name}")
    
    all_passed = all(passed for _, passed in results)
    if all_passed:
        print("\n🎉 All tests passed! Restoration successful!")
        print("\n📂 Generated files:")
        print("   - output/test_pr_breakdown.html")
        print("   - output/test_analysis/test_user_code_review_analysis.html")
        print("\n💡 Open these files in a browser to see the restored features!")
    else:
        print("\n⚠️  Some tests failed. Check errors above.")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    exit(main())
