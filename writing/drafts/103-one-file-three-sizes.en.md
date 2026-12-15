# One File, Three Sizes

> Column: Garden | Collection: Engineering | Source: Enterprise knowledge-base raw-file usage and ownership-space acceptance (2026-12-11, desensitized) | Status: Drafted, coming soon

The conclusion first: before setting a quota on knowledge-base space, the first question is not how high the limit should be, but what "size" means. One file has at least three sizes, and picking the wrong one makes every later reconciliation fail. In the acceptance on 2026-12-11, the definition chosen was raw bytes: 18 documents totaling 283,645 bytes, matched item by item against the source, unchanged after a second sync. A quota's credibility does not come from the number on screen; it comes from whether the definition can be recomputed independently.

## The scene: stuck on the definition before the quota

Some documents in an enterprise knowledge base sync in from a code repository. Synced documents occupy space, space needs a quota, and a quota needs metering. The problem is that the thing being metered is not unique:

| Definition | What it counts | What it answers |
| --- | --- | --- |
| Raw bytes | Bytes before decoding, keeping BOM, line breaks, and whitespace | How much quota this file uses |
| Engine storage size | How much room the document takes inside the search engine | What the engine's storage costs |
| Processed body bytes | Bytes of the body after manual material is processed | How much searchable content there is |

All three sizes are real, and none of them are equal. The engine chunks and indexes, so its storage volume moves with its implementation; the body is processed, formatting and whitespace stripped, so its byte count only shrinks. Use any one of them as the quota and another for reconciliation, and the difference can never be explained. In the end someone adjusts the books by hand to make the numbers meet.

## Why raw bytes: the source can recompute them

There is one reason to choose raw bytes: the value is already determined at the source and depends on no downstream layer. Whatever the file is in the repository, that is its byte count, and anyone holding the same source file computes the same number. An engine upgrade, a chunking change, or a new body-processing rule should not quietly raise or lower a user's quota.

The registration design follows from that, in three steps:

1. Reserve: record the raw size and reserve the usage during sync, so no document lands before its bill does.
2. Bind: once the document is stored, bind the usage to that document, and release it against the same entry.
3. Idempotent backfill: documents that already exist are registered by their engine ID, so a repeated sync never double-counts.

The ledger registers by knowledge-base resource and a stable write key, updating the library-level byte snapshot in the same transaction. One easily missed rule: when a sync source's configuration is removed, documents already retained keep occupying space. The source being gone does not mean the document is gone; the bill follows the document, not the configuration. It is the same principle as [article 23, "The Cache Billing Trap"](/writing/23-cache-billing-trap): define the accounts separately first, then do arithmetic.

## Acceptance evidence: matching once is not enough

The acceptance used a set of engineering-standard documents, 18 in total. The check was item by item: 18 paths, each document's source identifier, each document's raw bytes, all matching the source, for a total of 283,645 bytes. The ledger and detail page showed 277.0 KB, with exact usage and space used both at 283,645 bytes: the display value and the exact value convert into each other instead of being two separately computed numbers.

The second run mattered more. Thirty-four seconds after formal registration, a sync ran again and still produced 18 unique documents and 283,645 bytes, with no extra charge for running twice. What metering systems should fear is not being wrong once, but growing a little on every rerun: syncs retry, backfill, and resume from breakpoints, so idempotency is not an optimization. It is the precondition for metering to mean anything.

## Ownership moves: space used follows ownership

A quota has another half: whose account the usage sits on. Space used is aggregated by resource ownership, so when a knowledge base moves from one space to another, its usage moves with it. Four things are checked before the move:

1. Permissions on both ends: whether both sides may perform the operation.
2. Personal-space ownership: whether the library's ownership type may enter the target space.
3. Name conflicts: whether the target space already has a library with the same name.
4. Target capacity: whether the move would exceed the quota.

During the move, documents and sync sources keep their original identifiers instead of becoming new documents in a new space; scheduled sync tasks keep running with the original registrant's actual permissions, so a move never quietly widens access. The acceptance kept its boundary explicit: real migration logic was tested on isolated data, while in production only the target-space selector was checked and the operation cancelled. The migration logic was verified without experimenting on production data, and the scope of that conclusion is stated plainly.

## The test: define first, then meter

Before adding quotas or metering to any system, answer four questions:

1. What is being metered? Does it have a determined value at the source, and can it be recomputed independently?
2. What are the neighboring definitions? Storage size, body size, and raw size need separate names; they may not share one word, "size".
3. Does a rerun double-count? Sync, retry, and backfill must be idempotent; after the second run the number must not change.
4. Where does the bill go when ownership changes? Usage follows the resource, permissions follow the person, and the two lines must not mix.

## Summary

A quota is not a limit number. It is a definition plus a ledger. Choose the definition the source can recompute, make the ledger rerun-proof and movable with ownership, and only then is the number on screen worth trusting.
