#!/usr/bin/env python3
"""
Generate pre-commit checklist from code review analysis for Android engineers
Extracts underlying principles from code review comments
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict

def extract_check_rules_from_comments(comments):
    """Extract actionable check rules from comments."""
    
    check_rule_patterns = {
        "Testing Principles": {
            "keywords": ["test", "mock", "assert", "verify", "fake"],
            "check_rule_extractors": [
                (r"(?:prefer|use|consider)\s+(?:using\s+)?`?Fake(\w+)`?\s+(?:as|instead)", 
                 "Use real/fake objects instead of mocks for better test reliability"),
                (r"(?:prefer|should)\s+(?:just\s+)?(?:creating|construct)\s+(?:a\s+)?real\s+(?:instance|object|router)",
                 "Prefer real instances over mocks when the object is simple/data class"),
                (r"(?:avoid|don't use)\s+`?any\(\)`?\s+in\s+mocks",
                 "Make mocks strict - avoid any() to catch issues early"),
                (r"(?:tests?\s+only\s+verify|ideally\s+tests?\s+only\s+verify)\s+public\s+facing\s+behavior",
                 "Tests should verify public behavior, not internal implementation"),
                (r"(?:can|could|should)\s+(?:we\s+)?(?:just\s+)?(?:assert|use)\s+`?\.?assertValue\([^)]*\)`?",
                 "Use direct assertions (assertValue) instead of manual checks"),
                (r"(?:mocks?\s+can\s+be\s+moved|common\s+mocks?\s+(?:can\s+be\s+)?defined)\s+(?:to\s+)?(?:the\s+)?(?:class|definition)",
                 "Define common mocks at class level, override in specific test cases"),
                (r"(?:don't|we don't)\s+usually\s+use\s+setUp\s+method",
                 "Initialize test variables in class body, not setUp() method"),
                (r"(?:assertion\s+chain\s+is\s+incomplete|doesn't\s+complete\s+(?:with|verification))",
                 "Complete assertion chains - assertThat().contains() needs .isTrue()"),
                (r"test\s+(?:name|method)\s+(?:suggests|indicates).*but\s+(?:implementation|actually)",
                 "Test name must accurately describe what is being tested"),
            ]
        },
        
        "Experiment Best Practices": {
            "keywords": ["experiment", "treatment", "condition", "overtreatment", "getconditionandtreat"],
            "check_rule_extractors": [
                (r"(?:overtreatment|getConditionAndTreat.*called\s+before|evaluate\s+(?:the\s+)?experiment.*after)",
                 "Call getConditionAndTreat() AFTER eligibility checks to prevent overtreatment"),
                (r"(?:should\s+not\s+have\s+a\s+treatment\s+record|treatment\s+record.*not\s+(?:necessarily\s+)?static)",
                 "Don't store treatment records as state - observe them as flows"),
                (r"(?:use\s+a\s+client-side\s+experiment|should\s+use\s+a\s+client-side)",
                 "Use client-side experiments for logged-out users, not hardcoded CONTROL"),
                (r"(?:global\s+fakeExperimentsRepository|can\s+have\s+a\s+global\s+fake)",
                 "Use global FakeExperimentsRepository in tests, switch conditions with indexing"),
                (r"(?:pass\s+the\s+treatment\s+record|just\s+return\s+(?:a\s+)?flowable.*treatment)",
                 "Pass TreatmentRecord as parameter, don't fetch inside methods"),
            ]
        },
        
        "RxJava & Reactive Patterns": {
            "keywords": ["rxjava", "observable", "flowable", "subscribe", "disposable"],
            "check_rule_extractors": [
                (r"(?:avoid|discourage)\s+nested\s+subscriptions",
                 "Avoid nested subscriptions - use operators (flatMap, switchMap) instead"),
                (r"(?:return\s+(?:a\s+)?flowable|make\s+(?:the\s+)?code\s+return).*so\s+(?:they|callers)\s+can\s+(?:control|subscribe)",
                 "Return Flowable/Observable, let callers control subscription lifecycle"),
                (r"(?:should\s+(?:not\s+)?subscribe.*unsubscribe|suppress.*memory\s+leak)",
                 "Don't subscribe without unsubscribing - causes memory leaks"),
                (r"(?:add|use)\s+\.unsubscribeOnCleared\(\)",
                 "Add unsubscribeOnCleared() for subscriptions in ViewModels"),
                (r"(?:pass\s+the\s+treatment\s+record.*different\s+flows|doesn't\s+happen\s+until)",
                 "Pass TreatmentRecord through operators - treatment happens on consumption"),
            ]
        },
        
        "Kotlin Idioms & Best Practices": {
            "keywords": ["kotlin", "let", "apply", "also", "run", "with", "val", "var"],
            "check_rule_extractors": [
                (r"(?:change|use)\s+(?:'private\s+)?var.*(?:'private\s+)?val.*(?:never\s+reassigned)",
                 "Use 'val' for immutable variables that are never reassigned"),
                (r"(?:data\s+class).*(?:could\s+just\s+construct|avoid\s+the\s+mock)",
                 "Construct real instances of data classes instead of mocking them"),
                (r"(?:remove|don't\s+need)\s+(?:the\s+)?`?@?JvmOverloads`?.*(?:forbidden|lint)",
                 "Avoid @JvmOverloads - it's forbidden by lint rules"),
                (r"(?:sealed\s+class|can\s+(?:we\s+)?(?:create|use)\s+(?:a\s+)?sealed\s+class)",
                 "Use sealed classes for finite state machines and type-safe hierarchies"),
                (r"(?:shouldn't|avoid)\s+(?:we\s+)?(?:introduce|use)\s+null\s+when\s+not\s+needed",
                 "Avoid nullable types when null is not a valid state"),
                (r"(?:use|prefer).*method\s+reference.*(?:instead\s+of|rather\s+than)\s+lambda",
                 "Use method references instead of redundant lambdas"),
            ]
        },
        
        "Architecture & Code Structure": {
            "keywords": ["architecture", "viewmodel", "repository", "business logic", "view"],
            "check_rule_extractors": [
                (r"(?:bad\s+practice|shouldn't).*business\s+logic\s+in\s+(?:the\s+)?view",
                 "Keep business logic in ViewModel/Repository, not in Views/Fragments"),
                (r"(?:create|use)\s+(?:an\s+)?enum\s+class.*(?:in\s+(?:the\s+)?VM|viewmodel)",
                 "Use enums/sealed classes in ViewModel to represent states"),
                (r"(?:extract|move).*(?:separate|another)\s+(?:method|class|module)",
                 "Extract complex logic into separate methods/classes for readability"),
                (r"(?:use|inject)\s+`?singleton`?\s+class.*(?:instead\s+of)\s+`?objects?`?",
                 "Use @Singleton classes instead of objects for testability"),
            ]
        },
        
        "Memory & Lifecycle Management": {
            "keywords": ["memory", "leak", "lifecycle", "dispose", "cleanup"],
            "check_rule_extractors": [
                (r"(?:memory\s+leak|not\s+removed|should\s+remove).*(?:callback|runnable)",
                 "Remove callbacks/runnables in cleanup to prevent memory leaks"),
                (r"(?:clear\s+up|cleanup|release)\s+(?:these\s+)?references.*(?:destroyed)",
                 "Clear references to views/resources when fragment/activity is destroyed"),
                (r"(?:release.*moved|move.*cleanup)\s+(?:inside|to)\s+`?on(?:\w+)?Destroyed`?",
                 "Release resources in onDestroyed/onCleared lifecycle callbacks"),
            ]
        },
        
        "UI/UX & Android Best Practices": {
            "keywords": ["view", "layout", "animation", "compose", "xml", "ui"],
            "check_rule_extractors": [
                (r"(?:implement|use|migrate).*compose\s+instead\s+of\s+xml",
                 "Prefer Jetpack Compose for new UI components over XML layouts"),
                (r"(?:standard\s+behaviors?|shouldn't.*manually).*(?:disabled|alpha|enabled)",
                 "Use standard isEnabled for button states instead of manual alpha changes"),
                (r"(?:findviewbyid|banned\s+by\s+lint|violates.*lint).*(?:view\s+binding)",
                 "Use View Binding instead of findViewById (banned by lint)"),
                (r"(?:programmatically|same\s+style).*(?:handle\s+all|one\s+place)",
                 "Handle view properties (elevation, transZ) programmatically in one place"),
                (r"(?:use|define)\s+`?duo(?:Spacing|Dimen)`?.*(?:instead\s+of).*(?:magic|hardcoded)",
                 "Use duoSpacing/dimensions from resources instead of hardcoded values"),
            ]
        },
        
        "Code Quality & Readability": {
            "keywords": ["naming", "clarity", "readability", "descriptive"],
            "check_rule_extractors": [
                (r"(?:what\s+is|should\s+be\s+more)\s+descriptive",
                 "Use descriptive names that clearly indicate purpose"),
                (r"(?:common\s+naming|naming\s+convention|naming\s+for\s+this)",
                 "Follow team naming conventions for consistency"),
                (r"(?:magic\s+number|hardcoded).*(?:introduce.*constant|define\s+as\s+constant)",
                 "Replace magic numbers with named constants in companion object"),
            ]
        },
        
        "Coroutines & Flow": {
            "keywords": ["coroutine", "flow", "suspend", "launch"],
            "check_rule_extractors": [
                (r"(?:use|migrate\s+to|prefer)\s+coroutine.*instead\s+of\s+rxjava",
                 "Prefer Coroutines over RxJava for new code (RxJava is deprecated)"),
                (r"(?:flow|return\s+(?:a\s+)?flow).*(?:observe|collect)",
                 "Use Flow for reactive streams in coroutine-based code"),
                (r"(?:viewmodelscope|lifecyclescope)",
                 "Use ViewModelScope/LifecycleScope for coroutines"),
            ]
        },
    }
    
    # Extract check rules
    check_rules = defaultdict(lambda: defaultdict(list))
    
    for comment in comments:
        body = comment.get('body', '')
        pr_num = comment.get('pr_number', 0)
        author = comment.get('author', '')
        
        for category, config in check_rule_patterns.items():
            if any(keyword in body.lower() for keyword in config['keywords']):
                for pattern, check_rule in config['check_rule_extractors']:
                    if re.search(pattern, body, re.IGNORECASE):
                        check_rules[category][check_rule].append({
                            'pr': pr_num,
                            'author': author,
                            'snippet': body[:150]
                        })
                        break
    
    return check_rules

def generate_markdown(username, check_rules, total_comments):
    """Generate markdown checklist."""
    
    md = f"""# Android Pre-Commit Checklist
