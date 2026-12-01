# Fixed a Month Ago. The Same Label Came Back.

> Column: Lab Log | Collection: Engineering | Source: wiki/bugs/multi-model-gateway repo-root Low integrity label blocking the frontend build (desensitized) | Status: Drafted, coming soon

The conclusion first: the same release-build failure recurred twice within a month, and the fix worked both times. But whoever set the label on the repository root was never found. A successful fix is not a solved problem: without the setter, a fix is only borrowed time, and the label can come back a third time.

## Two failures, the same label

The first was on October 30: the multi-model gateway's release build failed twice in a row at the frontend build stage, with esbuild reporting "access denied" while writing temp files. Layer-by-layer checks found the repository root carrying an explicit Low integrity label, which every file inherited, so the build process ran at low integrity and the system refused its writes and deletes of temp files. Raising the label to Medium fixed it in one pass: 1,089 modules in 33 seconds. [Article 75, "Build Denied on Permissions, but the Label Sat on the Repo Root"](/writing/75-low-label-blocked-build), covered that investigation.

The fix left one open question: who set the label was never found out. The page recorded a recurrence check: if it comes back, compare the custom access entries to locate the introducer.

The second was on November 30: the new release build showed the same symptom. The repo root again carried an explicit Low label, and the frontend directory, the build temp directory, and the esbuild copy all inherited Low. The temp directory still held esbuild leftovers dating from November 28, which means the label was set again after the successful build on November 23. The same treatment: back up the access control list first, then overwrite the label to Medium, and the inherited labels on child objects cleared along with it; the second build passed in 41.93 seconds.

The recurrence also brought one new lead: the repo root's description had gained a custom access entry that was not there before. The setter is still unknown, and no guess is offered.

## A successful fix is not a solved problem

Both fixes worked, both builds passed, both releases shipped. Judged by "can the build pass", the problem was solved twice; judged by "will the label come back", it was never solved once.

The difference is the scope of the fix. The first fix removed the label itself: the Low label on the repo root was gone, and the files that inherited it recovered. But the action that put the label there — unknown who, unknown when, unknown by what means — stayed exactly where it was. As long as that action can happen again, the label can return at any time. The recurrence proved it: the build still succeeded on November 23, leftovers were already in the temp directory by November 28, and the label was set again somewhere in those days.

So "fixed" has to be said in two layers: the first is the symptom gone and the build passing; the second is the re-offense blocked and the setter found. With only the first layer done, the status should read "fixed, not closed", not "solved". Writing an unclosed item as solved costs a from-scratch investigation at the next recurrence — and this recurrence already saved that cost, because the checklist left behind the first time meant the second diagnosis took no wrong turns.

## A recurrence is not a simple repeat

The second failure looked identical to the first, but it brought back three pieces of information the first one did not have.

First, a time window. The build succeeded on November 23 and leftovers began appearing on November 28, so the label was set again within those five days. Without that window, the search space is "everything done in the past month"; with it, the range narrows to five days.

Second, speed of treatment. The same treatment, and the second build passed in 41.93 seconds. The moment the error appeared, the first check was the repo-root label, not the temp directory or the build cache. The conclusion of the first investigation became the first step of the second.

Third, a new lead. The custom access entry that appeared in the repo root's description was not there the first time. It does not point at the setter yet, but it is a thread to keep pulling: the next time it recurs, the comparison starts with whether this record changed.

The recurrence is itself evidence: it proves the first fix covered only "remove the label", not "stop it being set again". If a pre-build check had been added after the first fix, the second failure would never have reached the "build failed" step.

## A standard for calling something fixed

1. **A fix has two layers, and one layer is not closure**: removing the current state is the first layer; blocking the re-offense is the second. While the setter is unfound, the status reads "fixed, not closed", left for the next recurrence to keep pursuing.
2. **Write open questions down, with a locating clue attached**: the "compare the custom access entries if it recurs" note left behind the first time is why the second time produced a new lead at once. That is not luck; it is the previous round's checklist doing its job.
3. **On recurrence, fix the time window before touching anything**: use the timestamps already at hand — leftover files, successful build records — to narrow "when the label was set again" to a few days. The narrower the window, the smaller the search space.
4. **Back up the scene before repairing it**: this time the access control list was saved before the label was overwritten. The scene at recurrence is the most valuable evidence there is; once repaired, it is gone.
5. **When the same fix is applied a second time, add a gate check**: check the repo root's integrity label before building, and handle a label before it can fail the build. A cheap check beats an expensive recurrence.

One line to close: a successful fix only means the symptom is gone; until the setter is found, the problem is still open — a recurrence is not a failed repeat, it is the half of the first fix that was never finished.
