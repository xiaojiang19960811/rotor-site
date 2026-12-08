# The Tool Upgraded. The Config Stayed Behind.

> Column: Experiment Log ｜ Collection: AI Infrastructure ｜ Source: Multi-model gateway frontend dependency install incident record (2026-12-08, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: when a package manager's major upgrade makes a frozen install fail against the lockfile, the first instinct should not be "the lockfile is corrupt." The error message this time already stated the cause: the configuration did not match what the lockfile recorded, and the configuration field in its old location was "no longer read." The upgrade changed where the configuration is read from. The lockfile did not change, the configuration did not change — the reading rule changed. Ask where the configuration lives now before asking whether the lockfile is broken.

## What happened

While verifying a new release locally, the machine had version 11 of the package manager installed. A frozen install — install exactly from the lockfile, no changes allowed — was refused outright with a lockfile configuration mismatch error. The same code and the same lockfile installed fine in continuous integration on version 9, and the lockfile itself was version 9.

Version 9 was eventually used to complete the install, the full test suite, and the build, and the release went out normally. The published artifact was never affected; only the local frontend dependency install step broke.

## Three layers out of alignment, each fine on its own

The cause was not that any one thing was "broken." Three facts had drifted out of alignment:

1. **The configuration location changed**: version 11 no longer reads the overrides configuration from the old field in the manifest file. The overrides were still in the file, untouched — nobody reads them anymore.
2. **The lockfile did not change**: it still recorded the old overrides. The frozen install rule is "the current configuration must match what the lockfile records," so unread configuration counts as changed configuration, and the install is refused.
3. **The version was not pinned**: the repository declared no package manager version, so a machine with version 11 installed simply used version 11. It never switched back to version 9 on its own.

Each layer is reasonable on its own: a new tool version is free to change its reading rules, a lockfile's job is to faithfully record the old configuration, and leaving the version undeclared is a common choice. Together, they refuse the install. Debugging with only one layer in view easily produces the wrong conclusion.

One comparison is worth noting: the same code had always installed fine in continuous integration, because CI pinned the tool at version 9 while the local machine ran version 11. When the same code behaves differently in two places, compare the environments first, not the code. The code did not change; the tool running it did, so the evidence belongs with the tool version.

## The error message itself is the clue

This error is worth reading closely: it gave two pieces of information at once — first, that "the current overrides configuration doesn't match the value found in the lockfile," and second, that the field in the manifest file "is no longer read." The second is the cause; the first is the consequence. Following the second one reframes the question from "is the lockfile broken" to "where should the configuration be written now."

The common wrong reaction is to delete the lockfile and regenerate it. Deleting the lockfile deletes evidence: it replaces a reproducible, verified dependency set with one resolved on the spot. Once dependency versions move, reproducing the problem becomes a different problem. The lockfile is the last suspect, not the first.

## Don't write a temporary fix into a permanent rule

One more detail from the verification is worth stating separately: the same code installed on another line with version 10, which printed only a warning, raised no error, and passed tests and builds. So the ceiling on this line is "no higher than version 10," not "only version 9 works."

That is the difference between a temporary fix and a permanent rule. Installing successfully with version 9 is a fact; "version 9 is required" is an inference — and a wrong one. Writing a one-off success condition into a rule means the next person who installs version 10 and gets blocked will spend another round proving version 10 was fine all along. How wide a conclusion is written depends on how wide the evidence was measured: only versions 9 and 10 were tested, so the conclusion stops at "no higher than version 10."

## A side pitfall: don't let the tool empty the directory on reinstall

The same verification round hit one more environment limit: when the package manager tried to clear the old dependency directory, it aborted without an interactive terminal. The fix, following a no-delete principle, was to move the old directory aside and keep it, then reinstall.

On Windows, moving the old directory aside has one more detail: the dependency directory links into a central store, and after renaming, the top-level link points at the freshly installed directory. When deleting the old directory, don't use a tool that follows links, or it may delete the new content; move it to the recycle bin with the file manager, which removes only the link itself.

## Closing

When an install fails after a tool's major upgrade, ask three questions: where is the configuration written now, what does the lockfile record, and which version is actually running. If the three answers don't line up, the refusal is reasonable; deleting the lockfile and reinstalling is deleting the evidence before solving the problem.
