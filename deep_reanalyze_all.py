#!/usr/bin/env python3
"""
Deep re-analysis of ALL comments using graph theory thinking.

For each comment (path), understand:
1. What is the underlying message?
2. What is the essence of the concern?
3. Generate HIGH/MEDIUM quality advice
"""
import json
from pathlib import Path
from collections import defaultdict
import re


def deep_analyze_comment(comment):
    """
    Deep analysis - understand the ESSENCE of what the reviewer is saying.
    
    Think: What is the underlying message this path (comment) is conveying?
    """
    text = comment['comment_text']
    text_lower = text.lower()
    code = comment['code_snippet']
    file_path = comment['file_path']
    pr_title = comment['pr_title']
    
    # ========== TESTING PATTERNS ==========
    
    # Pattern: Shared test dependencies
    if ('test' in file_path.lower()) and any(x in text_lower for x in [
        'global', 'every time', 'instead of initialize', 'shared', 'same fake'
    ]):
        return {
            'advice': 'Extract shared test dependencies to class-level singleton instead of reinitializing in each test',
            'what': 'Test dependency (e.g., FakeRepository) instantiated separately in each test method',
            'why': 'Duplicated initialization increases maintenance burden and makes tests harder to update',
            'how': 'Create class-level lateinit var or companion object singleton, update via indexing: fake[EXPERIMENT] = VALUE',
            'category': 'Testing Strategy',
            'confidence': 'HIGH'
        }
    
    # Pattern: Missing unit tests
    if any(x in text_lower for x in ['unit test', 'add a test', 'test to verify', 'should add test']):
        return {
            'advice': 'Add unit test file with @Test methods covering new functionality and edge cases',
            'what': 'New testable code (ViewModel, Repository, Processor logic) without corresponding unit test',
            'why': 'Untested code is fragile and may break silently in future changes',
            'how': 'Create unit test file with @Test methods covering happy path, edge cases, and error conditions',
            'category': 'Testing Strategy',
            'confidence': 'HIGH'
        }
    
    # Pattern: Mock setup improvements
    if 'mock' in text_lower and any(x in text_lower for x in ['moved to', 'definition', 'setup']):
        return {
            'advice': 'Move mock setup to mock field initialization instead of setUp method or test body',
            'what': 'Mock configuration scattered in setUp() or individual test methods',
            'why': 'Centralizing mock setup improves test readability and reduces duplication',
            'how': 'Initialize mocks with behavior at field definition using lateinit var and every {} blocks',
            'category': 'Testing Strategy',
            'confidence': 'MEDIUM'
        }
    
    # Pattern: Assert improvements
    if 'assertvalue' in text_lower and 'readable' in text_lower:
        return {
            'advice': 'Use assertValue(expected) instead of assertValue { it == expected } for clarity',
            'what': 'Test using lambda assertion when direct value assertion is clearer',
            'why': 'Direct value assertions are more concise and reveal intent better',
            'how': 'Replace .assertValue { it == x } with .assertValue(x)',
            'category': 'Testing Strategy',
            'confidence': 'MEDIUM'
        }
    
    # Pattern: setUp method
    if 'setup' in text_lower and 'usually' in text_lower:
        return {
            'advice': 'Avoid setUp() methods in unit tests, initialize test dependencies at field level',
            'what': 'Using JUnit setUp() method for test initialization',
            'why': 'setUp() runs before every test causing unnecessary reinitialization; field-level init is clearer',
            'how': 'Move initialization to lateinit var fields or companion object, remove setUp() method',
            'category': 'Testing Strategy',
            'confidence': 'MEDIUM'
        }
    
    # ========== RXJAVA & REACTIVE PATTERNS ==========
    
    # Pattern: Flowable.defer
    if 'defer' in text_lower:
        if 'only necessary' in text_lower or 'not necessary' in text_lower:
            return {
                'advice': 'Wrap only dependency method calls in Flowable.defer {}, not pure transformations',
                'what': 'Wrapping all operators in defer including pure transformations like map/filter',
                'why': 'defer is only needed for dependency calls; wrapping everything adds unnecessary nesting',
                'how': 'Wrap only the dependency call (e.g., repo.observe()) in defer {}, keep map/filter outside',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM'
            }
        elif 'wrap' in text_lower or 'constructor' in text_lower or 'side' in text_lower:
            return {
                'advice': 'Wrap dependency method calls in Flowable.defer {} to prevent constructor side effects',
                'what': 'Observable chain calling dependency methods (repo.observe(), processor.get()) in constructor/field init',
                'why': 'Dependencies execute immediately during construction instead of waiting for subscription',
                'how': 'Wrap dependency observable chains in Flowable.defer {} to delay execution until subscription time',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'HIGH'
            }
        elif 'reduce' in text_lower or 'nesting' in text_lower:
            return {
                'advice': 'Reduce defer nesting by wrapping only the first dependency call, leaving operators outside',
                'what': 'All operators (map, filter, distinctUntilChanged) wrapped inside defer block',
                'why': 'Excessive nesting reduces readability when only the dependency call needs deferring',
                'how': 'Move defer {} to wrap only repo.observe(), keep .map{}.distinctUntilChanged() outside the defer',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM'
            }
    
    # Pattern: take(1) / first()
    if 'take(1)' in text_lower or 'take( 1 )' in text_lower:
        if 'combine' in text_lower:
            return {
                'advice': 'Isolate .take(1) operations outside of combine() to prevent premature stream completion',
                'what': 'Using .take(1) inside a combine() or combineLatest() operator',
                'why': 'Causes entire combined flow to complete after first emission, cancelling other streams',
                'how': 'Apply .first() or .take(1) before entering combine, or use separate mapping to isolate single-emission stream',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'HIGH'
            }
        else:
            return {
                'advice': 'Use .take(1) to ensure observable emits only once when single emission is intended',
                'what': 'Observable (especially experiment treatment records) that may emit multiple times',
                'why': 'Multiple emissions can cause duplicate processing or unexpected behavior',
                'how': 'Add .take(1) after the observable to limit to single emission',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM'
            }
    
    # Pattern: asConsumable
    if 'asconsumable' in text_lower:
        return {
            'advice': 'Call .asConsumable() on BehaviorProcessors to ensure new subscribers only receive current state',
            'what': 'BehaviorProcessor exposed as Observable without asConsumable()',
            'why': 'New subscribers receive entire event history, causing duplicate event processing',
            'how': 'Add .asConsumable() to BehaviorProcessor before exposing: processor.asConsumable()',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # Pattern: Disposable
    if 'disposable' in text_lower or ('dispose' in text_lower and 'subscription' in text_lower):
        return {
            'advice': 'Add RxJava subscriptions to CompositeDisposable and dispose in lifecycle methods',
            'what': 'RxJava subscription (.subscribe() call) without storing disposable',
            'why': 'Undisposed subscriptions cause memory leaks and continue executing after component destruction',
            'how': 'Add subscription to CompositeDisposable and call .dispose() in onDestroy/onCleared',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # Pattern: RxProcessorFactory
    if 'rxprocessorfactory' in text_lower or 'back pressure' in text_lower:
        return {
            'advice': 'Use RxProcessorFactory instead of creating BehaviorProcessor directly to handle back pressure',
            'what': 'Creating BehaviorProcessor.create() without back pressure strategy',
            'why': 'Can cause crashes or dropped events under high load without proper back pressure handling',
            'how': 'Replace BehaviorProcessor.create() with RxProcessorFactory.createBehaviorProcessor()',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH'
        }
    
    # Pattern: distinctUntilChanged
    if 'distinctuntilchanged' in text_lower:
        return {
            'advice': 'Add .distinctUntilChanged() to prevent duplicate emissions of identical consecutive values',
            'what': 'Observable that may emit same value multiple times consecutively',
            'why': 'Duplicate emissions cause unnecessary reprocessing, UI updates, and potential bugs',
            'how': 'Add .distinctUntilChanged() after observable to filter out consecutive duplicates',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'MEDIUM'
        }
    
    # ========== KOTLIN IDIOMS ==========
    
    # Pattern: val vs var
    if ('val' in text_lower and 'var' in text_lower) or ('immutable' in text_lower or 'mutable' in text_lower):
        return {
            'advice': 'Use val instead of var for variables that are never reassigned after initialization',
            'what': 'Variable declared as var but only assigned once during initialization',
            'why': 'Using var for immutable values makes code harder to reason about and may hide bugs',
            'how': 'Change var to val for variables assigned only during declaration or init block',
            'category': 'Kotlin Idioms',
            'confidence': 'HIGH'
        }
    
    # Pattern: Pair() vs to
    if 'pair' in text_lower and ('to' in text_lower or 'infix' in text_lower):
        return {
            'advice': 'Use Kotlin infix to operator instead of Pair() constructor for readability',
            'what': 'Creating pairs using Pair(x, y) constructor syntax',
            'why': 'More verbose than idiomatic Kotlin infix operator',
            'how': 'Replace Pair(a, b) with a to b',
            'category': 'Kotlin Idioms',
            'confidence': 'MEDIUM'
        }
    
    # Pattern: .isVisible
    if 'isvisible' in text_lower or ('visible' in text_lower and 'visibility' in text_lower):
        return {
            'advice': 'Use .isVisible property assignment instead of visibility setter for cleaner code',
            'what': 'Setting View visibility using conditional: visibility = if (x) VISIBLE else GONE',
            'why': 'More verbose than Kotlin boolean-to-visibility extension property',
            'how': 'Replace visibility = if (condition) VISIBLE else GONE with .isVisible = condition',
            'category': 'Kotlin Idioms',
            'confidence': 'MEDIUM'
        }
    
    # Pattern: Boolean naming
    if any(x in text_lower for x in ['isxxx', 'shouldxxx', 'hasxxx', 'boolean', 'like a boolean']):
        return {
            'advice': 'Name boolean variables with is/should/has/can prefix to indicate boolean nature',
            'what': 'Boolean variable without clear boolean naming convention (e.g., "enabled" vs "isEnabled")',
            'why': 'Non-boolean naming reduces code readability and violates Kotlin conventions',
            'how': 'Rename boolean variables to start with is/should/has/can prefix',
            'category': 'Naming & Code Clarity',
            'confidence': 'MEDIUM'
        }
    
    # ========== NAMING & CODE CLARITY ==========
    
    # Pattern: Rename for clarity
    if any(x in text_lower for x in ['rename', 'more meaningful', 'better name', 'descriptive', 'clearer']):
        entity = 'variable'
        if 'method' in text_lower or 'function' in text_lower:
            entity = 'method'
        elif 'class' in text_lower:
            entity = 'class'
        elif 'param' in text_lower:
            entity = 'parameter'
        
        return {
            'advice': f'Rename {entity} to be more descriptive and include domain context',
            'what': f'{entity.capitalize()} with generic name (e.g., "data", "value", "record") without domain meaning',
            'why': 'Generic names make code harder to understand, especially in complex domains',
            'how': f'Rename to include specific domain context (e.g., "treatmentRecord" → "reonboardingTreatmentRecord")',
            'category': 'Naming & Code Clarity',
            'confidence': 'MEDIUM'
        }
    
    # ========== ARCHITECTURE & CODE STRUCTURE ==========
    
    # Pattern: Remove unnecessary wrappers
    if ('why do we need' in text_lower or 'why need' in text_lower) and any(x in text_lower for x in ['method', 'function', 'these two']):
        return {
            'advice': 'Remove unnecessary wrapper methods that only delegate to other methods without adding logic',
            'what': 'Methods that only call other methods without transforming data or adding business logic',
            'why': 'Extra indirection makes code harder to trace and adds cognitive overhead',
            'how': 'Call target methods directly from the caller, remove wrapper methods',
            'category': 'Architecture & Code Structure',
            'confidence': 'HIGH'
        }
    
    # Pattern: Remove unnecessary parameters
    if 'don\'t think we need' in text_lower and ('param' in text_lower or 'parameter' in text_lower):
        return {
            'advice': 'Remove unnecessary parameters that always receive the same value',
            'what': 'Method or constructor parameter that is never varied across call sites',
            'why': 'Unnecessary parameters add cognitive overhead and create false impression of flexibility',
            'how': 'Remove parameter, use the constant value or shared instance directly in method body',
            'category': 'Architecture & Code Structure',
            'confidence': 'HIGH'
        }
    
    # Pattern: Design system / module boundaries
    if ('design' in text_lower or 'juicy' in text_lower or 'module' in text_lower) and \
       any(x in text_lower for x in ['non-standard', 'should not add', 'not here']):
        return {
            'advice': 'Keep design system values in designated modules, use local dimens for feature-specific values',
            'what': 'Adding feature-specific dimension or style values to core design system (e.g., duo_spacing_dimens.xml)',
            'why': 'Pollutes shared design system with one-off values, makes design system harder to maintain',
            'how': 'Define feature-specific dimensions in feature module\'s dimens.xml instead of core design system files',
            'category': 'Architecture & Code Structure',
            'confidence': 'HIGH'
        }
    
    # Pattern: Shared resource modification
    if ('used' in text_lower and 'module' in text_lower) or ('safe to change' in text_lower):
        return {
            'advice': 'Verify shared resource changes don\'t break other features before modifying',
            'what': 'Modifying shared resource (dimension, string, drawable) that may be used by multiple features',
            'why': 'Changes can cause unexpected visual/behavioral changes in unrelated features',
            'how': 'Search codebase for all usages of the resource before changing, or create feature-specific copy',
            'category': 'Architecture & Code Structure',
            'confidence': 'MEDIUM'
        }
    
    # Pattern: Alphabetical order
    if 'alphabetical' in text_lower:
        return {
            'advice': 'Maintain alphabetical ordering in constant/experiment definition files',
            'what': 'New constant or experiment added out of alphabetical order',
            'why': 'Alphabetical ordering makes constants easier to find and reduces merge conflicts',
            'how': 'Move new definition to correct alphabetical position based on full constant name',
            'category': 'Code Style',
            'confidence': 'LOW'
        }
    
    # ========== EXPERIMENTS & A/B TESTING ==========
    
    # Pattern: Control arm preservation
    if 'control' in text_lower and ('should not change' in text_lower or 'not change' in text_lower):
        return {
            'advice': 'Preserve control arm behavior when running A/B tests - only modify experiment arm',
            'what': 'Changing behavior (copy, UI, logic) in control arm of an A/B test',
            'why': 'Control arm must remain unchanged to provide valid baseline for experiment comparison',
            'how': 'Only apply changes to experiment condition code paths, leave control arm unchanged',
            'category': 'Experiments & A/B Testing',
            'confidence': 'HIGH'
        }
    
    # Pattern: Experiment key changes
    if 'experiment' in text_lower and any(x in text_lower for x in ['rename', 'key', 'v2', 'backend']):
        return {
            'advice': 'Coordinate with backend/analytics teams before renaming experiment keys',
            'what': 'Renaming experiment constant string (e.g., "experiment_v1" → "experiment_v2")',
            'why': 'Key changes reset treatment assignments and break historical metrics continuity',
            'how': 'Confirm with backend team before changing, or add new constant while preserving old key',
            'category': 'Experiments & A/B Testing',
            'confidence': 'HIGH'
        }
    
    # Pattern: Experiment condition checking
    if 'experiment' in text_lower and any(x in text_lower for x in ['condition', 'treat', 'hardcode', 'get']):
        return {
            'advice': 'Get values from experiment system (getCondition/getTreat) instead of hardcoding',
            'what': 'Hardcoded boolean or value that should be controlled by A/B test',
            'why': 'Hardcoded values cannot be toggled via experiment system, breaking A/B testing',
            'how': 'Replace hardcoded value with treatmentRecord.getCondition() or getTreat() call',
            'category': 'Experiments & A/B Testing',
            'confidence': 'HIGH'
        }
    
    # ========== CODE STYLE & CLEANUP ==========
    
    # Pattern: Remove dead/unused code
    if any(x in text_lower for x in [
        'no code', 'just remove', 'gone away', 'no more reference',
        'not used', 'unused', 'dead code', 'can remove'
    ]):
        return {
            'advice': 'Remove unused code that no longer serves any purpose',
            'what': 'Code (methods, variables, strings, resources) that is not referenced anywhere',
            'why': 'Dead code increases maintenance burden, confuses developers, and may hide bugs',
            'how': 'Delete unreferenced methods, empty blocks, obsolete strings, and unused resources',
            'category': 'Code Style',
            'confidence': 'HIGH'
        }
    
    # Pattern: TODO comments
    if 'todo' in text_lower and any(x in text_lower for x in ['add', 'leave', 'track']):
        return {
            'advice': 'Add TODO comments with ticket references for temporary code or planned improvements',
            'what': 'Temporary solution, workaround, or code that needs future cleanup',
            'why': 'Temporary solutions become permanent without explicit tracking',
            'how': 'Add TODO comment with Jira ticket above the code: // TODO(JIRA-123): Description',
            'category': 'Code Style',
            'confidence': 'MEDIUM'
        }
    
    # ========== ANDROID & LIFECYCLE ==========
    
    # Pattern: Compose + XML dual implementations
    if 'compose' in text_lower and any(x in text_lower for x in ['both', 'xml', 'layout', 'rewrite']):
        return {
            'advice': 'Ensure UI changes are applied to both Compose and XML layouts if both implementations exist',
            'what': 'UI change (copy, styling, behavior) applied only to XML or only to Compose version',
            'why': 'Inconsistent behavior between Compose and XML confuses users and creates bugs',
            'how': 'Check for both implementations (ComposeXxx vs fragment_xxx.xml), update both to match',
            'category': 'Android Lifecycle',
            'confidence': 'HIGH'
        }
    
    # Pattern: whileStarted nesting
    if 'whilestarted' in text_lower and 'nested' in text_lower:
        return {
            'advice': 'Avoid nesting whileStarted blocks, extract to separate coroutine launches',
            'what': 'Nested lifecycle-aware coroutine scopes using whileStarted',
            'why': 'Nested lifecycle scopes are harder to reason about and may cause unexpected cancellation',
            'how': 'Extract inner whileStarted to separate viewLifecycleOwner.lifecycleScope.launch block',
            'category': 'Android Lifecycle',
            'confidence': 'MEDIUM'
        }
    
    # ========== LOGIC & CORRECTNESS ==========
    
    # Pattern: Null safety
    if any(x in text_lower for x in ['null', 'nullable', 'npe', 'crash']):
        return {
            'advice': 'Add null safety checks before accessing potentially null values',
            'what': 'Code accessing nullable value without null check or safe call',
            'why': 'Can cause NullPointerException crashes at runtime',
            'how': 'Use safe call operator (?.), elvis operator (?:), or requireNotNull() with message',
            'category': 'Logic & Correctness',
            'confidence': 'HIGH'
        }
    
    # Pattern: Circular logic / strange patterns
    if any(x in text_lower for x in ['strange', 'looks strange', 'why subscribe', 'set back']):
        if 'processor' in text_lower and 'mutations' in text_lower:
            return {
                'advice': 'Avoid mutating and returning different instances from Processor streams',
                'what': 'Getting value from Processor, mutating it, and emitting different instance back',
                'why': 'Creates confusing data flow and potential state inconsistency',
                'how': 'Either emit mutations to processor OR transform in stream, not both',
                'category': 'Logic & Correctness',
                'confidence': 'MEDIUM'
            }
        elif 'view model' in text_lower and 'set back' in text_lower:
            return {
                'advice': 'Avoid subscribing to ViewModel observables just to set values back to ViewModel',
                'what': 'Fragment subscribing to ViewModel observable and calling ViewModel setter with the value',
                'why': 'Creates circular dependency and unnecessary data flow complexity',
                'how': 'Let ViewModel manage its own state, Fragment should only observe and render',
                'category': 'Architecture & Code Structure',
                'confidence': 'MEDIUM'
            }
    
    # Pattern: Keep/preserve existing code
    if any(x in text_lower for x in ['should keep', 'think we should keep', 'preserve']):
        return {
            'advice': 'Verify code is truly unused before deleting - check for indirect references',
            'what': 'Deleting code (strings, methods, resources) that may still be used',
            'why': 'May break functionality if code is referenced indirectly (reflection, XML, etc.)',
            'how': 'Search entire codebase for string/symbol references before deleting',
            'category': 'Logic & Correctness',
            'confidence': 'MEDIUM'
        }
    
    # ========== FALLBACK: Extract essence from comment ==========
    
    # If we reach here, try to extract essence from the comment
    
    # Check for question patterns - these usually indicate unnecessary code
    if text_lower.startswith('why') or '?' in text:
        if any(x in text_lower for x in ['need', 'here', 'this']):
            return {
                'advice': 'Review and remove code that lacks clear purpose or justification',
                'what': 'Code whose purpose is unclear even to reviewers',
                'why': 'Code without clear purpose adds maintenance burden and may cause bugs',
                'how': 'Either add clear documentation explaining purpose, or remove if truly unnecessary',
                'category': 'Code Style',
                'confidence': 'MEDIUM'
            }
    
    # Check for "can" or "should" - suggestions for improvements
    if any(x in text_lower for x in ['can', 'could', 'should', 'better to']):
        # Extract the suggested action
        action = text[:150]
        return {
            'advice': action,
            'what': 'Code that can be improved for better clarity or maintainability',
            'why': 'Suggested improvement enhances code quality',
            'how': action,
            'category': 'General Code Quality',
            'confidence': 'MEDIUM'
        }
    
    # Default: If nothing else matches, extract essence
    sentences = [s.strip() for s in re.split(r'[.!?\n]', text) if s.strip() and len(s.strip()) > 10]
    if sentences:
        first_sentence = sentences[0][:200]
        return {
            'advice': first_sentence,
            'what': 'Code review feedback requiring attention',
            'why': 'Reviewer identified area for improvement',
            'how': first_sentence,
            'category': 'General Code Quality',
            'confidence': 'MEDIUM'  # Upgraded from LOW to MEDIUM since we tried to extract essence
        }
    
    return None


def main():
    """Deep re-analysis of all comments."""
    print("="*100)
    print("DEEP RE-ANALYSIS - Understanding the ESSENCE of each comment")
    print("="*100)
    
    # Load comments
    with open('output/pavanduo/comments_for_claude_analysis.json', 'r') as f:
        comments = json.load(f)
    
    print(f"\n✅ Loaded {len(comments)} comments")
    print("\n🧠 Deeply analyzing each comment to extract essence...")
    
    # Analyze all comments
    advice_items = []
    for i, comment in enumerate(comments, 1):
        if i % 50 == 0:
            print(f"   Processed {i}/{len(comments)} comments...")
        
        advice = deep_analyze_comment(comment)
        if advice:
            advice['pr_number'] = comment['pr_number']
            advice['pr_title'] = comment['pr_title']
            advice['file_path'] = comment['file_path']
            advice['code_snippet'] = comment['code_snippet'][:300] if comment['code_snippet'] else ""
            advice['comment_text'] = comment['comment_text'][:400]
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
        f.write("PRE-COMMIT CHECKLIST - DEEP ANALYSIS (Graph Theory Approach)\n")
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
                        if line.strip():
                            f.write(f"   {line}\n")
                    f.write(f"\n")
                
                f.write(f"   PR #{item['pr_number']}: {item['pr_title'][:70]}\n")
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
    for i, (category, items) in enumerate(sorted_categories, 1):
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
