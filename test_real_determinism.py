#!/usr/bin/env python3
"""
REAL Determinism Test - No Assumptions

This will test if Claude (me, through Cursor) can generate
identical advice from the same input multiple times.

Run this 3 times and compare outputs manually.
"""

import json
from pathlib import Path

# Sample forest data (from items_for_claude_analysis.txt)
FOREST_1_INPUT = """
FOREST #1/84
====================================================================================================
🌳 FOREST: PR #40810 - app/src/main/java/com/duolingo/splash/IntroFlowViewModel.kt
   20 comments discussing the same code/file
====================================================================================================

📋 PR TITLE: Redesign preonboarding intro page with copy changes (REONB-1587)

💬 COMMENTS:

1. This should be wrapped inside `Flowable.defer` to avoid constructor side-effect (we don't want it to call dependencies when constructing the class). You can refer to other view models to see the pattern.

2. Nit: Can use infix operator `xxx to xxx` instead of `Pair(xxx, xxx)` for simplicity

3. Use `RxProcessorFactory` instead. It will add the back pressure strategy to avoid crashes.

5. Nit: It's only necessary to add `defer` when calling method of dependencies. for others it's not necessary but it's also ok to add it.

6. Yes, that's what we want to do for view models.

7. Nit: It looks good to add defer like this. It's also ok to just wrap the first line in defer, thus can reduce a level of nesting.

8. I mean, we can also only wrap the first operator, and leave the other operators outside. 

eg. Now it's 
```
Flowable.defer {
      xxxx.observeXxx()
              .map {xxx}
              .distinctUntilChanged()
}
```
We can also only wrap the first operator like:
```
Flowable.defer {
      xxxx.observeXxx()
}
.map {xxx}
.distinctUntilChanged()
```

💻 CODE CONTEXT:
package com.duolingo.splash

import com.duolingo.core.experiments.ClientExperimentsRepository
import com.duolingo.core.rx.RxProcessorFactory
import io.reactivex.Flowable
import javax.inject.Inject

class IntroFlowViewModel @Inject constructor(
    private val clientExperimentsRepository: ClientExperimentsRepository,
    rxProcessorFactory: RxProcessorFactory
) {
    val state: Flowable<IntroFlowState> = Flowable.defer {
        clientExperimentsRepository.observeExperiment(...)
            .map { ... }
            .distinctUntilChanged()
    }
}
"""

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🧪 REAL DETERMINISM TEST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

INSTRUCTIONS:
1. This script shows you the input
2. You (Claude through Cursor) analyze it and generate advice
3. Run this script 3 times
4. I'll save your output each time
5. Compare all 3 outputs to check determinism

INPUT DATA:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print(FOREST_1_INPUT)

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
YOUR TASK:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Analyze the forest above and generate advice in this EXACT format:

{
  "category": "...",
  "title": "...",
  "what": "...",
  "where": "...",
  "why": "...",
  "how": "...",
  "confidence": "HIGH/MEDIUM/LOW"
}

Generate 1-3 advice items from this forest.
Save your output to: test_output_run_X.json (where X is run number)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
AFTER 3 RUNS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Run: python compare_determinism_results.py

This will compare all 3 outputs and tell you if they're identical.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
