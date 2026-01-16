"""Code Quality Categories - Naming, Style, Docs, Performance"""

CODE_QUALITY_CATEGORIES = {
    'Naming & Code Clarity': {
        'strong': [
            '\\b(rename|renaming|name|naming)\\b',
            '\\bshould\\s+be\\s+(called|named)',
            '\\b(confusing|unclear|misleading)\\s+(name|variable|function)',
            '\\bbetter\\s+name',
            '\\bmore\\s+(descriptive|clear|explicit)'
        ],
        'weak': [
            '\\bclarify',
            '\\bwhat\\s+is\\s+this',
            '\\bparam(eter)?\\b',
            '\\barg(ument)?\\b',
            '\\bprefix\\b',
            '\\btemplate\\b',
            '\\bshould use\\b',
            '\\blocalized'
        ],
        'description': 'Variable/function/class naming, code readability, '
                      'parameters, prefixes, localization'
    },
    'Code Style & Formatting': {
        'strong': [
            '\\blint\\s+(error|warning)',
            '\\bcode\\s+style',
            '\\bformat|formatting',
            '\\bindentation',
            '\\bunused\\s+(import|variable|parameter)',
            '\\bdeprecated',
            '\\bno longer used\\b',
            '\\bunnecessary\\b',
            '\\bmagic\\s+number'
        ],
        'weak': [
            '\\bstyle',
            '\\bspacing',
            '\\bnit:',
            '\\bsimplicity\\b',
            '\\bsimpler\\b',
            '\\bclean\\b',
            '\\bunused\\b',
            '\\bremove (it|this)\\b',
            "don'?t need",
            '\\bbrackets?\\b',
            '\\bcan just\\b',
            '\\bjust\\s+(use|call|switch)\\b',
            '\\bempty line',
            '\\breadability',
            '\\bconst\\b',
            '\\bconstant\\b'
        ],
        'description': 'Lint issues, code formatting, unused code, nits, '
                      'unnecessary code, magic numbers, readability'
    },
    'Documentation & Comments': {
        'strong': [
            '\\b(kdoc|javadoc|documentation)\\b',
            '\\badd\\s+(comment|doc)',
            '\\b@(param|return|throws|see)',
            '\\bexplain\\s+(this|why|what)',
            '\\bcomment\\s+should',
            '\\bupdate\\s+(the\\s+)?doc\\b'
        ],
        'weak': [
            '\\bdocument',
            '\\bdescribe',
            '\\bdoc\\b'
        ],
        'description': 'Code documentation, KDoc/JavaDoc, inline comments, '
                      'documentation updates'
    },
    'Performance & Optimization': {
        'strong': [
            '\\b(performance|optimize|optimization)\\b',
            '\\bmemory\\s+(leak|usage|allocation)',
            '\\bslow|inefficient',
            '\\bcache|caching',
            '\\blazy\\s+(init|load)'
        ],
        'weak': [
            '\\bfaster',
            '\\befficient'
        ],
        'description': 'Performance issues, memory leaks, optimization'
    }
}
