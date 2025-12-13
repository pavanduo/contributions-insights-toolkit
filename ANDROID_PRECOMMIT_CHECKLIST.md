# Android Pre-Commit Checklist (duolingo-android)

**Generated from:** pavanduo's code review analysis (16 categories, 442 total patterns)

**Purpose:** Check your Android PR against common review patterns before committing

---

## How to Use

1. **Before creating a PR**, review this checklist
2. **Check items relevant to your changes**
3. **Fix any issues** before requesting review

---

## Needs Manual Review

_No description_ • **176 patterns found**

**Confidence:** 

- [ ] I think we should update patch score to 1*2*3=6 to catch today's patch, which makes sense since this project is of high team prio.
  - _From PR #45396_

- [ ] This one feels funny though haha
  - _From PR #45396_

- [ ] @pavanduo I think we also need to bump the ff for home message of YiR 2025 so we can enable it for new version.
  - _From PR #45342_

- [ ] I think it's not good to exclude the new home message from the existing framework of handling home messages. Can we keep the logic untouched?
  - _From PR #45342_

- [ ] We also need to change the code refer to the old ff
  - _From PR #45342_

---

## Logic & Correctness

_Bugs, logical errors, edge cases, crash fixes_ • **61 patterns found**

**Confidence:** 58 High 3 Low

- [ ] Is the logic changes in this `cancelAmpUpAnimation` expected? I.e. is it that this change fixes the issue or that changing the callsite of `cancelA...
  - _From PR #45243_

- [ ] I think the expected behavior is that the flying card should be above the challenge content and the `NEW WORD` text? Not as in this snapshot?
  - _From PR #45242_

- [ ] Can we use `assertThat(...)` for all the tests? They provide clearer error messages compared to a boolean assertion
  - _From PR #45194_

- [ ] we can still face issue because this MAC_SHERPA_DUO_SUPER_HOOK is also normal exp, which was not used here previously at all, so it was working fine
  - _From PR #45079_

- [ ] It's hard to see because of the structure of the code, but these `whileStarted` statements are nested within other `whileStarted` statements. We sh...
  - _From PR #45060_

---

## RxJava & Reactive Patterns

_RxJava/reactive programming patterns, observables, subscriptions_ • **52 patterns found**

**Confidence:** 50 High 2 Low

- [ ] Maybe define an enum type for `Country` that encapsulates this behavior. Then you could also remove the extra `ENGLISH_LOCALE_SUPPORTED_COUNTRIES` ...
  - _From PR #45266_

- [ ] I agree with Evan's suggestion here, where maybe it might be better to do something like: ```kotlin loginStateRepository.observeLoginState() .switc...
  - _From PR #45266_

- [ ] Let's try to minimize the diff in each PR if possible, e.g. avoid moving the same function call down inside the same function if this is not intent...
  - _From PR #45243_

- [ ] nit: "China English users" is a little confusing to me, maybe we can make it more clear by a longer statement like "China users learning from Engli...
  - _From PR #45139_

- [ ] Maybe add cases for mega as well
  - _From PR #45136_

---

## Experiments & A/B Testing

_Experiment setup, treatment/control groups, feature flags_ • **44 patterns found**

**Confidence:** 44 High 

- [ ] I have some concerns about how we are managing treatment records, specifically creating client side records to bypass the logged out experience.
  - _From PR #45266_

- [ ] I don't think we should be hardcoding a `CONTROL` value for the experiment when a user is logged out. Instead this should use a client-side experim...
  - _From PR #45266_

- [ ] Similarly here we should not have a treatment record state variable but instead a `flow` from an eligibility repository that handles this logic ins...
  - _From PR #45266_

- [ ] I agree with Pavan here that it seems in order to run the experiment on this class, we might need to set the treatment record. Ideally, we might re...
  - _From PR #45266_

- [ ] +1. This is the intended way to observe an experiment where we want to still progress even when the user is logged out.
  - _From PR #45266_

---

## Testing Strategy

_Unit tests, test coverage, mocking, assertions_ • **35 patterns found**

**Confidence:** 34 High 1 Low

