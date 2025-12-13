# Android Code Review Pre-Commit Checklist
**Based on 674 real code review comments from duolingo-android**

**Purpose:** Catch common review feedback BEFORE committing

---

## How to Use This Checklist

1. **Before committing**, scan through relevant categories
2. **Check items that apply** to your changes
3. **Fix issues** before pushing for review
4. **Save reviewer time** and reduce review cycles

---

## Opinion (65 patterns)

- [ ] We should update patch score to 1*2*3=6 to catch today's patch, which makes sense since this project is of high team prio?
  - _Pattern from PR #45396_

- [ ] It's a better pattern to keep the same style and programmatically handle all transz changes in one place?
  - _Pattern from PR #45396_

- [ ] We also need to bump the ff for home message of yir 2025 so we can enable it for new version?
  - _Pattern from PR #45342_

- [ ] It's not good to exclude the new home message from the existing framework of handling home messages?
  - _Pattern from PR #45342_

- [ ] A magic number here might harm readability a bit, an alternative would be aligning with the pattern [here](https://github?
  - _Pattern from PR #45242_

- [ ] This is a bit overkill if there no other places sharing the same logic?
  - _Pattern from PR #45136_

- [ ] The common naming for this event is `ongradedcorrect`?
  - _Pattern from PR #44577_

- [ ] It's a bit anti-pattern to operate other views' attributes inside challenge indicator view?
  - _Pattern from PR #44509_

- [ ] The naming `ampuprivecontainer` and `ampupriveview` might be better, since the term "overlay" might be misunderstood as a view's overlay?
  - _Pattern from PR #44509_

- [ ] It's recommended to avoid merging debug-only logic into the production business logic?
  - _Pattern from PR #44486_

- [ ] `animatetextbounce` and `animateplus1` are better at the same level, i?
  - _Pattern from PR #44486_

- [ ] This is nit though since the animation is really quick and is unlikely to cause memory leak?
  - _Pattern from PR #44486_

- [ ] We can disable clipping only when the graded-correct animation starts, which makes the behavioral change minimal?
  - _Pattern from PR #44486_

- [ ] Still prefer not passing in the `boundaryparentid` field, but instead break the recursion when the parent is `elementfragment`?
  - _Pattern from PR #44486_

- [ ] Recommend not adding this variable?
  - _Pattern from PR #44400_

---

## Avoid (64 patterns)

- [ ] Think it's good to mark it as dismiss immediately since the user does not actually dismiss the home message?
  - _Pattern from PR #45342_

- [ ] Think we should be hardcoding a `control` value for the experiment when a user is logged out?
  - _Pattern from PR #45266_

- [ ] Moving the same function call down inside the same function if this is not intentional, and maybe preserve necessary comments only?
  - _Pattern from PR #45243_

- [ ] Perform assertions or verifications?
  - _Pattern from PR #45194_

- [ ] Using `objects`, but use injectable `singleton` class instead?
  - _Pattern from PR #45138_

- [ ] Think we should mention the csv files in the comment because it's not in the code base and can cause confusions?
  - _Pattern from PR #45138_

- [ ] Having helper functions in 90% of instances?
  - _Pattern from PR #45060_

- [ ] Think you need this function?
  - _Pattern from PR #45060_

- [ ] Nesting? `shouldbypasssuperforindiauser` is used for 3 times?
  - _Pattern from PR #44853_

- [ ] Using the `findviewbyid` since it's banned by the lint? could it use view binding instead like other code?
  - _Pattern from PR #44509_

- [ ] Merging debug-only logic into the production business logic?
  - _Pattern from PR #44486_

- [ ] This magic number, maybe introduce a `header_top_elevation` in the companion object and leave a comment?
  - _Pattern from PR #44486_

- [ ] Potential memory leak?
  - _Pattern from PR #44486_

- [ ] Have a strong preference for this 🙏?
  - _Pattern from PR #44486_

- [ ] Have a use for `context` here? is there any reason we would do this over just holding a list?
  - _Pattern from PR #44356_

---

## Recommendation (42 patterns)

- [ ] Or address next week!
  - _Pattern from PR #45396_

- [ ] Bypassing the treatment record by creating an `eligbilityrepository` that only checks the treatment record if the user is logged in?
  - _Pattern from PR #45266_

- [ ] Try to simplify comments if possible and avoid unnecessary diff (e?
  - _Pattern from PR #45243_

- [ ] "get"ting the list items as an immutable list and then combining them as needed since it's safer than using mutable lists?
  - _Pattern from PR #45194_

- [ ] Either add a **todo in code** or add **a comment in pr** so the reviewing could be easier?
  - _Pattern from PR #45137_

- [ ] This is moved to the `viewmodel` rather than left here?
  - _Pattern from PR #45060_

- [ ] This code follows the same conventions (it also tends to match our tracking events)?
  - _Pattern from PR #45060_

- [ ] Extracting and sharing this logic somewhere so it doesn't get out of sync?
  - _Pattern from PR #44855_

- [ ] Not passing in the `boundaryparentid` field, but instead break the recursion when the parent is `elementfragment`?
  - _Pattern from PR #44486_

- [ ] Not adding this variable?
  - _Pattern from PR #44400_

- [ ] Moving this to another method to reduce the complexity here?
  - _Pattern from PR #44400_

- [ ] Take a look at this pr? thank you!
  - _Pattern from PR #44356_

- [ ] Adding a `viewmodel` as appropriate?
  - _Pattern from PR #44356_

- [ ] The debug setting to fail silently with fallback so this won't have a chance of affecting real users?
  - _Pattern from PR #44356_

- [ ] Setting visibility outside of the conditional branching so that when things change, we won't forget to hide some views?
  - _Pattern from PR #44356_

---

## Suggestion (42 patterns)

- [ ] Keep the logic untouched?
  - _Pattern from PR #45342_

- [ ] Add some callbacks when the activity is finished, eg, use `registerforactivityresult` like in onboarding flow.
  - _Pattern from PR #45342_

- [ ] Use `assertthat(...)` for all the tests?
  - _Pattern from PR #45194_

- [ ] Add `exactly = n` as a param to the `verify`s so we assert that they are called exactly the expected number of times?
  - _Pattern from PR #45194_

- [ ] Do perform them so we know what is the expected state that the test is testing for?
  - _Pattern from PR #45194_

- [ ] Do an `assertvalue { }` here instead of using `.first()` so we assert the number of emissions too?
  - _Pattern from PR #45194_

- [ ] Simplify the complex branching logic and avoid nesting?
  - _Pattern from PR #44853_

- [ ] Add some unit tests to verify the logic is not changed for control arm of our experiment?
  - _Pattern from PR #44853_

- [ ] Import `com.duolingo.session.grading.gradingribbonbridge` and just leave the type as `gradingribbonbridge` here if possible.
  - _Pattern from PR #44577_

- [ ] Avoid using the `findviewbyid` since it's banned by the lint?
  - _Pattern from PR #44509_

- [ ] Store this in a var so that we could cancel the animators in the overridden `ondetachedfromwindow` function?
  - _Pattern from PR #44486_

- [ ] Maintain a single frame layout wrapper for perf consideration.
  - _Pattern from PR #44486_

- [ ] Avoid this magic number, maybe introduce a `header_top_elevation` in the companion object and leave a comment.
  - _Pattern from PR #44486_

- [ ] Wait for that discussion!
  - _Pattern from PR #44400_

- [ ] Keep the eng and product side aligned before proceeding the change!
  - _Pattern from PR #44356_

---

## Verification (26 patterns)

- [ ] We can mock it easily when writing unit tests?
  - _Pattern from PR #45138_

- [ ] The logic is not changed for control arm of our experiment?
  - _Pattern from PR #44853_

- [ ] Every commit is correctly verified?
  - _Pattern from PR #44853_

- [ ] Would always pass in `onchallengesuccess`?
  - _Pattern from PR #44400_

- [ ] To be consistent with above?
  - _Pattern from PR #44356_

- [ ] The feature flags are `true` here?
  - _Pattern from PR #43794_

- [ ] Type here. we can make it a general logic for launchhomemessage?
  - _Pattern from PR #41792_

- [ ] The flowables are subscribed when calling it?
  - _Pattern from PR #41792_

- [ ] Public facing behavior?
  - _Pattern from PR #41189_

- [ ] The chess section expansion behavior as intended and will pass/fail based on mega section behavior instead?
  - _Pattern from PR #45177_

- [ ] That hindi is the second language as mentioned in the pr description?
  - _Pattern from PR #45144_

- [ ] The bengali course ordering matches the specified requirement that hindi should follow english in the list?
  - _Pattern from PR #45144_

- [ ] Proper disposal when the viewmodel is cleared?
  - _Pattern from PR #45084_

- [ ] On line 95, the redundant check on line 98 should be removed?
  - _Pattern from PR #45017_

- [ ] To properly configure all mocks that the converter depends on?
  - _Pattern from PR #44625_

---

## Best Practice (13 patterns)

- [ ] A client-side experiment which specifically handles the logged out user case. if you don't care to run the experiment for logged out users, then?
  - _Pattern from PR #45266_

- [ ] Injectable `singleton` class?
  - _Pattern from PR #45138_

- [ ] Kotlin extension `.isvisible = true/false`?
  - _Pattern from PR #44509_

- [ ] `binding.wordscontainer`?
  - _Pattern from PR #44400_

- [ ] The same name extension method with mapper?
  - _Pattern from PR #44109_

- [ ] Fakeexperimentsrepository?
  - _Pattern from PR #43650_

- [ ] The existing setavailablescrolldirection?
  - _Pattern from PR #41792_

- [ ] Infix operator `xxx to xxx`?
  - _Pattern from PR #40810_

- [ ] `.isvisible = it.captionvisibility`?
  - _Pattern from PR #40810_

- [ ] 'duo_five_stars_rating'?
  - _Pattern from PR #45060_

- [ ] It uses findviewbyid which violates the duolingodenylistedapi lint rule. the project requires using view binding?
  - _Pattern from PR #44486_

- [ ] The newly added dimension resource?
  - _Pattern from PR #44108_

- [ ] `state.captionviewstate.captionresid`?
  - _Pattern from PR #40810_

---

## Most Common Review Topics

Based on keyword frequency analysis:

- **view**: mentioned 280 times
- **experiment**: mentioned 177 times
- **test**: mentioned 119 times
- **animation**: mentioned 76 times
- **mock**: mentioned 59 times
- **flow**: mentioned 53 times
- **kotlin**: mentioned 37 times
- **null**: mentioned 32 times
- **layout**: mentioned 23 times
- **compose**: mentioned 12 times

---

## Integration Tips

### As Pre-Commit Hook

```bash
# Add to .git/hooks/pre-commit
echo "📋 Review ANDROID_PRECOMMIT_CHECKLIST.md before pushing"
```

### In PR Template

```markdown
- [ ] Reviewed pre-commit checklist
- [ ] No common review patterns found
```
