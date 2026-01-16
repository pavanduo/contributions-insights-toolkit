"""Domain-Specific Categories - Experiments, A/B Testing"""

DOMAIN_CATEGORIES = {
    'Experiments & A/B Testing': {
        'strong': [
            '\\bexperiment',
            '\\b(treatment|control|variant)',
            '\\bgettreatment',
            '\\bcondition\\s+and\\s+treat',
            '\\bab\\s+test',
            '\\bfeature\\s+flag'
        ],
        'weak': [
            '\\btest\\s+group',
            '\\benable.*feature'
        ],
        'description': 'Experiment setup, treatment/control groups, feature flags'
    }
}
