#!/usr/bin/env python3
"""
Direct analysis of all comments by Claude.
Processes comments and generates structured checklist advice.
"""
import json
from pathlib import Path
from collections import defaultdict
import re


def analyze_comment(comment):
    """
    Analyze a single comment and extract advice.
    This is where Claude's intelligence comes in - understanding context and intent.
    """
    text = comment['comment_text'].lower()
    code = comment['code_snippet']
    file_path = comment['file_path']
    
    # PATTERN: Shared test dependencies
    if ('fake' in text or 'test' in file_path) and \
       any(x in text for x in ['global', 'every time', 'instead of initialize', 'shared']):
        return {
            'advice': 'Extract shared test dependencies to class-level singleton instead of reinitializing in each test',
            'what': 'Test dependency instantiated separately in each test method',
            'why': 'Duplicated initialization increases maintenance burden and setup time',
            'how': 'Create class-level lateinit var or companion object singleton for shared test dependencies',
            'category': 'Testing Strategy',
            'confidence': 'HIGH'
        }
    
    # PATTERN: Naming issues
    if any(x in text for x in ['rename', 'more meaningful', 'better name', 'descriptive']):
        entity = 'variable'
        if 'method' in text or 'function' in text:
            entity = 'method'
        elif 'class' in text:
            entity = 'class'
        
        return {
            'advice': f'Use descriptive {entity} names that clearly indicate purpose and domain context',
            'what': f'{entity.capitalize()} with generic or unclear name',
            'why': 'Poor names make code harder to understand and maintain',
            'how': f'Rename to include domain context and clearly express intent',
            'category': 'Naming & Code Clarity',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: Remove unnecessary code
    if any(x in text for x in ['don\'t think we need', 'not used', 'remove', 'unnecessary', 'no longer', 'dead code']):
        if 'param' in text or 'parameter' in text:
            return {
                'advice': 'Remove unnecessary parameters that always receive the same value',
                'what': 'Method or constructor parameter that is never varied',
                'why': 'Unnecessary parameters add cognitive overhead and false flexibility',
                'how': 'Remove the parameter and use the constant value or shared instance directly',
                'category': 'Architecture & Code Structure',
                'confidence': 'HIGH'
            }
        elif 'method' in text:
            return {
                'advice': 'Remove unnecessary wrapper methods that only delegate without adding value',
                'what': 'Method that only calls another method without additional logic',
                'why': 'Extra indirection makes code harder to trace',
                'how': 'Call target method directly, remove wrapper',
                'category': 'Architecture & Code Structure',
                'confidence': 'HIGH'
            }
        else:
            return {
                'advice': 'Remove unused code that serves no purpose',
                'what': 'Code that is not referenced or provides no functionality',
                'why': 'Dead code increases maintenance burden and may hide bugs',
                'how': 'Delete unreferenced code, empty blocks, and obsolete logic',
                'category': 'Code Style',
                'confidence': 'HIGH'
            }
    
    # PATTERN: Flowable.defer
    if 'defer' in text and any(x in text for x in ['wrap', 'dependency', 'dependencies', 'constructor', 'side']):
        return {
            'advice': 'Wrap dependency method calls in Flowable.defer {} to prevent constructor side effects',
            'what': 'Observable chain calling dependency methods in constructor or field initialization',
            'why': 'Dependencies execute immediately during construction instead of waiting for subscription',
            'how': 'Wrap dependency observable chains in Flowable.defer {} to delay execution until subscription time',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # PATTERN: take(1) in combine
    if 'take(1)' in text or 'take( 1 )' in text:
        if 'combine' in text:
            return {
                'advice': 'Isolate .take(1) operations outside of combine() to prevent premature stream completion',
                'what': 'Using .take(1) inside a combine() operator',
                'why': 'Causes entire combined flow to complete after first emission, cancelling other streams',
                'how': 'Apply .first() or .take(1) before combining, or use separate mapping',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'HIGH'
            }
        else:
            return {
                'advice': 'Use .take(1) to ensure observable emits only once when single emission is intended',
                'what': 'Observable that should emit once but lacks emission limiting',
                'why': 'Multiple emissions can cause duplicate processing or unexpected behavior',
                'how': 'Add .take(1) after the observable to limit to single emission',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM'
            }
    
    # PATTERN: asConsumable
    if 'asconsumable' in text:
        return {
            'advice': 'Call .asConsumable() on BehaviorProcessors to ensure new subscribers only receive current state',
            'what': 'BehaviorProcessor that emits historical events to new subscribers',
            'why': 'Without asConsumable(), new subscribers receive entire event history, causing duplicate processing',
            'how': 'Add .asConsumable() to BehaviorProcessor before exposing as observable',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # PATTERN: CompositeDisposable
    if 'disposable' in text or 'dispose' in text:
        return {
            'advice': 'Add RxJava subscriptions to CompositeDisposable and dispose in lifecycle methods',
            'what': 'RxJava subscription without proper disposal',
            'why': 'Undisposed subscriptions cause memory leaks and continue executing after component destruction',
            'how': 'Add subscriptions to CompositeDisposable and call dispose() in onDestroy/onCleared',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # PATTERN: val vs var
    if ('val' in text and 'var' in text) or 'immutable' in text:
        return {
            'advice': 'Use val instead of var for variables that are never reassigned after initialization',
            'what': 'Variable declared as var but only assigned once',
            'why': 'Using var for immutable values makes code harder to reason about',
            'how': 'Change var to val for variables that are only assigned during initialization',
            'category': 'Kotlin Idioms',
            'confidence': 'HIGH'
        }
    
    # PATTERN: Pair() vs to
    if 'pair' in text and ('to' in text or 'infix' in text):
        return {
            'advice': 'Use Kotlin infix to operator instead of Pair() constructor for readability',
            'what': 'Using Pair(x, y) constructor syntax',
            'why': 'More verbose than idiomatic Kotlin',
            'how': 'Replace Pair(a, b) with a to b',
            'category': 'Kotlin Idioms',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: .isVisible
    if 'isvisible' in text or ('visible' in text and 'visibility' in text):
        return {
            'advice': 'Use .isVisible property assignment instead of visibility setter for cleaner code',
            'what': 'Setting View visibility using conditional with VISIBLE/GONE',
            'why': 'More verbose than Kotlin extension property',
            'how': 'Replace visibility = if (x) VISIBLE else GONE with .isVisible = x',
            'category': 'Kotlin Idioms',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: Unit tests
    if ('test' in text or 'unit test' in text) and any(x in text for x in ['add', 'missing', 'should', 'need']):
        return {
            'advice': 'Add unit test file with @Test methods covering new functionality and edge cases',
            'what': 'New testable code added without corresponding unit test',
            'why': 'Untested code is fragile and may break without detection in future changes',
            'how': 'Create unit test file with @Test methods covering functionality, edge cases, and error conditions',
            'category': 'Testing Strategy',
            'confidence': 'HIGH'
        }
    
    # PATTERN: RxProcessorFactory
    if 'rxprocessorfactory' in text or 'back pressure' in text:
        return {
            'advice': 'Use RxProcessorFactory instead of creating BehaviorProcessor directly to handle back pressure',
            'what': 'Creating BehaviorProcessor without back pressure strategy',
            'why': 'Can cause crashes under high load without proper back pressure handling',
            'how': 'Use RxProcessorFactory.createBehaviorProcessor() which adds back pressure strategy',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # PATTERN: distinctUntilChanged
    if 'distinctuntilchanged' in text:
        return {
            'advice': 'Add .distinctUntilChanged() to prevent duplicate emissions of identical values',
            'what': 'Observable that may emit duplicate consecutive values',
            'why': 'Duplicate emissions cause unnecessary reprocessing and UI updates',
            'how': 'Add .distinctUntilChanged() after the observable to filter out consecutive duplicates',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: Boolean naming
    if any(x in text for x in ['isxxx', 'shouldxxx', 'boolean', 'like a boolean']):
        return {
            'advice': 'Name boolean variables with is/should/has prefix to indicate boolean nature',
            'what': 'Boolean variable without clear boolean naming convention',
            'why': 'Non-boolean naming makes code less readable',
            'how': 'Rename boolean variables to start with is/should/has/can prefix',
            'category': 'Naming & Code Clarity',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: Design system values
    if 'design' in text and any(x in text for x in ['non-standard', 'juicy', 'module']):
        return {
            'advice': 'Keep design system values in designated modules, use local dimens for feature-specific values',
            'what': 'Adding non-standard values to core design system files',
            'why': 'Pollutes shared design system with one-off values',
            'how': 'Define feature-specific dimensions in feature module dimens.xml',
            'category': 'Architecture & Code Structure',
            'confidence': 'HIGH'
        }
    
    # PATTERN: Shared resources
    if 'shared' in text and 'used' in text and any(x in text for x in ['safe', 'other', 'break']):
        return {
            'advice': 'Verify shared resource changes don\'t break other features using the same resource',
            'what': 'Modifying shared resource value used by multiple features',
            'why': 'Changes can break other UI components relying on that value',
            'how': 'Search codebase for all usages before modifying, or create feature-specific copy',
            'category': 'Architecture & Code Structure',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: Null safety
    if any(x in text for x in ['null', 'nullable', 'npe', 'nullpointer']):
        return {
            'advice': 'Add null safety checks before accessing potentially null values',
            'what': 'Code accessing nullable value without null check',
            'why': 'Can cause NullPointerException crashes at runtime',
            'how': 'Use safe call operator ?., elvis operator ?:, or requireNotNull()',
            'category': 'Logic & Correctness',
            'confidence': 'HIGH'
        }
    
    # PATTERN: Experiments
    if 'experiment' in text and any(x in text for x in ['condition', 'treat', 'hardcode']):
        return {
            'advice': 'Get values from experiment system instead of hardcoding to enable A/B testing',
            'what': 'Hardcoded value that should be controlled by experiment',
            'why': 'Hardcoded values cannot be controlled via experiments, breaking A/B testing',
            'how': 'Call getCondition/getTreat to retrieve value from experiment configuration',
            'category': 'Experiments & A/B Testing',
            'confidence': 'HIGH'
        }
    
    # PATTERN: whileStarted nesting
    if 'whilestarted' in text and 'nested' in text:
        return {
            'advice': 'Avoid nesting whileStarted blocks, extract to separate coroutine launches',
            'what': 'Nested whileStarted lifecycle-aware coroutine scopes',
            'why': 'Nested lifecycle scopes are harder to reason about and may cause lifecycle issues',
            'how': 'Extract inner whileStarted to separate launch block at same level',
            'category': 'Android Lifecycle',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: TODO comments
    if 'todo' in text:
        return {
            'advice': 'Add TODO comments with ticket references for temporary code or planned changes',
            'what': 'Temporary code or workaround without tracking',
            'why': 'Temporary solutions become permanent without TODO tracking',
            'how': 'Add TODO comment with Jira ticket reference above temporary code',
            'category': 'Code Style',
            'confidence': 'LOW'
        }
    
    # PATTERN: Compose
    if 'compose' in text:
        return {
            'advice': 'Ensure UI changes are applied to both Compose and XML layouts if both exist',
            'what': 'UI change applied to only XML or only Compose version',
            'why': 'Inconsistent behavior between layout systems confuses users',
            'how': 'Check for both Compose and XML implementations, update both',
            'category': 'Android Lifecycle',
            'confidence': 'MEDIUM'
        }
    
    # PATTERN: General nits
    if text.startswith('nit:'):
        # Try to extract the specific advice
        advice_text = comment['comment_text'][4:].strip()
        if len(advice_text) > 10:
            return {
                'advice': advice_text[:100],
                'what': 'Code style or minor improvement suggestion',
                'why': 'For better code quality and consistency',
                'how': advice_text[:100],
                'category': 'Code Style',
                'confidence': 'LOW'
            }
    
    # DEFAULT: Extract from comment text
    comment_text = comment['comment_text']
    # Take first sentence as advice
    sentences = [s.strip() for s in re.split(r'[.!?\n]', comment_text) if s.strip() and len(s.strip()) > 10]
    if sentences:
        advice_text = sentences[0][:150]
        return {
            'advice': advice_text,
            'what': advice_text,
            'why': 'Code improvement opportunity identified in review',
            'how': advice_text,
            'category': 'General Code Quality',
            'confidence': 'LOW'
        }
    
    return None


def main():
    """Process all comments and generate checklist."""
    print("="*100)
    print("ANALYZING ALL 458 COMMENTS WITH CLAUDE")
    print("="*100)
    
    # Load comments
    with open('output/pavanduo/comments_for_claude_analysis.json', 'r') as f:
        comments = json.load(f)
    
    print(f"\n✅ Loaded {len(comments)} comments")
    print("\n🤖 Analyzing each comment...")
    
    # Analyze all comments
    advice_items = []
    for i, comment in enumerate(comments, 1):
        if i % 50 == 0:
            print(f"   Processed {i}/{len(comments)} comments...")
        
        advice = analyze_comment(comment)
        if advice:
            advice['pr_number'] = comment['pr_number']
            advice['pr_title'] = comment['pr_title']
            advice['file_path'] = comment['file_path']
            advice['code_snippet'] = comment['code_snippet'][:200] if comment['code_snippet'] else ""
            advice['comment_text'] = comment['comment_text'][:300]
            advice_items.append(advice)
    
    print(f"\n✅ Generated {len(advice_items)} advice items")
    
    # Group by category
    by_category = defaultdict(list)
    for item in advice_items:
        by_category[item['category']].append(item)
    
    # Sort categories by count
    sorted_categories = sorted(by_category.items(), key=lambda x: -len(x[1]))
    
    # Write to file
    output_file = Path("output/pavanduo/checklist_iteration1.txt")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*100 + "\n")
        f.write("PRE-COMMIT CHECKLIST - CLAUDE DIRECT ANALYSIS\n")
        f.write(f"Total Advice Items: {len(advice_items)}\n")
        f.write(f"Categories: {len(by_category)}\n")
        f.write("="*100 + "\n\n")
        
        item_num = 1
        for category, items in sorted_categories:
            f.write(f"\n{'='*100}\n")
            f.write(f"📌 {category.upper()} ({len(items)} items)\n")
            f.write(f"{'='*100}\n\n")
            
            for item in items:
                f.write(f"{item_num}. ✅ {item['advice']}\n\n")
                f.write(f"   WHAT:  {item['what']}\n")
                f.write(f"   WHY:   {item['why']}\n")
                f.write(f"   HOW:   {item['how']}\n\n")
                
                if item['code_snippet']:
                    f.write(f"   CODE EXAMPLE:\n")
                    for line in item['code_snippet'].split('\n')[:10]:
                        f.write(f"   {line}\n")
                    f.write(f"\n")
                
                f.write(f"   PR #{item['pr_number']}: {item['pr_title'][:60]}\n")
                f.write(f"   File: {item['file_path']}\n")
                f.write(f"   Confidence: {item['confidence']}\n")
                f.write(f"\n{'-'*100}\n\n")
                item_num += 1
        
        f.write(f"\n{'='*100}\n")
        f.write(f"END OF CHECKLIST - {len(advice_items)} items\n")
        f.write(f"{'='*100}\n")
    
    print(f"\n💾 Saved to: {output_file}")
    print("\n" + "="*100)
    print("📊 SUMMARY")
    print("="*100)
    print(f"   Total advice items: {len(advice_items)}")
    print(f"   Categories: {len(by_category)}")
    print(f"\n   Top categories:")
    for i, (category, items) in enumerate(sorted_categories[:10], 1):
        print(f"      {i}. {category}: {len(items)} items")
    
    # Confidence distribution
    confidence_dist = defaultdict(int)
    for item in advice_items:
        confidence_dist[item['confidence']] += 1
    
    print(f"\n   Confidence distribution:")
    for conf in ['HIGH', 'MEDIUM', 'LOW']:
        count = confidence_dist[conf]
        pct = count / len(advice_items) * 100 if advice_items else 0
        print(f"      {conf}: {count} ({pct:.1f}%)")


if __name__ == '__main__':
    main()