- [ ] Looks good overall, some small comments. Thanks for adding all the test cases!
  - _From PR #45194_

- [ ] Nit: Can we add `exactly = N` as a param to the `verify`s so we assert that they are called exactly the expected number of times?
  - _From PR #45194_

- [ ] I see that some of the tests in this file ends with a VM's stream's `.test()` but we don't perform assertions or verifications. Could we do perform...
  - _From PR #45194_

- [ ] Could we do an `assertValue { }` here instead of using `.first()` so we assert the number of emissions too?
  - _From PR #45194_

- [ ] nit: `this@mockk` seems redundant that we can remove it. The same with the next line.
  - _From PR #45177_

---

## Naming & Code Clarity

_Variable/function/class naming, code readability_ • **18 patterns found**

**Confidence:** 17 High 1 Low

- [ ] What is flow? This should be more descriptive
  - _From PR #45060_

- [ ] I think the common naming for this event is `onGradedCorrect`
  - _From PR #44577_

- [ ] Same comment on naming here.
  - _From PR #44577_

- [ ] nit: I think the naming `ampUpRiveContainer` and `ampUpRiveView` might be better, since the term "overlay" might be misunderstood as a view's overlay
  - _From PR #44509_

- [ ] Understood on that the recursive clipping disable is necessary. In here, I'd still prefer not passing in the `boundaryParentId` field, but instead ...
  - _From PR #44486_

---

## UI/UX & Design

_User interface, user experience, layouts_ • **15 patterns found**

**Confidence:** 8 High 7 Low

- [ ] do we have a string resource on copycat for this? this might not account for conventions of all UI languages
  - _From PR #44486_

- [ ] I think we can disable clipping only when the graded-correct animation starts, which makes the behavioral change minimal.
  - _From PR #44486_

