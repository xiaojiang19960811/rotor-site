# The Slot Was Right. The Version Was Stale.

> Column: Lab Log | Collection: AI Infrastructure | Source: wiki/projects/xxt-ai, tracing the production version of the Agent platform server (desensitized) | Status: Drafted, pending release

The conclusion first: to find out which version is actually running in production, checking the slot is not enough. In one verification, all three gateway backends pointed at the blue slot, and the slot record matched the routing — yet the running container's image commit was several hours older than the branch head. Worse, the deployment directory still held an identity-auth entry-point source file that the branch did not have. A correct slot only proves traffic went to the right place; it does not prove the right version is running there. The version has to be checked separately: gateway backends, the container image and its start time, and the full commit and write time in the version record file. Only when all three agree does the answer count.

## The symptom: three pieces of evidence, three stories

On 2026-11-26, verifying the Agent platform server on the production host produced this timeline: the release manifest recorded 11:12:47 Beijing time, the blue slot's API container started at 11:13:56, and its image commit was `c1d98e3`. But at 08:55:36 that same morning, the server repository's main branch was already at `238ead1`. Less than three hours apart, and the commits did not match.

There was more than one disagreement. At the time, the code repository could not fetch objects by the full production commit hash, so that end of the story temporarily went silent. Meanwhile, the deployment directory still contained an identity-auth entry-point source file that main did not have. In other words, what was running live was neither the main-branch head nor entirely a known old version: it had code that main did not.

At 17:31, a fresh fetch showed main had fast-forwarded to `92e49b2`, and the version tool confirmed `c1d98e3` was its ancestor. Only then did the production commit's origin close: it was genuinely a point in main's history, just older than that morning's head. The slot and the routing were never wrong. What was wrong was the assumption that "the slot is right, so the version must be right."

## The version has three sources, each telling its own story

This verification produced three kinds of "version." The routing version only describes where traffic goes: which slot the gateway sends requests to, which slot the slot record names. Its answer was "the blue slot" — correct, but silent about what runs inside the slot. The repository version describes the latest state of the repository: the main-branch head changed its answer three times in one day — `238ead1` in the morning, `92e49b2` in the afternoon — while production was actually running the older `c1d98e3`. Treating the branch head as the production version is treating "latest" as "deployed." The deployment version describes what is actually running live: the image the container really uses, the full commit and write time in the version record file. It is the hardest to get hold of at once, but only it can reveal that the version lagged by several hours and that the branch was missing a piece of source.

Trusting any one of them gives a partial conclusion: trust routing and you say "it cut over, no problem"; trust the branch head and you say "production is already the latest." Each of the three is partly right; only together do they make one complete verification.

## Checking a version means checking three pieces of evidence

To pin down the version at release time, verify these three in order: the gateway backends, the running container's image and start time, and the full commit and write time in the version record file.

The gateway backends confirm which slot the traffic reached; the container image confirms which commit runs in that slot, and the start time confirms whether this container was started by this release; the version record file confirms which commit the deployment action wrote down, and when. Their times and commit hashes have to corroborate each other: manifest 11:12:47, container started 11:13:56, image `c1d98e3` — only then does the chain close.

Any single one leaves a gap: the container image alone cannot tell you whether traffic really entered that slot; the gateway backends alone cannot tell you how old the version in the slot is; the version record file alone cannot tell you whether it records a plan or reality. If any of the three disagrees, stop and resolve the disagreement first instead of picking the answer you like.

During this verification, the code repository was at one point unable to fetch objects by the full commit hash: a repository is not always an available witness. When it goes silent, the source in the deployment directory and the container inspection results are the evidence that remains.

## The branch head is not the version — don't let it overwrite production

The lesson most worth keeping from this is the order of operations when version sources disagree: compare the commit history with the deployed source before deciding whether to touch production, and never overwrite a production-only change with the branch head.

The identity-auth entry-point source in the deployment directory is the reason. Had someone seen "production is older than the branch head" and redeployed from the head, that source would have been wiped out — and the person wiping it would not even have known it existed. A production-only change is not necessarily a good change: it may be an unmerged fix, a temporary workaround patch, or leftover residue long past cleaning. But before it is understood, it is first a real piece of code, and overwriting it deletes a change with no backup.

The correct order is the reverse: first confirm where the production commit sits in main's history, then compare the deployed source against main, and only then decide whether to merge, roll back, or keep it. Here, `c1d98e3` was confirmed as an ancestor of `92e49b2`; once the origin closed, the lag changed from "unknown version" to "a known old version," and only then did further action have a basis.

## Code sync and database upgrade are verified separately

One more disagreement trailed the verification: at 17:31, after main had finished syncing, the database migration record still had 4 items pending against main. The code had arrived; the database had not caught up.

These are two different kinds of "sync": code sync is how far the repository's commits have reached, and database upgrade is how far the migration record has executed. One can be done while the other is still queued. Verifying them together yields only a vague "basically synced," and the 4 pending migrations hide inside that vagueness. Verify them separately: code against commit history, database against the migration record. Only when each side closes on its own does sync count as complete.

## Verification and boundaries

The conclusions of this review come from the same day's verification records: gateway backends, container inspection results, the release manifest, the version record file, and the code repository's commit history — original records from the day itself, not later inference.

There are two boundaries. First, this verification covered the server; the frontend and gateway releases that same day went through a different path, and version verification for those two release channels is outside this scope. Second, the verification only answered "which version is running live," not "whether that version should be running live": whether the stale version carries known issues, and whether the source that the branch lacks should be kept, each needs a separate judgment.

One line to close: the slot only decides where traffic goes; the version is decided by whether three pieces of evidence agree. The branch head is the repository's latest state, not production's current state.
