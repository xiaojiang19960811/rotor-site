# The Frontend Moved, and the API Moved With It

> Column: Experiment Log ｜ Collection: AI Infrastructure ｜ Source: wiki/projects/xxt-ai, frontend and gateway publishing entry for the Agent platform (desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: when the frontend and the API share one gateway port, cutting over the frontend is not a frontend-only change. One cutover swaps both the pages users see and the version of the API behind them. To move only half, connect the new frontend to the currently live API first and verify it works, then replace the frontend in the target slot and restore the port to its fixed value; verify the API version and the core container identities before and after the release. A release boundary should be drawn by what traffic actually passes through, not by which repository owns the code.

## The symptom: the frontend moved, and two versions changed

The admin console of the Agent platform is published from its own frontend repository, while the old repository's release job points at a different site. The production gateway forwards the console's pages, static assets, and API requests to the same web port: opening a page, loading a static file, and calling an interface all go through this one entry point.

Under this structure, cutting frontend traffic straight to another backend slot changes more than the pages. Two things sit behind the same port, and the cutover itself does not distinguish them: the frontend goes to the new slot, and the API follows it there. The person releasing thinks only the frontend changed, when in fact both versions changed together, and the interface behavior may have shifted without anyone noticing.

That is the point of this record worth remembering: the unit of a cutover is not the repository, it is everything hanging behind the port. A separate frontend repository does not mean a separate frontend release.

## The repositories split, but the release did not

Separate frontend and backend repositories are a boundary for code organization, not for the release action. Splitting repositories settles who edits which code and who reviews which commit; a release settles where live traffic goes and which version runs there. When the two boundaries do not line up, planning a release by the code boundary misses the gateway layer entirely.

The gateway is what ties the two back together. If a release plan only says "ship the frontend to the new slot" and never says "the API will follow", the plan itself is wrong: the action it describes is not the action that actually happens.

To judge how far a release reaches, do not count the repositories it touches; count the shared points traffic passes through: a shared port, shared gateway rules, a shared deployment lock are all points of entanglement. Any one left out of the release plan will surface after the cutover as a surprise.

## The right order: connect to the live API first, then swap the slot

The release method in this record reverses the order: instead of swapping the frontend first, connect the new frontend to the currently live API first.

Connecting the new frontend to the live API means letting the new pages call the interface version that is running in production, confirming that pages and interface work together. Only after that passes, replace the frontend in the target slot and restore the port to its fixed value. Reverse the order — swap the slot first, verify later — and by the time a mismatch between the new frontend and the new slot's interface is found, both sides have already changed, so a rollback has to deal with two variables at once.

The lock is part of the same method. Frontend and backend releases share one lock in the deployment directory, so only one side can change the deployment state at a time. The lock does not guard against code conflicts; it guards against release actions overwriting each other: while the frontend is swapping slots, the backend must not swap slots too, or both actions will believe they are the only operator, and nobody will be able to say what the live state belongs to.

The fixed port matters just as much. The port may shift temporarily during a release, and it must be restored to its fixed value afterwards, or the next release and rollback will aim at a moving target. The port is the anchor of the release action; once the anchor moves, every statement about "ship it where" and "cut it back where" loses its meaning.

## Before and after the release, verify what

Verify twice, once before and once after, and verify the API version and the core container identities.

Verifying before confirms the starting point: which version the currently live API is, and whether the core containers are the expected ones. Without this step, if interface behavior changes after the release, there is no way to tell whether this release changed it or it was always like that.

Verifying after confirms the destination: whether the API version changed as expected, and whether any core container identity was swapped by accident. The cutover action itself does not guarantee "only what was intended changed"; only verification can prove what actually changed. The two verification records together are the traceable evidence of a release: which version it started from, which version it ended at, and what changed and what did not in between.

That is a different thing from checking whether the frontend pages load. A page loading only proves the page arrived; whether the interface version is right and whether the container identities changed cannot be seen from the page itself.

## Verification and boundaries

The method was verified locally: on 2026-11-26, a local gateway and container orchestration ran through the release and the rollback, and the order of connecting to the live API before swapping the slot, the shared lock, and the fixed-port restore all behaved as expected. Production onboarding is still pending acceptance: local verification passed the method itself, while the production gateway's real forwarding rules and the production containers' actual state still need to be checked again in production.

There are two boundaries. First, this record covers only the frontend's release entry; checking which version the server side runs is a separate matter: the server version has to be checked against three pieces of evidence — the gateway backends, the container image, and the release record file — and the conclusions from the two sides cannot stand in for each other. Second, this only answers "how to release the frontend without dragging the API along"; it does not answer "whether the frontend and the API should use separate ports": splitting them apart for good would be a different architecture change, outside the scope of this release method.

One line to close: the unit of a cutover is everything hanging behind the port, not the repository; connect the new frontend to the live API and verify it first, then swap the slot, restore the port, and verify the versions — the order cannot be reversed.
