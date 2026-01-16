"""Software Engineering Categories - Architecture, Logic, Testing"""

ENGINEERING_CATEGORIES = {
    'Architecture & Code Structure': {
        'strong': [
            '\\b(refactor|refactoring)\\b',
            '\\b(extract|move|separate)\\s+(to|into|from)',
            '\\barchitecture',
            '\\bdesign\\s+pattern',
            '\\bseparation\\s+of\\s+concerns',
            '\\b(viewmodel|repository|usecase)\\s+pattern',
            '\\bside[\\s-]effect',
            '\\bconstructor\\s+(side[\\s-]effect|injection)',
            '\\bover[\\s-]engineering\\b',
            '\\bkeep it simple\\b',
            '\\buse existing\\b',
            '\\binstead of adding\\b'
        ],
        'weak': [
            '\\borganize',
            '\\bstructure',
            '\\bmodularize',
            '\\bdependenc(y|ies)',
            '\\bsimpler\\b',
            '\\bpremature\\b',
            '\\bview model',
            '\\bprocessor\\b',
            '\\bgeneral logic'
        ],
        'description': 'Code architecture, design patterns, refactoring, '
                      'side effects, simplicity (YAGNI), reusability'
    },
    'Logic & Correctness': {
        'strong': [
            '\\b(bug|incorrect|wrong|error|issue)\\b',
            '\\bshould\\s+(not\\s+)?be\\b',
            '\\b(edge\\s+case|corner\\s+case)',
            '\\b(npe|nullpointerexception|crash|fail)',
            '\\bmissing\\s+(check|validation|handling)',
            '\\bis it safe\\b',
            '\\bsafe to (change|modify|remove|delete)\\b',
            '\\bbreaking\\s+change\\b',
            '\\bcompilation\\s+error',
            '\\bshould\\s+fix\\b'
        ],
        'weak': [
            '\\bproblem',
            '\\bwhy\\s+(is|are|do|does)',
            '\\bsafe\\b',
            '\\bbackward\\s+compat',
            '\\bfix\\b',
            '\\bcheck\\s+type'
        ],
        'description': 'Bugs, logical errors, edge cases, crash fixes, '
                      'safety checks, breaking changes, compilation errors'
    },
    'Testing Strategy': {
        'strong': [
            '\\bunit\\s+test',
            '\\btest\\s+(case|coverage|strategy)',
            '\\b(mock|mockk|verify|assert)',
            '\\b@test\\b',
            '\\bintegration\\s+test'
        ],
        'weak': [
            '\\btest\\b',
            '\\bverify'
        ],
        'description': 'Unit tests, test coverage, mocking, assertions'
    }
}
