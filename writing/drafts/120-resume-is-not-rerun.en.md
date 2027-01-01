# Resuming Is Not Rerunning: Restore the Scope, Not the Memory

> Column: Garden ｜ Collection: Engineering ｜ Source: due-diligence workbench design for resuming company-information queries after quota ran out (2026-12-31, desensitized) ｜ Status: drafted, coming soon

The conclusion first: when a batch of pay-per-query lookups stops midway because the quota ran out, the easiest mistake in recovery is telling the model to "continue from where you left off." What the model remembers is the gist of a conversation, not how far the queries got. On 2026-12-31 we set one rule for resuming in the due-diligence workbench: restore the original scope and the receipts already in hand, not the memory. The system rebuilds the pending list from the original session, the original selection, and the insufficient-quota receipt; a person checks it, sends it manually, and work continues from the interrupted item. What was already queried is skipped on receipt evidence; what was not finished is never filled in from impression.

## Two different actions: extra lookup and resume

The two buttons look alike and mean entirely different things. "Look up one more layer" is a fresh, active query: name a company, fetch its direct relationships, scope decided by the person on the spot. "Resume unfinished items" settles an old account: the scope was fixed when the previous round was selected, and resuming may neither widen nor narrow it. Merging the two into one "query again" produces duplicate charges and scope drift at the same time: what was checked gets checked again, what was never selected gets swept in, and neither the bill nor the workpaper reconciles.

So the first step of resuming is not sending requests, it is rebuilding the list: what the previous round selected, which items already hold valid receipts, which item the quota cutoff interrupted, and which were never sent. The list goes to a person first; only after they verify it and send it manually in the original session does the system proceed from the interrupted item. Automatic resumption sounds convenient, but every call in a metered query spends money, and leaving the send action to a person is the last confirmation gate.

## Skipping what is done rests on receipts, not impressions

Deduplication rests on the receipts themselves. Client and host share one query plan and compare item by item by object, method, and pagination cursor: a valid receipt from the same source is skipped outright, including the kind that explicitly returned "no records." No records is also a conclusion already paid for; querying again only buys the same emptiness twice.

The list is not static either. New pages appearing during the resume, or new branches unfolding inside the original scope, update the list; but the boundary of those updates is still the original scope, and branches beyond the original selection do not enter it. Quota is checked again before each call, and if it runs out again the process stops in place and waits for the next resume, rather than firing off the remaining requests and hoping. In-flight requests cannot be recalled; only the unsent ones can be held, and the design must say so instead of pretending interruption is instantaneous.

This is the same discipline as [No. 100, "Polling Should Not Reissue Tickets: A 429 Postmortem"](/writing/100-polling-should-not-reissue-tickets): retries and resumes must first answer "which steps actually succeeded last time," and if that cannot be answered, nothing moves.

## Receipts from a cancelled round: prevent duplicates, never auto-file

There is an intermediate state: a round was cancelled, yet a few of its queries had already returned successfully. Those receipts have exactly one use: the next resume skips on their evidence, avoiding duplicate calls and duplicate charges. But they do not enter the workpaper automatically. The reason is simple: filing must pass identity, version, and deduplication checks, and a cancelled round never completed the batch backfill of a normal ending. Saving money and filing are two different things: a receipt can prove "this money was spent," not "this relationship has been verified."

A normally finished round is the opposite: valid relationships backfill in batch under the same identity, version, and deduplication checks, the portion already backed by evidence is saved first, and unfinished objects are marked as such on the graph, never conflated with "checked, nothing found."

## If the original session is gone, progress must not be inferred

The most restrained rule sits at the boundary: when the original session is missing, progress must not be inferred from text the model generated. The model saying "most of it is checked" in conversation is narration, not a ledger; using narration as the resume point causes both missed and repeated queries, with no way to reconcile afterward. With no saved version yet, the only fallback is the most recent query session in the current window; if even that is absent, select from scratch honestly. One extra confirmation is cheaper than fabricating a breakpoint.

The cost of this rule is explicit: occasionally the selection has to be walked again. What it buys is an auditable resume: every skip and every re-query points to a receipt or a selection, never to a sentence from the model.

## Verification boundary

This resume design was verified offline on 2026-12-31: duplicate interception, pagination, a second interruption, and batch backfill all ran against a simulated service, with existing receipts reviewed read-only. No real paid query was issued, so the interaction with the service at the moment real quota runs out remains unverified territory, stated here rather than dressed up as a launched conclusion.

## Summary

Resuming is restoring an auditable account: the original scope sets the boundary, existing receipts set the skips, quota checks set the stopping point, and manual sending sets the responsibility. The model may help narrate, but a breakpoint can only be proven by a receipt. Restore the scope, not the memory.
