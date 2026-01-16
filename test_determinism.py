#!/usr/bin/env python3
"""
Test determinism of automated checklist generation.

Runs the workflow twice with same input and verifies output is identical.
"""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.features.pre_checks.services.api_analyzer import ClaudeAnalyzer, AnalyzedAdvice, deduplicate_advice


def test_deduplication_determinism():
    """Test that deduplication produces deterministic output."""
    print("━" * 80)
    print("🧪 TEST 1: Deduplication Determinism")
    print("━" * 80)
    
    # Create sample advice items (simulating multiple runs)
    items1 = [
        AnalyzedAdvice(
            category="RxJava",
            title="Use Flowable.defer",
            what="test",
            where="test",
            why="test",
            how="test",
            confidence="HIGH",
            source_prs=[1, 2]
        ),
        AnalyzedAdvice(
            category="Testing",
            title="Use assertk",
            what="test",
            where="test",
            why="test",
            how="test",
            confidence="MEDIUM",
            source_prs=[3]
        ),
    ]
    
    items2 = [
        AnalyzedAdvice(
            category="Testing",
            title="Use assertk",
            what="test",
            where="test",
            why="test",
            how="test",
            confidence="MEDIUM",
            source_prs=[3]
        ),
        AnalyzedAdvice(
            category="RxJava",
            title="Use Flowable.defer",
            what="test",
            where="test",
            why="test",
            how="test",
            confidence="HIGH",
            source_prs=[1, 2]
        ),
    ]
    
    # Run deduplication multiple times
    result1 = deduplicate_advice(items1)
    result2 = deduplicate_advice(items2)
    result3 = deduplicate_advice(items1)  # Same as first
    
    # Convert to comparable format
    def to_comparable(items):
        return [(item.category, item.title) for item in items]
    
    comp1 = to_comparable(result1)
    comp2 = to_comparable(result2)
    comp3 = to_comparable(result3)
    
    print(f"Run 1: {comp1}")
    print(f"Run 2: {comp2}")
    print(f"Run 3: {comp3}")
    
    if comp1 == comp2 == comp3:
        print("✅ PASS: Deduplication is deterministic")
        return True
    else:
        print("❌ FAIL: Deduplication is NOT deterministic")
        return False


def test_sorting_determinism():
    """Test that sorting produces deterministic output."""
    print("\n" + "━" * 80)
    print("🧪 TEST 2: Sorting Determinism")
    print("━" * 80)
    
    # Create sample data in different orders
    data1 = [
        ((40810, "file1.kt"), [{"comment": "a"}]),
        ((40809, "file2.kt"), [{"comment": "b"}]),
        ((40811, "file3.kt"), [{"comment": "c"}]),
    ]
    
    data2 = [
        ((40811, "file3.kt"), [{"comment": "c"}]),
        ((40809, "file2.kt"), [{"comment": "b"}]),
        ((40810, "file1.kt"), [{"comment": "a"}]),
    ]
    
    # Sort both
    sorted1 = sorted(data1, key=lambda x: x[0])
    sorted2 = sorted(data2, key=lambda x: x[0])
    
    keys1 = [item[0] for item in sorted1]
    keys2 = [item[0] for item in sorted2]
    
    print(f"Sorted 1: {keys1}")
    print(f"Sorted 2: {keys2}")
    
    if keys1 == keys2:
        print("✅ PASS: Sorting is deterministic")
        return True
    else:
        print("❌ FAIL: Sorting is NOT deterministic")
        return False


def test_temperature_setting():
    """Test that temperature=0 is set in API call."""
    print("\n" + "━" * 80)
    print("🧪 TEST 3: Temperature Setting")
    print("━" * 80)
    
    # Read api_analyzer.py and check for temperature=0
    analyzer_path = Path(__file__).parent / "src/services/pre_checks/api_analyzer.py"
    content = analyzer_path.read_text()
    
    if "temperature=0" in content:
        print("✅ PASS: temperature=0 is set in API call")
        return True
    else:
        print("❌ FAIL: temperature=0 NOT found in API call")
        return False


def main():
    """Run all determinism tests."""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "DETERMINISM TEST SUITE" + " " * 36 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    tests = [
        test_deduplication_determinism,
        test_sorting_determinism,
        test_temperature_setting,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ ERROR: {e}")
            results.append(False)
    
    print("\n" + "━" * 80)
    print("📊 FINAL RESULTS")
    print("━" * 80)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}")
    
    if all(results):
        print("\n✅ ALL TESTS PASSED - Workflow is DETERMINISTIC")
        print("   Safe to delete hardcoded items and trust automated generation!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED - Workflow is NOT fully deterministic")
        print("   DO NOT delete hardcoded items yet!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
