"""Category Definitions for Code Review Analysis"""

CATEGORIES = {
    'RxJava & Reactive Patterns': {
        'strong': [r'\b(observable|flowable|single|completable|maybe)\b', r'\b(subscribe|disposable|dispose|subscription)\b', r'\b(switchmap|flatmap|map|filter|combinelatest)\b', r'\brxjava\b', r'\breactive\s+stream'],
        'weak': [r'\basync\b', r'\bstream\b', r'\bemit\b'],
        'description': 'RxJava/reactive programming patterns, observables, subscriptions'
    },
    'Coroutines & Flow': {
        'strong': [r'\bcoroutine', r'\bsuspend\s+fun', r'\bflow\b.*\bcollect', r'\blaunch\b.*\bscope', r'\bwithcontext', r'\bviewmodelscope', r'\blifecyclescope'],
        'weak': [r'\basync', r'\bawait'],
        'description': 'Kotlin coroutines, Flow, suspend functions, scopes'
    },
}
