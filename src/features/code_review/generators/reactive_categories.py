"""Reactive Programming Categories - RxJava Patterns"""

REACTIVE_CATEGORIES = {
    'RxJava & Reactive Patterns': {
        'strong': [
            '\\b(observable|flowable|single|completable|maybe)\\b',
            '\\b(subscribe|disposable|dispose|subscription)\\b',
            '\\b(switchmap|flatmap|map|filter|combinelatest)\\b',
            '\\brxjava\\b',
            '\\breactive\\s+stream',
            '\\bback\\s*pressure',
            '\\.(distinctuntilchanged|doonsubscribe|observeon|subscribeon|doonnext|doonerror)\\(',
            '\\basconsumable\\b'
        ],
        'weak': [
            '\\basync\\b',
            '\\bstream\\b',
            '\\bemit\\b',
            '\\brx\\w+',
            'add\\s+\\.'
        ],
        'description': 'RxJava/reactive programming patterns, observables, '
                      'subscriptions, operators, consumables'
    }
}
