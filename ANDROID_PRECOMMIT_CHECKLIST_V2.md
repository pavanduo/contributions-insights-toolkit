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

- [ ] It's a better pattern to keep the same style and programmatically handle all transz changes in one place?

- [ ] We also need to bump the ff for home message of yir 2025 so we can enable it for new version?

- [ ] It's not good to exclude the new home message from the existing framework of handling home messages?

- [ ] A magic number here might harm readability a bit, an alternative would be aligning with the pattern [here](https://github?

- [ ] This is a bit overkill if there no other places sharing the same logic?

- [ ] The common naming for this event is `ongradedcorrect`?

- [ ] It's a bit anti-pattern to operate other views' attributes inside challenge indicator view?

- [ ] The naming `ampuprivecontainer` and `ampupriveview` might be better, since the term "overlay" might be misunderstood as a view's overlay?

- [ ] It's recommended to avoid merging debug-only logic into the production business logic?

- [ ] `animatetextbounce` and `animateplus1` are better at the same level, i?

- [ ] This is nit though since the animation is really quick and is unlikely to cause memory leak?

- [ ] We can disable clipping only when the graded-correct animation starts, which makes the behavioral change minimal?

- [ ] Still prefer not passing in the `boundaryparentid` field, but instead break the recursion when the parent is `elementfragment`?

- [ ] Recommend not adding this variable?

---

## Avoid (64 patterns)

- [ ] Think it's good to mark it as dismiss immediately since the user does not actually dismiss the home message?

- [ ] Think we should be hardcoding a `control` value for the experiment when a user is logged out?

- [ ] Moving the same function call down inside the same function if this is not intentional, and maybe preserve necessary comments only?

- [ ] Perform assertions or verifications?

- [ ] Using `objects`, but use injectable `singleton` class instead?

- [ ] Think we should mention the csv files in the comment because it's not in the code base and can cause confusions?

- [ ] Having helper functions in 90% of instances?

- [ ] Think you need this function?

- [ ] Nesting? `shouldbypasssuperforindiauser` is used for 3 times?

- [ ] Using the `findviewbyid` since it's banned by the lint? could it use view binding instead like other code?

- [ ] Merging debug-only logic into the production business logic?

- [ ] This magic number, maybe introduce a `header_top_elevation` in the companion object and leave a comment?

- [ ] Potential memory leak?

- [ ] Have a strong preference for this 🙏?

- [ ] Have a use for `context` here? is there any reason we would do this over just holding a list?

---

## Recommendation (42 patterns)

- [ ] Or address next week!

- [ ] Bypassing the treatment record by creating an `eligbilityrepository` that only checks the treatment record if the user is logged in?

- [ ] Try to simplify comments if possible and avoid unnecessary diff (e?

- [ ] "get"ting the list items as an immutable list and then combining them as needed since it's safer than using mutable lists?

- [ ] Either add a **todo in code** or add **a comment in pr** so the reviewing could be easier?

- [ ] This is moved to the `viewmodel` rather than left here?

- [ ] This code follows the same conventions (it also tends to match our tracking events)?

- [ ] Extracting and sharing this logic somewhere so it doesn't get out of sync?

- [ ] Not passing in the `boundaryparentid` field, but instead break the recursion when the parent is `elementfragment`?

- [ ] Not adding this variable?

- [ ] Moving this to another method to reduce the complexity here?

- [ ] Take a look at this pr? thank you!

- [ ] Adding a `viewmodel` as appropriate?

- [ ] The debug setting to fail silently with fallback so this won't have a chance of affecting real users?

- [ ] Setting visibility outside of the conditional branching so that when things change, we won't forget to hide some views?

---

## Suggestion (42 patterns)

- [ ] Keep the logic untouched?

- [ ] Add some callbacks when the activity is finished, eg, use `registerforactivityresult` like in onboarding flow.

- [ ] Use `assertthat(...)` for all the tests?

- [ ] Add `exactly = n` as a param to the `verify`s so we assert that they are called exactly the expected number of times?

- [ ] Do perform them so we know what is the expected state that the test is testing for?

- [ ] Do an `assertvalue { }` here instead of using `.first()` so we assert the number of emissions too?

- [ ] Simplify the complex branching logic and avoid nesting?

- [ ] Add some unit tests to verify the logic is not changed for control arm of our experiment?

- [ ] Import `com.duolingo.session.grading.gradingribbonbridge` and just leave the type as `gradingribbonbridge` here if possible.

- [ ] Avoid using the `findviewbyid` since it's banned by the lint?

- [ ] Store this in a var so that we could cancel the animators in the overridden `ondetachedfromwindow` function?

- [ ] Maintain a single frame layout wrapper for perf consideration.

- [ ] Avoid this magic number, maybe introduce a `header_top_elevation` in the companion object and leave a comment.

- [ ] Wait for that discussion!

- [ ] Keep the eng and product side aligned before proceeding the change!

---

## Verification (26 patterns)

- [ ] We can mock it easily when writing unit tests?

- [ ] The logic is not changed for control arm of our experiment?

- [ ] Every commit is correctly verified?

- [ ] Would always pass in `onchallengesuccess`?

- [ ] To be consistent with above?

- [ ] The feature flags are `true` here?

- [ ] Type here. we can make it a general logic for launchhomemessage?

- [ ] The flowables are subscribed when calling it?

- [ ] Public facing behavior?

- [ ] The chess section expansion behavior as intended and will pass/fail based on mega section behavior instead?

- [ ] That hindi is the second language as mentioned in the pr description?

- [ ] The bengali course ordering matches the specified requirement that hindi should follow english in the list?

- [ ] Proper disposal when the viewmodel is cleared?

- [ ] On line 95, the redundant check on line 98 should be removed?

- [ ] To properly configure all mocks that the converter depends on?

---

## Best Practice (13 patterns)

- [ ] A client-side experiment which specifically handles the logged out user case. if you don't care to run the experiment for logged out users, then?

- [ ] Injectable `singleton` class?

- [ ] Kotlin extension `.isvisible = true/false`?

- [ ] `binding.wordscontainer`?

- [ ] The same name extension method with mapper?

- [ ] Fakeexperimentsrepository?

- [ ] The existing setavailablescrolldirection?

- [ ] Infix operator `xxx to xxx`?

- [ ] `.isvisible = it.captionvisibility`?

- [ ] 'duo_five_stars_rating'?

- [ ] It uses findviewbyid which violates the duolingodenylistedapi lint rule. the project requires using view binding?

- [ ] The newly added dimension resource?

- [ ] `state.captionviewstate.captionresid`?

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