**Engineer:** {username} | **Based on:** {total_comments} code review comments

---

## Purpose

Actionable checklist based on real code review feedback from real code reviews.  
Apply these lessons to prevent common review feedback.

---

## How to Use

Before committing, review categories relevant to your changes:

- **Writing Tests?** → Check "Testing Principles"
- **Using Experiments?** → Check "Experiment Best Practices"  
- **RxJava Code?** → Check "RxJava & Reactive Patterns"
- **Kotlin Features?** → Check "Kotlin Idioms"
- **New UI?** → Check "UI/UX Best Practices"

---

"""
    
    sorted_categories = sorted(check_rules.items(), key=lambda x: len(x[1]), reverse=True)
    
    for category, check_rule_items in sorted_categories:
        if len(check_rule_items) < 2:
            continue
            
        md += f"## {category}\n\n"
        md += f"**{len(check_rule_items)} check rules** • {sum(len(exs) for exs in check_rule_items.values())} occurrences\n\n"
        
        sorted_items = sorted(check_rule_items.items(), key=lambda x: len(x[1]), reverse=True)
        
        for check_rule, examples in sorted_items:
            count = len(examples)
            unique_authors = list(set(ex['author'] for ex in examples[:5]))
            
            md += f"### ☑️ {check_rule}\n\n"
            md += f"**Seen {count}x** from: {', '.join(unique_authors[:3])}\n\n"
            
            if examples[0]['snippet']:
                md += f"_Example: \"{examples[0]['snippet']}...\"_\n\n"
            
        md += "---\n\n"
    
    return md

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 generate_checklist.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    
    # Load cleaned comments
    data_file = Path(f"data/{username}/cleaned_comments.json")
    if not data_file.exists():
        print(f"❌ Error: {data_file} not found")
        print("   Run the toolkit first to generate comment data")
        sys.exit(1)
    
    with open(data_file, 'r') as f:
        comments = json.load(f)
    
    print(f"🔍 Analyzing {len(comments)} comments for {username}...")
    
    # Extract check rules
    check_rules = extract_check_rules_from_comments(comments)
    
    # Generate markdown
    markdown = generate_markdown(username, check_rules, len(comments))
    
    # Save to output directory
    output_file = Path(f"output/{username}_precommit_checklist.md")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(markdown, encoding='utf-8')
    
    # Also save principles as JSON
    json_file = Path(f"data/{username}/extracted_check_rules.json")
    with open(json_file, 'w') as f:
        json.dump({cat: {ess: [{'pr': ex['pr'], 'author': ex['author']} 
                                for ex in exs] 
                        for ess, exs in items.items()} 
                  for cat, items in check_rules.items()}, f, indent=2)
    
    # Summary
    total_check_rules = sum(len(items) for items in check_rules.values())
    total_occurrences = sum(len(exs) for cat_items in check_rules.values() 
                           for exs in cat_items.values())
    
    print(f"\n✅ Generated: {output_file}")
    print(f"   📊 {len(check_rules)} categories")
    print(f"   📋 {total_check_rules} check rules")
    print(f"   📝 {total_occurrences} total occurrences")
    print()
    print("📝 Top categories:")
    for cat, items in sorted(check_rules.items(), key=lambda x: len(x[1]), reverse=True)[:5]:
        print(f"   • {cat}: {len(items)} check rules")

if __name__ == "__main__":
    main()
