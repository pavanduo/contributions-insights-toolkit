"""Android Platform Categories - Lifecycle, Compose, UI/UX, Resources"""

ANDROID_CATEGORIES = {
    'Android & Lifecycle': {
        'strong': [
            '\\b(activity|fragment)\\s+(lifecycle|state)',
            '\\b(oncreate|onstart|onresume|onpause|onstop|ondestroy)\\b',
            '\\blifecycle\\s+(owner|observer)',
            '\\bcontext\\s+(leak|reference)',
            '\\bconfiguration\\s+change'
        ],
        'weak': [
            '\\bactivity\\b',
            '\\bfragment\\b',
            '\\bcontext\\b',
            '\\blivedata\\b',
            '\\bmutablelivedata\\b'
        ],
        'description': 'Android lifecycle, Activity/Fragment management, '
                      'LiveData patterns'
    },
    'Jetpack Compose': {
        'strong': [
            '\\b@composable\\b',
            '\\bremember\\s*\\{',
            '\\bcompose\\s+(state|effect)',
            '\\blaunchedeffect',
            '\\bderivedstateof',
            '\\brecomposition'
        ],
        'weak': [
            '\\bcompose\\b',
            '\\bmodifier\\b'
        ],
        'description': 'Jetpack Compose UI, composables, state management'
    },
    'UI/UX & Design': {
        'strong': [
            '\\buser\\s+(experience|interface)',
            '\\blayout\\s+(issue|problem)',
            '\\bdesign\\s+(spec|requirement)',
            '\\banimation|transition',
            '\\bscreen\\s+(flow|navigation)'
        ],
        'weak': [
            '\\bui\\b',
            '\\bux\\b',
            '\\bdesign\\b',
            '\\blayout\\b',
            '\\bdimens\\b',
            '\\bplaintext\\b',
            '\\bcolored\\b',
            '\\bhighlighted\\b',
            '\\btitle\\b'
        ],
        'description': 'User interface, user experience, layouts, '
                      'text formatting'
    },
    'Resource & Memory Management': {
        'strong': [
            '\\bresource\\s+(leak|management)',
            '\\b(close|dispose|cleanup|release)\\b.*\\bresource',
            '\\bmemory\\s+leak',
            '\\bfinalize'
        ],
        'weak': [
            '\\brelease',
            '\\bcleanup'
        ],
        'description': 'Resource management, cleanup, memory leaks'
    }
}
