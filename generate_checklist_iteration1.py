#!/usr/bin/env python3
"""
Generate Pre-Commit Checklist - Iteration 1
Extracts 458 individual pieces of advice from code review comments.
"""
import json
from pathlib import Path

def main():
    username = "pavanduo"
    
    print("="*100)
    print("📋 GENERATING PRE-COMMIT CHECKLIST - ITERATION 1")
    print("="*100)
    
    # Load analyzed comments
    analyzed_file = Path(f"data/{username}/analyzed_comments.json")
    if not analyzed_file.exists():
        print(f"❌ File not found: {analyzed_file}")
        return
    
    with open(analyzed_file) as f:
        data = json.load(f)
    
    valid_comments = data.get('valid', [])
    print(f"✅ Loaded {len(valid_comments)} valid comments\n")
    
    # Generate LLM-powered graph-based analyses
    from src.services.graph_based_checklist_generator import GraphBasedChecklistGenerator
    import os
    
    github_token = os.environ.get('GITHUB_TOKEN')
    anthropic_key = os.environ.get('ANTHROPIC_API_KEY')
    
    if not github_token:
        print("⚠️  WARNING: GITHUB_TOKEN not found. Will use fallback to code from comments only.")
    
    if not anthropic_key:
        print("❌ ERROR: ANTHROPIC_API_KEY not found!")
        print("   Set ANTHROPIC_API_KEY environment variable to use LLM-powered analysis.")
        return
    
    print("🤖 Using Claude AI for semantic code analysis...")
    generator = GraphBasedChecklistGenerator(
        github_token=github_token,
        anthropic_api_key=anthropic_key
    )
    checklist_items = generator.generate_checklist(valid_comments)
    
    print(f"\n✅ Generated {len(checklist_items)} high-quality checklist items")
    
    # Write to file
    from collections import defaultdict
    
    output_file = Path(f"output/{username}/checklist_iteration1.txt")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Group by category
    by_category = defaultdict(list)
    for item in checklist_items:
        by_category[item.category].append(item)
    
    # Sort categories by count
    sorted_categories = sorted(by_category.items(), key=lambda x: -len(x[1]))
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*100 + "\n")
        f.write(f"PRE-COMMIT CHECKLIST - ITERATION 1 (CODE-AWARE)\n")
        f.write(f"Total Advice Items: {len(checklist_items)}\n")
        f.write(f"Categories: {len(by_category)}\n")
        f.write("="*100 + "\n\n")
        
        item_num = 1
        for category, items in sorted_categories:
            f.write(f"\n{'='*100}\n")
            f.write(f"📌 {category.upper()} ({len(items)} items)\n")
            f.write(f"{'='*100}\n\n")
            
            for item in items:
                # Show component type
                component_icon = "🌳" if item.component_type == "FOREST" else "→"
                component_label = f"[{item.component_type}]" if item.component_type == "FOREST" else ""
                
                f.write(f"{item_num}. {component_icon} ✅ {item.advice} {component_label}\n\n")
                f.write(f"   WHAT:  {item.what}\n")
                f.write(f"   WHY:   {item.why}\n")
                f.write(f"   HOW:   {item.how}\n\n")
                
                if item.code_example:
                    f.write(f"   CODE EXAMPLE:\n")
                    for line in item.code_example.split('\n')[:15]:  # Limit to 15 lines
                        f.write(f"   {line}\n")
                    if len(item.code_example.split('\n')) > 15:
                        f.write(f"   ... (truncated)\n")
                    f.write(f"\n")
                
                f.write(f"   PR #{item.pr_numbers[0]}\n")
                if item.component_type == "FOREST":
                    f.write(f"   Discussion: {item.occurrences} comment(s) from {item.reviewer_count} reviewer(s)\n")
                else:
                    f.write(f"   Occurrences: {item.occurrences} comment(s)\n")
                f.write(f"   Confidence: {item.confidence}\n")
                f.write(f"\n{'-'*100}\n\n")
                item_num += 1
        
        f.write(f"\n{'='*100}\n")
        f.write(f"END OF CHECKLIST - {len(checklist_items)} items\n")
        f.write(f"{'='*100}\n")
    
    print(f"💾 Saved to: {output_file}")
    print("="*100)
    
    # Show summary
    print(f"\n📊 SUMMARY:")
    print(f"   Total items: {len(checklist_items)}")
    print(f"   Categories: {len(by_category)}")
    print(f"\n   Top categories:")
    for i, (category, items) in enumerate(sorted_categories, 1):
        print(f"      {i}. {category}: {len(items)} items")
    
    # Show confidence distribution
    confidence_dist = defaultdict(int)
    for item in checklist_items:
        confidence_dist[item.confidence] += 1
    
    print(f"\n   Confidence distribution:")
    for conf in ['HIGH', 'MEDIUM', 'LOW']:
        count = confidence_dist[conf]
        pct = count / len(checklist_items) * 100 if checklist_items else 0
        print(f"      {conf}: {count} ({pct:.1f}%)")

if __name__ == "__main__":
    main()
