"""Kotlin Language Categories - Idioms, Coroutines, Null Safety"""

KOTLIN_CATEGORIES = {
    'Kotlin Idioms': {
        'strong': [
            '\\bidiomatic\\s+kotlin',
            '\\b(let|apply|also|run|with)\\s*\\{',
            '\\bdata\\s+class',
            '\\bsealed\\s+class',
            '\\bwhen\\s+expression',
            '\\bextension\\s+function',
            '\\binfix\\s+operator',
            '\\bvar.*to.*val\\b',
            '\\bswitch (by|on) the enum\\b'
        ],
        'weak': [
            '\\bkotlin',
            '\\bscope\\s+function',
            '\\binfix\\b',
            '\\boperator\\b',
            '\\bPair\\(',
            '\\bval\\b',
            '\\bvar\\b',
            '\\benum\\b',
            '\\bwhen\\b',
            '\\.\\b(is|set)[A-Z]\\w+\\s*='
        ],
        'description': 'Kotlin-specific patterns, scope functions, '
                      'operators, val/var, properties'
    },
    'Coroutines & Flow': {
        'strong': [
            '\\bcoroutine',
            '\\bsuspend\\s+fun',
            '\\bflow\\b.*\\bcollect',
            '\\blaunch\\b.*\\bscope',
            '\\bwithcontext',
            '\\bviewmodelscope',
            '\\blifecyclescope'
        ],
        'weak': [
            '\\basync',
            '\\bawait'
        ],
        'description': 'Kotlin coroutines, Flow, suspend functions, scopes'
    },
    'Null Safety': {
        'strong': [
            '\\bnull\\s+(safety|check|handling)',
            '\\bnullable\\s+type',
            '\\belvis\\s+operator',
            '\\bsafe\\s+call',
            '\\bnon-null',
            '!!\\.',
            '\\?\\.'
        ],
        'weak': [
            '\\bnull\\b',
            '\\bnullable'
        ],
        'description': 'Null safety, nullable types, safe calls'
    }
}