- [ ] Just a quick thought: if the [discussion](https://duolingo.slack.com/archives/C09JCFYN3QU/p1762509342472429) decides that we're preserving the exis...
  - _From PR #44400_

- [ ] I'd suggest simplify this logic and remove `entryAnimationComplete`, my considerations are: * In 99% cases, `onChallengeSuccess` would happen way a...
  - _From PR #44400_

- [ ] Mainly on the flowables part, if we're confirmed that the potential unexpected UI behavior will not happen, I'm good to merge this.
  - _From PR #44356_

---

## Android & Lifecycle

_Android lifecycle, Activity/Fragment management_ • **13 patterns found**

**Confidence:** 1 High 12 Low

- [ ] I don't think it's good to mark it as dismiss immediately since the user does not actually dismiss the home message. Can we add some callbacks when...
  - _From PR #45342_

- [ ] While not technically this PR, this change seems still in scope for a comment: we should not have a function like `handleUserChoiceChange` in a `fr...
  - _From PR #45060_

- [ ] +1, also finding from the rootView of activity layout may not find the correct view you want since there could be multiple fragments containing the...
  - _From PR #44486_

- [ ] Seems the overlayText is defined in the session activity layout, but I am wondering if it can defined with the indicator layout so that its positio...
  - _From PR #44486_

- [ ] Also Not a strong preference for it. A fragment itself is not a part of the view hierarchy, so we still need an ID or a view as the boundary.
  - _From PR #44486_

---

## Kotlin Idioms

_Kotlin-specific patterns, scope functions_ • **6 patterns found**

**Confidence:** 3 High 3 Low

- [ ] Could use Kotlin extension `.isVisible = true/false` instead for them.
  - _From PR #44509_

- [ ] Nit: I think it's better to add a field in the vm like ```kotlin private var keyAppearance: Appearance get() = savedStateHandle[KEY_APPEARANCE] set...
  - _From PR #41792_

- [ ] Can we simplify this as: ``` state.yearInReviewState?.yearInReviewInfo?.let { YearInReviewReportActivity.newIntent( context, it, state.yearInReview...
  - _From PR #41792_

- [ ] Memory leak and potential crash: The `postDelayed` callback is not removed when `cancelAmpUpAnimation()` is called. If the challenge is skipped or ...
  - _From PR #44509_

- [ ] Race condition bug: Rapid clicks trigger multiple concurrent bounce animations on the same views without any guard. Each animation modifies `transl...
  - _From PR #44400_

---

## Null Safety

_Null safety, nullable types, safe calls_ • **6 patterns found**

**Confidence:** 2 High 4 Low

- [ ] +1 also we shouldn't introduce null when not needed
  - _From PR #44356_

- [ ] nit: shouldn't we fallback to null as well?
  - _From PR #44353_

- [ ] I don't think it's safe to show fake data if the real data is null. Can we add another method for debug? Like other home messages provides a `obser...
  - _From PR #44109_

- [ ] I don't love this check. Would it make more sense to pass the chessXp directly instead of the entire `YearInReviewInfo` where it can be null?
  - _From PR #42015_

- [ ] Shouldn't we use `shouldShowChessPage` in here? I know we also need pass null check.
  - _From PR #42015_

---

## Code Style & Formatting

_Lint issues, code formatting, unused code_ • **4 patterns found**

**Confidence:** 1 High 3 Low

- [ ] Non-blocking but the similar comment in previous PRs, since we're having some [existing logic](https://github.com/duolingo/duolingo-android/blob/2c...
  - _From PR #45396_

- [ ] Great job! Just a few style issues left. Feel free to assign me again if they are addressed.
  - _From PR #45177_

- [ ] UiModel was recently deprecated. Is it possible to write this without using UiModel?
  - _From PR #43562_

- [ ] Replace 'juicy.R.dimen.duoSpacing32' with 'juicy.R.dimen.yir_cover_year_animate_y_distance' to use the newly added dimension resource instead of th...
  - _From PR #44108_

---

## Performance & Optimization

_Performance issues, memory leaks, optimization_ • **4 patterns found**

**Confidence:** 4 High 

- [ ] When do we clear up these references when these views are not used? I'm afraid there would be some memory leaks.
  - _From PR #44509_

- [ ] Good point! I think this is nit though since the animation is really quick and is unlikely to cause memory leak?
  - _From PR #44486_

- [ ] I understand that introducing `ViewClippingHelper` comprehensively disables clippings, though my judgement here is that this might be a bit too hea...
  - _From PR #44486_

- [ ] Hmm, so we discourage nested subscriptions since that can lead to memory leaks if the parent stream completes but not the nested ones. I think for ...
  - _From PR #43058_

---

## Coroutines & Flow

_Kotlin coroutines, Flow, suspend functions, scopes_ • **3 patterns found**

**Confidence:** 3 High 

- [ ] LGTM except the coroutine part! Feel free to assign back to me after coroutine check.
  - _From PR #43650_

- [ ] Could you please add tag `coroutine-support` tag to the pull request and assign coroutine checker to take a look?
  - _From PR #43650_

- [ ] Ok, I see how this should work, though it took a lot of inspection for me to see how. > we can cancel the flow after first non default value emissi...
  - _From PR #43650_

---

## Jetpack Compose

_Jetpack Compose UI, composables, state management_ • **2 patterns found**

**Confidence:** 2 Low

- [ ] lgtm, though I actually think it's easier if you just migrate the whole indicator to Compose
  - _From PR #44400_

- [ ] I know this might be something big to change, but do you think it's possible to implement the new screen in Compose instead of XML layout since thi...
  - _From PR #43562_

---

## Architecture & Code Structure

_Code architecture, design patterns, refactoring_ • **2 patterns found**

**Confidence:** 2 High 

- [ ] +1 it's generally a bad practice to have business logic in the view. We can create an enum class and have all the logic in the VM instead, and then...
  - _From PR #44356_

- [ ] Like this refactor 👍 I wonder if in the future, we can merge `shouldAnimateJuicyBoost`, `shouldAnimateAtomicDelight`, and `shouldAnimateAmpUp` in U...
  - _From PR #44356_

---

## Resource & Memory Management

_Resource management, cleanup, memory leaks_ • **1 patterns found**

**Confidence:** 1 Low

- [ ] Could the release be moved inside `onChallengeViewDestroyed`?
  - _From PR #44509_

---

