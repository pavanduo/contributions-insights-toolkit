#!/usr/bin/env python3
"""
Forest-Based Analysis - TRUE Graph Theory Approach

Graph Structure:
- NODES: Reviewers (purple) and Code Snippets (blue)
- EDGES: Comments connecting reviewers to code
- FORESTS: Multiple edges to same code (discussions)
- PATHS: Single edge to code (standalone advice)

Process:
1. Group comments by (PR, File) → Forests
2. Analyze each FOREST to extract ESSENCE of discussion
3. Analyze standalone PATHS individually
"""
import json
from pathlib import Path
from collections import defaultdict
import re


def analyze_forest(forest_comments):
    """
    Analyze a FOREST (discussion) - multiple comments on same code/file.
    
    Extract the ESSENCE by studying COMMENTS + CODE together.
    """
    # Combine all comment texts
    combined_text = "\n\n".join(c['comment_text'] for c in forest_comments)
    combined_lower = combined_text.lower()
    
    # Collect all code snippets from the forest
    code_snippets = [c['code_snippet'] for c in forest_comments if c['code_snippet']]
    combined_code = "\n\n".join(code_snippets) if code_snippets else ""
    combined_code_lower = combined_code.lower()
    
    pr_number = forest_comments[0]['pr_number']
    pr_title = forest_comments[0]['pr_title']
    file_path = forest_comments[0]['file_path']
    
    # Count reviewers
    reviewers = set(c['reviewer'] for c in forest_comments)
    num_reviewers = len(reviewers)
    
    # Forest size
    forest_size = len(forest_comments)
    
    print(f"   🌳 Forest: PR #{pr_number}, {file_path}, {forest_size} comments from {num_reviewers} reviewer(s), code: {len(combined_code)} chars")
    
    # ========== TESTING STRATEGY FORESTS ==========
    
    # Pattern: Shared test dependencies discussion
    if ('test' in file_path.lower()) and any(x in combined_lower for x in [
        'global', 'every time', 'initialize', 'shared', 'same fake', 'param'
    ]):
        if 'param' in combined_lower and 'don\'t think we need' in combined_lower:
            return {
                'advice': 'Extract shared test dependencies to class-level singleton and remove redundant constructor parameters',
                'what': 'Test setup reinitializing same FakeRepository in each test, passing it as constructor param that never varies',
                'why': 'Duplicated initialization and unnecessary parameters increase maintenance burden and obscure test intent',
                'how': 'Create companion object singleton for FakeRepository, remove constructor parameter, update test state via indexing: fake[EXPERIMENT] = VALUE',
                'category': 'Testing Strategy',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
        else:
            return {
                'advice': 'Extract shared test dependencies to class-level singleton instead of reinitializing in each test',
                'what': 'Test dependency (e.g., FakeRepository) instantiated separately in each test method',
                'why': 'Duplicated initialization increases maintenance burden and makes tests harder to update when dependencies change',
                'how': 'Create class-level lateinit var or companion object singleton, update via indexing: fake[EXPERIMENT] = VALUE',
                'category': 'Testing Strategy',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== RXJAVA DEFER DISCUSSION ==========
    
    # Pattern: Defer usage discussion
    if 'defer' in combined_lower:
        # Check for "yes that's what we want" pattern - indicates agreement
        has_agreement = any(x in combined_lower for x in ['yes', 'that\'s what we want', 'correct', 'right'])
        has_wrapping_question = 'wrap' in combined_lower or 'should' in combined_lower
        has_defer_code = 'flowable.defer' in combined_lower
        
        if has_agreement and 'view model' in combined_lower:
            return {
                'advice': 'Wrap dependency method calls in Flowable.defer {} to prevent constructor side effects in ViewModels',
                'what': 'Observable chains calling dependency methods (repo.observe()) in ViewModel constructor/field initialization',
                'why': 'Dependencies execute immediately during construction instead of waiting for subscription, causing premature side effects',
                'how': 'Wrap all dependency observable chains in Flowable.defer {} to delay execution until subscription time',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
        elif 'only necessary' in combined_lower or 'not necessary' in combined_lower:
            return {
                'advice': 'Wrap only dependency calls in Flowable.defer {}, not pure transformations',
                'what': 'Discussion about defer scope: wrapping entire chain vs just dependency call',
                'why': 'defer is only needed for dependency calls; wrapping everything adds unnecessary nesting',
                'how': 'Two valid approaches: (1) Wrap entire chain, or (2) Wrap only repo.observe() in defer, keep .map/.filter outside for less nesting',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
        elif has_defer_code:
            return {
                'advice': 'Wrap dependency method calls in Flowable.defer {} to prevent constructor side effects',
                'what': 'Observable chain calling dependency methods in constructor/field initialization',
                'why': 'Dependencies execute immediately during construction instead of waiting for subscription',
                'how': 'Wrap dependency observable chains in Flowable.defer {} to delay execution until subscription time',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== ARCHITECTURE DISCUSSIONS ==========
    
    # Pattern: Wrapper methods discussion
    if ('why do we need' in combined_lower or 'why need' in combined_lower) and \
       any(x in combined_lower for x in ['method', 'function', 'these two']):
        if 'call' in combined_lower and 'directly' in combined_lower:
            return {
                'advice': 'Remove unnecessary wrapper methods that only delegate to other methods without adding value',
                'what': 'Methods that only call other methods without transforming data or adding business logic',
                'why': 'Extra indirection makes code harder to trace and adds cognitive overhead without benefit',
                'how': 'Call target methods directly from callers, remove wrapper methods entirely',
                'category': 'Architecture & Code Structure',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Design system / module boundaries
    if ('design' in combined_lower or 'juicy' in combined_lower) and \
       any(x in combined_lower for x in ['non-standard', 'should not add', 'module', 'can put']):
        if 'can put' in combined_lower:
            return {
                'advice': 'Place feature-specific dimensions in feature module, not core design system files',
                'what': 'Discussion about where to place dimension value: core design system vs feature module',
                'why': 'Core design system (duo_spacing_dimens.xml) should only contain reusable design tokens; feature-specific values pollute the system',
                'how': 'Create dimens.xml in feature module (e.g., feature/launch/res/values/dimens.xml) for feature-specific values',
                'category': 'Architecture & Code Structure',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Shared resource safety
    if ('used' in combined_lower and 'module' in combined_lower) or \
       ('safe to change' in combined_lower):
        return {
            'advice': 'Verify shared resources aren\'t used elsewhere before modifying values',
            'what': 'Modifying shared resource (dimension, string, drawable) without checking other usages',
            'why': 'Shared resource changes can break unrelated features that depend on the same value',
            'how': 'Search entire codebase for resource references before changing, or create feature-specific copy',
            'category': 'Architecture & Code Structure',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # ========== CODE CLEANUP DISCUSSIONS ==========
    
    # Pattern: Remove unused code
    if any(x in combined_lower for x in [
        'no code', 'just remove', 'gone away', 'no more reference', 'should keep'
    ]):
        if 'should keep' in combined_lower:
            return {
                'advice': 'Preserve resources/code that may be used by control arm or other features',
                'what': 'Discussion about deleting code/resources that may still be needed',
                'why': 'Code may be referenced indirectly (XML layouts, reflection) or needed for A/B test control arms',
                'how': 'Verify all references (including XML, control arms) before deleting; err on side of keeping if uncertain',
                'category': 'Logic & Correctness',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
        else:
            return {
                'advice': 'Remove unused code that is no longer referenced or needed',
                'what': 'Dead code (methods, resources, strings) confirmed to have no references',
                'why': 'Dead code increases maintenance burden, confuses developers, and may hide bugs',
                'how': 'Delete unreferenced code after confirming no usages in codebase',
                'category': 'Code Style',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== EXPERIMENTS DISCUSSIONS ==========
    
    # Pattern: Control arm preservation
    if 'control' in combined_lower and any(x in combined_lower for x in [
        'should not change', 'not change', 'arm', 'string'
    ]):
        return {
            'advice': 'Preserve control arm behavior - only modify experiment arm when running A/B tests',
            'what': 'Changing behavior (copy, UI, logic) that affects control arm of A/B test',
            'why': 'Control arm must remain unchanged to provide valid baseline for experiment comparison',
            'how': 'Only apply changes to experiment condition code paths, leave control arm resources/logic unchanged',
            'category': 'Experiments & A/B Testing',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # ========== COMPOSE + XML DISCUSSIONS ==========
    
    # Pattern: Dual implementation
    if 'compose' in combined_lower and any(x in combined_lower for x in [
        'both', 'xml', 'layout', 'rewrite', 'also'
    ]):
        return {
            'advice': 'Ensure UI changes are applied to both Compose and XML layouts if dual implementations exist',
            'what': 'UI change (copy, styling, logic) applied only to one implementation when both Compose and XML versions exist',
            'why': 'Users on different app versions see inconsistent behavior if layouts diverge',
            'how': 'Search for both ComposeXxx.kt and fragment_xxx.xml, update both implementations to match',
            'category': 'Android Lifecycle',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # ========== NAMING DISCUSSIONS ==========
    
    # Pattern: Naming improvements
    if any(x in combined_lower for x in ['rename', 'more meaningful', 'prefix', 'nurr', 'isxxx']):
        if 'prefix' in combined_lower or 'nurr' in combined_lower or 'team' in combined_lower:
            return {
                'advice': 'Use team-specific prefixes (e.g., "nurr_") for experiments owned by your team',
                'what': 'Experiment name without team prefix',
                'why': 'Team prefixes make ownership clear and enable template reuse for experiment creation',
                'how': 'Prefix experiment names with team identifier (e.g., "nurr_experiment_name" for NURR team)',
                'category': 'Naming & Code Clarity',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
        elif 'isxxx' in combined_lower or 'shouldxxx' in combined_lower:
            return {
                'advice': 'Name boolean variables with is/should/has prefix to indicate boolean nature',
                'what': 'Boolean variable without clear boolean naming convention',
                'why': 'Non-boolean naming reduces code readability and violates Kotlin conventions',
                'how': 'Rename boolean variables to start with is/should/has/can prefix (e.g., "visible" → "isVisible")',
                'category': 'Naming & Code Clarity',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
        else:
            return {
                'advice': 'Use descriptive variable names that include domain context',
                'what': 'Variable with generic name (e.g., "data", "record") without domain meaning',
                'why': 'Generic names make code harder to understand, especially in complex domains',
                'how': 'Rename to include specific context (e.g., "treatmentRecord" → "reonboardingTreatmentRecord")',
                'category': 'Naming & Code Clarity',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== STATE MANAGEMENT DISCUSSIONS ==========
    
    # Pattern: State bundling discussion
    if any(x in combined_lower for x in [
        'bundled', 'separate', 'same state', 'same flowable', 'field change'
    ]):
        if 'any field' in combined_lower or 'any update' in combined_lower:
            return {
                'advice': 'Consider splitting large state objects if unrelated fields cause unnecessary emissions',
                'what': 'Discussion about state object with multiple fields in single Flowable where any field change triggers emission',
                'why': 'Bundling unrelated state causes unnecessary recompositions/updates when only one field changes',
                'how': 'Evaluate if fields truly need to update together; if not, split into separate Flowables for independent updates',
                'category': 'Architecture & Code Structure',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Circular/strange patterns
    if any(x in combined_lower for x in ['strange', 'why subscribe', 'set back', 'mutations']):
        if 'processor' in combined_lower and 'mutations' in combined_lower:
            return {
                'advice': 'Avoid getting value from Processor, mutating it, and returning different instance',
                'what': 'Pattern of reading from Processor, applying mutations, and emitting different instance back',
                'why': 'Creates confusing data flow and potential state inconsistency',
                'how': 'Either: (1) Emit mutations TO processor, or (2) Transform IN stream, but don\'t do both',
                'category': 'Logic & Correctness',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
        elif 'view model' in combined_lower and 'set back' in combined_lower:
            return {
                'advice': 'Avoid Fragment subscribing to ViewModel just to set values back to ViewModel',
                'what': 'Fragment observing ViewModel observable and calling ViewModel setter with received value',
                'why': 'Creates circular dependency and unnecessary complexity; ViewModel should manage its own state',
                'how': 'Let ViewModel manage state internally; Fragment should only observe and render, not write back',
                'category': 'Architecture & Code Structure',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== TEST IMPROVEMENTS ==========
    
    # Pattern: Test assertion improvements
    if 'assertvalue' in combined_lower and 'readable' in combined_lower:
        return {
            'advice': 'Use assertValue(expected) instead of assertValue { it == expected } for test clarity',
            'what': 'Test using lambda assertion when direct value comparison is clearer',
            'why': 'Direct value assertions are more concise and reveal test intent better',
            'how': 'Replace .assertValue { it == expectedValue } with .assertValue(expectedValue)',
            'category': 'Testing Strategy',
            'confidence': 'MEDIUM',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: Mock setup location
    if 'mock' in combined_lower and any(x in combined_lower for x in ['moved', 'definition', 'setup']):
        return {
            'advice': 'Move mock setup to field initialization instead of setUp() method or test body',
            'what': 'Mock configuration scattered in setUp() method or individual test bodies',
            'why': 'Centralizing mock setup at field level improves readability and reduces duplication',
            'how': 'Initialize mocks with behavior at field definition using every {} blocks, remove setUp()',
            'category': 'Testing Strategy',
            'confidence': 'MEDIUM',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # ========== CODE-AWARE ANALYSIS: Study COMMENTS + CODE together ==========
    
    # Pattern: Type checking
    if ('type' in combined_lower or 'check' in combined_lower) and combined_code:
        if 'is ' in combined_code_lower and 'if' in combined_code_lower:
            return {
                'advice': 'Remove unnecessary type check when type is already guaranteed by context',
                'what': 'Type check (if (item is Type)) that is redundant because type is already known',
                'why': 'Unnecessary type checks add cognitive overhead without providing value',
                'how': 'Remove the type check or restructure code so type is clear from context',
                'category': 'Code Style',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Accidentally changed / reverted
    if ('accidentally' in combined_lower or 'reverted' in combined_lower or 'changed' in combined_lower):
        return {
            'advice': 'Verify all changes are intentional, revert accidental modifications',
            'what': 'Code change that appears to be unintentional (typo, accidental edit, wrong file)',
            'why': 'Accidental changes can introduce bugs or break functionality',
            'how': 'Review diff carefully, revert unintentional changes using git checkout',
            'category': 'Logic & Correctness',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: "should be updated to" with code
    if ('should be' in combined_lower or 'update' in combined_lower) and combined_code:
        if 'param' in combined_lower or 'parameter' in combined_lower:
            return {
                'advice': 'Update method parameters to match current implementation or API',
                'what': 'Method call using outdated or incorrect parameter name',
                'why': 'Incorrect parameters cause compilation errors or runtime failures',
                'how': 'Update parameter name to match current method signature',
                'category': 'Logic & Correctness',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
        elif 'field' in combined_lower or 'property' in combined_lower:
            return {
                'advice': 'Update field/property references to match current class structure',
                'what': 'Code referencing renamed or removed class fields',
                'why': 'Stale references cause compilation errors',
                'how': 'Update field names to match current class definition',
                'category': 'Logic & Correctness',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Compilation errors
    if 'compilation' in combined_lower or 'compile' in combined_lower or 'error' in combined_lower:
        if 'parameters' in combined_lower or 'exist' in combined_lower:
            return {
                'advice': 'Fix compilation errors caused by using removed or renamed parameters',
                'what': 'Code using parameters/properties that were removed in refactoring',
                'why': 'Compilation errors block build and deployment',
                'how': 'Remove references to deleted parameters or update to new parameter names',
                'category': 'Logic & Correctness',
                'confidence': 'HIGH',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Comment typos / documentation
    if 'typo' in combined_lower or 'comment' in combined_lower:
        if 'duplicate' in combined_lower:
            return {
                'advice': 'Fix typos and grammatical errors in code comments',
                'what': 'Code comment with typo, duplicate words, or grammatical errors',
                'why': 'Poor documentation reduces code maintainability',
                'how': 'Fix comment text to be grammatically correct and clear',
                'category': 'Code Style',
                'confidence': 'LOW',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Constants and magic numbers
    if 'const' in combined_lower or 'magic' in combined_lower or 'hardcode' in combined_lower:
        if 'int' in combined_lower or 'number' in combined_lower:
            return {
                'advice': 'Extract magic numbers to named constants for clarity',
                'what': 'Hardcoded numeric value without explaining its meaning',
                'why': 'Magic numbers make code harder to understand and maintain',
                'how': 'Create const val with descriptive name, use that instead of literal',
                'category': 'Code Style',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Error handling
    if 'error' in combined_lower and 'handling' in combined_lower:
        return {
            'advice': 'Add error handling to RxJava subscriptions with error callback',
            'what': 'RxJava .subscribe() without error handler',
            'why': 'Silent failures make debugging difficult and hide bugs',
            'how': 'Add error callback: .subscribe({}, { error -> log/handle error })',
            'category': 'RxJava & Reactive Patterns',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: asConsumable discussion
    if 'asconsumable' in combined_lower and 'state' in combined_lower:
        if 'should not' in combined_lower or 'not add' in combined_lower:
            return {
                'advice': 'Do not use asConsumable() on state observables where history matters',
                'what': 'Discussion about whether to use asConsumable() on BehaviorProcessor',
                'why': 'asConsumable() drops history; for state that should persist to new subscribers, omit it',
                'how': 'Only use asConsumable() for trigger events, not for state that needs to persist',
                'category': 'RxJava & Reactive Patterns',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Brackets / formatting
    if 'brackets' in combined_lower or 'unnecessary' in combined_lower:
        if combined_code and ('{' in combined_code or '(' in combined_code):
            return {
                'advice': 'Remove unnecessary brackets or parentheses for cleaner code',
                'what': 'Extra brackets/parentheses that don\'t add clarity',
                'why': 'Unnecessary syntax noise reduces readability',
                'how': 'Remove redundant brackets while maintaining correct precedence',
                'category': 'Code Style',
                'confidence': 'LOW',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Naming improvements with specific suggestions
    if ('name' in combined_lower or 'rename' in combined_lower) and ('more' in combined_lower or 'better' in combined_lower):
        # Extract suggested name if present
        if 'like' in combined_lower or '`' in combined_text:
            return {
                'advice': 'Rename to more descriptive name as suggested in review',
                'what': 'Variable/method name that could be more descriptive',
                'why': 'Better names make code self-documenting',
                'how': 'Rename to suggested name that includes domain context',
                'category': 'Naming & Code Clarity',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Enum vs value
    if 'enum' in combined_lower and 'switch' in combined_lower:
        return {
            'advice': 'Use enum directly in when/switch instead of enum.value',
            'what': 'Switching on enum.value instead of enum itself',
            'why': 'Switching on value loses type safety and exhaustiveness checking',
            'how': 'Switch on enum directly: when(enumInstance) instead of when(enumInstance.value)',
            'category': 'Kotlin Idioms',
            'confidence': 'MEDIUM',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: Unused values
    if 'no longer used' in combined_lower or 'not used' in combined_lower or 'unused' in combined_lower:
        return {
            'advice': 'Remove unused variables, constants, or enum values',
            'what': 'Code element (variable, constant, enum value) that is not referenced',
            'why': 'Unused code creates maintenance burden and confusion',
            'how': 'Search for references, confirm unused, then delete',
            'category': 'Code Style',
            'confidence': 'HIGH',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: ViewModel helper methods
    if 'helper' in combined_lower and ('move' in combined_lower or 'extract' in combined_lower):
        if 'viewmodel' in combined_lower.replace(' ', '') or 'large' in combined_lower:
            return {
                'advice': 'Extract complex logic to helper classes when ViewModel grows large',
                'what': 'Large ViewModel with too many responsibilities',
                'why': 'Large ViewModels violate Single Responsibility Principle and are hard to test',
                'how': 'Extract domain logic to helper/use-case classes, keep ViewModel focused on UI state',
                'category': 'Architecture & Code Structure',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # Pattern: Rive animation files
    if 'rive' in combined_lower and ('temporary' in combined_lower or 'same' in combined_lower):
        return {
            'advice': 'Add TODO for temporary Rive animation files that need updating',
            'what': 'Temporary Rive animation file used as placeholder',
            'why': 'Temporary files may be forgotten without tracking',
            'how': 'Add TODO comment with ticket reference above temporary Rive file usage',
            'category': 'Code Style',
            'confidence': 'MEDIUM',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    # Pattern: Better approach suggestions
    if 'could' in combined_lower or 'can' in combined_lower or 'should' in combined_lower:
        if 'more accurate' in combined_lower or 'better' in combined_lower:
            return {
                'advice': 'Consider suggested alternative approach for better accuracy or clarity',
                'what': 'Code that works but could be improved with different approach',
                'why': 'Suggested approach is more accurate, maintainable, or idiomatic',
                'how': 'Evaluate suggested alternative and implement if it improves code quality',
                'category': 'General Code Quality',
                'confidence': 'MEDIUM',
                'forest_size': forest_size,
                'is_forest': True
            }
    
    # ========== FALLBACK: Extract essence from combined discussion ==========
    
    # For forests we couldn't match, try to extract essence
    sentences = [s.strip() for s in re.split(r'[.!?\n]+', combined_text) if s.strip() and len(s.strip()) > 15]
    
    # Filter out low-value sentences
    good_sentences = []
    for s in sentences:
        s_lower = s.lower()
        # Skip affirmations, questions without context, very short
        if any(x in s_lower for x in ['yes', 'right', 'correct', 'ok', 'thanks', 'got it']):
            continue
        if s.startswith('Why') and len(s) < 50:
            continue
        good_sentences.append(s)
    
    if good_sentences:
        # Take first substantial sentence as essence
        essence = good_sentences[0][:200]
        return {
            'advice': essence,
            'what': f'Discussion about code improvement ({forest_size} comments)',
            'why': 'Reviewers discussed and identified area for improvement',
            'how': essence,
            'category': 'General Code Quality',
            'confidence': 'MEDIUM',
            'forest_size': forest_size,
            'is_forest': True
        }
    
    return None


def analyze_single_path(comment):
    """
    Analyze a SINGLE PATH (standalone comment) - use deep analysis patterns.
    """
    # Use the same patterns from deep_reanalyze_all.py for single comments
    from deep_reanalyze_all import deep_analyze_comment
    advice = deep_analyze_comment(comment)
    if advice:
        advice['forest_size'] = 1
        advice['is_forest'] = False
    return advice


def main():
    """Forest-based analysis of all comments."""
    print("="*100)
    print("FOREST-BASED ANALYSIS - Graph Theory Approach (WITH FULL CODE)")
    print("="*100)
    
    # Load comments with FULL code context
    with open('output/pavanduo/comments_with_full_code.json', 'r') as f:
        comments = json.load(f)
    
    print(f"\n✅ Loaded {len(comments)} comments")
    print("\n🌲 Step 1: Grouping comments into FORESTS by (PR, File)...")
    
    # Group by (PR number, File path) to identify forests
    forests = defaultdict(list)
    for comment in comments:
        key = (comment['pr_number'], comment['file_path'])
        forests[key].append(comment)
    
    print(f"   Found {len(forests)} unique (PR, File) combinations")
    
    # Separate forests (size > 1) from single paths (size == 1)
    forest_groups = [(k, v) for k, v in forests.items() if len(v) > 1]
    single_paths = [(k, v[0]) for k, v in forests.items() if len(v) == 1]
    
    print(f"   🌳 Forests (discussions): {len(forest_groups)}")
    print(f"   → Single paths: {len(single_paths)}")
    
    print("\n🧠 Step 2: Analyzing FORESTS to extract essence of discussions...")
    
    advice_items = []
    
    # Analyze forests first
    for i, ((pr_num, file_path), forest_comments) in enumerate(forest_groups, 1):
        if i % 10 == 0:
            print(f"   Processed {i}/{len(forest_groups)} forests...")
        
        advice = analyze_forest(forest_comments)
        if advice:
            # Add metadata from first comment in forest
            advice['pr_number'] = forest_comments[0]['pr_number']
            advice['pr_title'] = forest_comments[0]['pr_title']
            advice['file_path'] = forest_comments[0]['file_path']
            advice['code_snippet'] = forest_comments[0]['code_snippet'][:300] if forest_comments[0]['code_snippet'] else ""
            advice['comment_text'] = f"[FOREST: {len(forest_comments)} comments]"
            advice_items.append(advice)
    
    print(f"\n✅ Extracted {len(advice_items)} advice items from forests")
    
    print("\n🔍 Step 3: Analyzing SINGLE PATHS...")
    
    # Analyze single paths
    for i, ((pr_num, file_path), comment) in enumerate(single_paths, 1):
        if i % 50 == 0:
            print(f"   Processed {i}/{len(single_paths)} single paths...")
        
        advice = analyze_single_path(comment)
        if advice:
            advice['pr_number'] = comment['pr_number']
            advice['pr_title'] = comment['pr_title']
            advice['file_path'] = comment['file_path']
            advice['code_snippet'] = comment['code_snippet'][:300] if comment['code_snippet'] else ""
            advice['comment_text'] = comment['comment_text'][:400]
            advice_items.append(advice)
    
    print(f"\n✅ Total advice items: {len(advice_items)}")
    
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
        f.write("PRE-COMMIT CHECKLIST - FOREST-BASED ANALYSIS (Graph Theory)\n")
        f.write(f"Total Advice Items: {len(advice_items)}\n")
        f.write(f"Forests (discussions): {sum(1 for item in advice_items if item.get('is_forest'))}\n")
        f.write(f"Single paths: {sum(1 for item in advice_items if not item.get('is_forest'))}\n")
        f.write(f"Categories: {len(by_category)}\n")
        f.write("="*100 + "\n\n")
        
        item_num = 1
        for category, items in sorted_categories:
            f.write(f"\n{'='*100}\n")
            f.write(f"📌 {category.upper()} ({len(items)} items)\n")
            f.write(f"{'='*100}\n\n")
            
            for item in items:
                # Mark forests vs paths
                marker = "🌳" if item.get('is_forest') else "→"
                forest_info = f" [FOREST: {item.get('forest_size', 1)} comments]" if item.get('is_forest') else ""
                
                f.write(f"{item_num}. {marker} ✅ {item['advice']}{forest_info}\n\n")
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
    print(f"   Forests analyzed: {sum(1 for item in advice_items if item.get('is_forest'))}")
    print(f"   Single paths: {sum(1 for item in advice_items if not item.get('is_forest'))}")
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
