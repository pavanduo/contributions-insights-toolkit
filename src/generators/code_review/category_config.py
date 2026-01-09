"""Category Definitions for Code Review Analysis - Restored from commit 67a5155"""

CATEGORIES = {
    'RxJava & Reactive Patterns': {
        'strong': [
            r'\b(observable|flowable|single|completable|maybe)\b',
            r'\b(subscribe|disposable|dispose|subscription)\b',
            r'\b(switchmap|flatmap|map|filter|combinelatest)\b',
            r'\brxjava\b',
            r'\breactive\s+stream',
            r'\bback\s*pressure',
            r'\.(distinctuntilchanged|doonsubscribe|observeon|subscribeon|doonnext|doonerror)\(',
            r'\basconsumable\b'
        ],
        'weak': [r'\basync\b', r'\bstream\b', r'\bemit\b', r'\brx\w+', r'add\s+\.'],
        'description': 'RxJava/reactive programming patterns, observables, subscriptions, operators, consumables'
    },
    'Coroutines & Flow': {
        'strong': [
            r'\bcoroutine',
            r'\bsuspend\s+fun',
            r'\bflow\b.*\bcollect',
            r'\blaunch\b.*\bscope',
            r'\bwithcontext',
            r'\bviewmodelscope',
            r'\blifecyclescope'
        ],
        'weak': [r'\basync', r'\bawait'],
        'description': 'Kotlin coroutines, Flow, suspend functions, scopes'
    },
    'Experiments & A/B Testing': {
        'strong': [
            r'\bexperiment',
            r'\b(treatment|control|variant)',
            r'\bgettreatment',
            r'\bcondition\s+and\s+treat',
            r'\bab\s+test',
            r'\bfeature\s+flag'
        ],
        'weak': [r'\btest\s+group', r'\benable.*feature'],
        'description': 'Experiment setup, treatment/control groups, feature flags'
    },
    'Naming & Code Clarity': {
        'strong': [
            r'\b(rename|renaming|name|naming)\b',
            r'\bshould\s+be\s+(called|named)',
            r'\b(confusing|unclear|misleading)\s+(name|variable|function)',
            r'\bbetter\s+name',
            r'\bmore\s+(descriptive|clear|explicit)'
        ],
        'weak': [
            r'\bclarify', r'\bwhat\s+is\s+this', r'\bparam(eter)?\b', r'\barg(ument)?\b',
            r'\bprefix\b', r'\btemplate\b', r'\bshould use\b', r'\blocalized'
        ],
        'description': 'Variable/function/class naming, code readability, parameters, prefixes, localization'
    },
    'Architecture & Code Structure': {
        'strong': [
            r'\b(refactor|refactoring)\b',
            r'\b(extract|move|separate)\s+(to|into|from)',
            r'\barchitecture',
            r'\bdesign\s+pattern',
            r'\bseparation\s+of\s+concerns',
            r'\b(viewmodel|repository|usecase)\s+pattern',
            r'\bside[\s-]effect',
            r'\bconstructor\s+(side[\s-]effect|injection)',
            r'\bover[\s-]engineering\b',
            r'\bkeep it simple\b',
            r'\buse existing\b',
            r'\binstead of adding\b'
        ],
        'weak': [
            r'\borganize', r'\bstructure', r'\bmodularize', r'\bdependenc(y|ies)', r'\bsimpler\b', r'\bpremature\b',
            r'\bview model', r'\bprocessor\b', r'\bgeneral logic'
        ],
        'description': 'Code architecture, design patterns, refactoring, side effects, simplicity (YAGNI), reusability'
    },
    'Logic & Correctness': {
        'strong': [
            r'\b(bug|incorrect|wrong|error|issue)\b',
            r'\bshould\s+(not\s+)?be\b',
            r'\b(edge\s+case|corner\s+case)',
            r'\b(npe|nullpointerexception|crash|fail)',
            r'\bmissing\s+(check|validation|handling)',
            r'\bis it safe\b',
            r'\bsafe to (change|modify|remove|delete)\b',
            r'\bbreaking\s+change\b',
            r'\bcompilation\s+error',
            r'\bshould\s+fix\b'
        ],
        'weak': [r'\bproblem', r'\bwhy\s+(is|are|do|does)', r'\bsafe\b', r'\bbackward\s+compat', r'\bfix\b', r'\bcheck\s+type'],
        'description': 'Bugs, logical errors, edge cases, crash fixes, safety checks, breaking changes, compilation errors'
    },
    'Testing Strategy': {
        'strong': [
            r'\bunit\s+test',
            r'\btest\s+(case|coverage|strategy)',
            r'\b(mock|mockk|verify|assert)',
            r'\b@test\b',
            r'\bintegration\s+test'
        ],
        'weak': [r'\btest\b', r'\bverify'],
        'description': 'Unit tests, test coverage, mocking, assertions'
    },
    'Documentation & Comments': {
        'strong': [
            r'\b(kdoc|javadoc|documentation)\b',
            r'\badd\s+(comment|doc)',
            r'\b@(param|return|throws|see)',
            r'\bexplain\s+(this|why|what)',
            r'\bcomment\s+should',
            r'\bupdate\s+(the\s+)?doc\b'
        ],
        'weak': [r'\bdocument', r'\bdescribe', r'\bdoc\b'],
        'description': 'Code documentation, KDoc/JavaDoc, inline comments, documentation updates'
    },
    'Performance & Optimization': {
        'strong': [
            r'\b(performance|optimize|optimization)\b',
            r'\bmemory\s+(leak|usage|allocation)',
            r'\bslow|inefficient',
            r'\bcache|caching',
            r'\blazy\s+(init|load)'
        ],
        'weak': [r'\bfaster', r'\befficient'],
        'description': 'Performance issues, memory leaks, optimization'
    },
    'Android & Lifecycle': {
        'strong': [
            r'\b(activity|fragment)\s+(lifecycle|state)',
            r'\b(oncreate|onstart|onresume|onpause|onstop|ondestroy)\b',
            r'\blifecycle\s+(owner|observer)',
            r'\bcontext\s+(leak|reference)',
            r'\bconfiguration\s+change'
        ],
        'weak': [r'\bactivity\b', r'\bfragment\b', r'\bcontext\b', r'\blivedata\b', r'\bmutablelivedata\b'],
        'description': 'Android lifecycle, Activity/Fragment management, LiveData patterns'
    },
    'Jetpack Compose': {
        'strong': [
            r'\b@composable\b',
            r'\bremember\s*\{',
            r'\bcompose\s+(state|effect)',
            r'\blaunchedeffect',
            r'\bderivedstateof',
            r'\brecomposition'
        ],
        'weak': [r'\bcompose\b', r'\bmodifier\b'],
        'description': 'Jetpack Compose UI, composables, state management'
    },
    'Kotlin Idioms': {
        'strong': [
            r'\bidiomatic\s+kotlin',
            r'\b(let|apply|also|run|with)\s*\{',
            r'\bdata\s+class',
            r'\bsealed\s+class',
            r'\bwhen\s+expression',
            r'\bextension\s+function',
            r'\binfix\s+operator',
            r'\bvar.*to.*val\b',
            r'\bswitch (by|on) the enum\b'
        ],
        'weak': [
            r'\bkotlin', r'\bscope\s+function', r'\binfix\b', r'\boperator\b', r'\bPair\(',
            r'\bval\b', r'\bvar\b', r'\benum\b', r'\bwhen\b', r'\.\b(is|set)[A-Z]\w+\s*='
        ],
        'description': 'Kotlin-specific patterns, scope functions, operators, val/var, properties'
    },
    'Code Style & Formatting': {
        'strong': [
            r'\blint\s+(error|warning)',
            r'\bcode\s+style',
            r'\bformat|formatting',
            r'\bindentation',
            r'\bunused\s+(import|variable|parameter)',
            r'\bdeprecated',
            r'\bno longer used\b',
            r'\bunnecessary\b',
            r'\bmagic\s+number'
        ],
        'weak': [
            r'\bstyle', r'\bspacing', r'\bnit:', r'\bsimplicity\b', r'\bsimpler\b', r'\bclean\b',
            r'\bunused\b', r'\bremove (it|this)\b', r"don'?t need", r'\bbrackets?\b',
            r'\bcan just\b', r'\bjust\s+(use|call|switch)\b', r'\bempty line', r'\breadability',
            r'\bconst\b', r'\bconstant\b'
        ],
        'description': 'Lint issues, code formatting, unused code, nits, unnecessary code, magic numbers, readability'
    },
    'Null Safety': {
        'strong': [
            r'\bnull\s+(safety|check|handling)',
            r'\bnullable\s+type',
            r'\belvis\s+operator',
            r'\bsafe\s+call',
            r'\bnon-null',
            r'!!\.', 
            r'\?\.'
        ],
        'weak': [r'\bnull\b', r'\bnullable'],
        'description': 'Null safety, nullable types, safe calls'
    },
    'Resource & Memory Management': {
        'strong': [
            r'\bresource\s+(leak|management)',
            r'\b(close|dispose|cleanup|release)\b.*\bresource',
            r'\bmemory\s+leak',
            r'\bfinalize'
        ],
        'weak': [r'\brelease', r'\bcleanup'],
        'description': 'Resource management, cleanup, memory leaks'
    },
    'UI/UX & Design': {
        'strong': [
            r'\buser\s+(experience|interface)',
            r'\blayout\s+(issue|problem)',
            r'\bdesign\s+(spec|requirement)',
            r'\banimation|transition',
            r'\bscreen\s+(flow|navigation)'
        ],
        'weak': [r'\bui\b', r'\bux\b', r'\bdesign\b', r'\blayout\b', r'\bdimens\b', r'\bplaintext\b', r'\bcolored\b', r'\bhighlighted\b', r'\btitle\b'],
        'description': 'User interface, user experience, layouts, text formatting'
    }
}
