# Same Version, Two Binaries: Match the Commit First

> Column: Lab Log | Collection: Engineering Tools | Source: Dual-client release tagging rules (2026-12-10, desensitized) | Status: Drafted · Coming soon

The conclusion first: the same version number can point at two different builds. When a desktop client ships two platforms under one shared version tag, the version number is only a name; what decides whether the two binaries are the same code is the commit. Before building, check three places: the commit the tag points to, the commit on the release branch, and the commit stamped into each artifact. Build only when all three agree; if they don't, stop instead of building first and asking later.

## What Happened

A desktop client ships two platforms at once, both under the same version tag. In a dual-platform release on 2026-12-10, the team verified the remote tag as the rules require: the commit the tag resolved to matched the commit recorded on the release branch, and only then was the build handed over. At handover the build was still running, and the artifact provenance and the public acceptance results for both platforms were still pending: passing the check only means "building may start", not "released and verified".

An earlier dual-platform release went through the same check: the commit the remote tag pointed to matched the record, both platforms were built from that one commit, and the acceptance result for each platform was recorded separately. The rule was written down so that "the same version" is verifiable every time, instead of trusting memory that two platforms are one codebase.

## Why the Version Number Is Not Enough

A version number is a name chosen by a person; a commit is the fingerprint of the code itself.

A name can repeat, can be mistyped, can be attached to an old commit and moved to a new one: identical version numbers only prove two artifacts share a name. A commit is determined by content: the same commit always means the same code, and different commits always mean different code. When two platforms share one tag, there is only one thing to confirm: whether the commit the tag points to is the commit on the release branch that is meant to ship.

Building on the version number alone assumes "same name means same code". That assumption rarely breaks a single-platform release, because one platform, one build, one pipeline leaves nowhere for a mismatch to hide. A dual-platform release turns the pipeline into two: two build environments, two packagings, two uploads. If either platform picks the wrong commit, the version number raises no alarm.

## Three Checks

The rule has three steps, and each step compares one pair of commits:

1. **Before tagging, record the commit**: on a clean release-branch worktree, record the full commit, create an annotated tag on that commit, note the source branch in the tag message, and push it to the remote. A tag is not thrown on casually: the message must record where it came from, so the tag can later be traced back to its branch and its release.
2. **After tagging, verify against the remote**: ask the remote which commit the tag resolves to, and compare it with the one recorded in step one. If the remote returns no target commit, or a commit that doesn't match, stop and check the version and the branch; do not build first. An existing tag may only be reused when its commit matches; a mismatch means that tag does not belong to this release.
3. **After building, verify against the artifacts**: both platforms of the same version are built from the one commit the tag points to; before upload, check the source commit stamped into each artifact against the commit the remote tag resolves to. After release, record the public acceptance result for each platform separately, never sharing one conclusion between them.

Each step owns one stretch of the chain: step one owns "was the tag created correctly", step two owns "does the remote recognize this tag", step three owns "were the artifacts built from this tag". Skip any step and the chain keeps a link nobody verified.

## Four Traps Worth Naming

1. **A tag that only exists locally**: tagging locally and building from the local tag means the remote cannot see the tag at all, so step two never happened. The tag must be pushed to the remote before there is anything to verify against.
2. **Each platform picking its own commit**: two build environments each taking the branch head look like they both used "the latest code", but they may be two different commits. Same version number, different code, and the problem only surfaces in users' hands.
3. **Verifying only one platform**: passing one platform does not clear the other. Two platforms are two pipelines, and acceptance conclusions cannot be shared: record each platform's result separately after release.
4. **Treating "check passed" as "release done"**: passing the check only clears the build to start. Checked, built, and verified are three different things; write down which step was reached, and don't let an earlier step vouch for a later one.

## In Short

When two platforms share one version tag, the version number is only a name; the commit is the evidence. Match the tag against the branch before building, match the stamped commit inside each artifact after building, and record each platform's acceptance result separately after release. Only when all three agree is this version really one codebase.
