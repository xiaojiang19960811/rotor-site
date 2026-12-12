# Polling Should Not Reissue Tickets: A 429, Traced

> Column: Engineering Log | Collection: Engineering Tools | Source: Enterprise knowledge-base sync ticket-exchange rate limiting (2026-12-11, desensitized) | Status: Drafted · Coming soon

The conclusion first: when a sync job stalls, look at what it is waiting for, then at what it does on the side while waiting. In an enterprise knowledge-base sync on 2026-12-11, 18 documents got to the fourth one before returning a 429. The document itself had not failed to write — the fourth was already stored and finished indexing shortly after. What got rate-limited was the service-ticket exchange happening over and over during the wait for indexing. Polling was supposed to only watch progress, but it also refreshed the ticket cache on the side, so the longer the wait, the more exchanges, until the gateway limit was hit.

## The scene: the write did not fail, the wait did

The sync runs in three stages: write the document into the knowledge base, wait for indexing to finish, then confirm the document counts. When the fault hit, the first 3 documents were recorded and the fourth was already written. The main path was intact; the break was in the confirmation stage.

Reading only the sync service's error makes the 429 look like the knowledge-base engine refusing writes. The gateway log told a different story: the 429 came from the ticket-exchange endpoint. Before each poll of indexing status, the sync service refreshes a management authorization snapshot from the control plane. Refreshing that snapshot needs a service ticket, and the old implementation passed the same "refresh" flag to the ticket cache. The cache therefore treated the ticket as needing refresh too, and every poll exchanged a new one.

The rate limit itself is not harsh: counted per source address within a single process, 20 exchanges allowed per 5 minutes. Normal sync never comes close. The problem is that polling frequency multiplied by one exchange per poll turns a low-frequency action into a high-frequency one. The quota of 20 was not consumed by workload; it was consumed by waiting.

This is the same class of problem as [article 52, "One Message, Two Bills: Auxiliary Requests Are Requests Too"](/writing/52-auxiliary-request-counts): side actions are requests too, they enter rate limits and bills, only nobody counts them in peacetime.

## Root cause: one flag governing two things

The word "refresh" meant two different things here:

1. Refresh the authorization snapshot: every check must see the latest permissions. That is a security requirement and cannot be skipped.
2. Refresh the service ticket: a ticket can be reused within its validity. That is the cache's whole job.

The old implementation controlled both with one flag, mistranslating "permissions must be fresh" into "the ticket must be fresh too." Permission freshness and ticket freshness are independent quantities: the first decides whether you may act, the second only proves who you are. Binding them together buys no extra security, while the cost grows linearly with the number of polls.

This coupling is hard to spot in code because it never errors, never slows anything down, and every single call is correct. Only when the caller enters high-frequency polling does the amplification show. In review it is worth one extra question: what exactly does this flag refresh, and does its reach cross the layer it is meant to govern?

## The fix: keep the checks, reuse the ticket

The fix did not touch the security stance; it only separated the two things:

1. Per-check permission verification stays; every poll still refreshes the authorization snapshot.
2. A ticket within its validity is reused directly instead of being re-exchanged on every poll.
3. Concurrent exchanges are merged into one, so parallel callers do not surge the exchange endpoint together.
4. Only when the snapshot endpoint explicitly rejects the ticket does the client renew it and retry once; the retry is bounded, never an open loop.

The fourth point is a fallback, not the main path: a rejected ticket really has expired, and renewal is then necessary. But placing renewal after rejection instead of before every call drops the exchange rate from "as often as polling" back to "as often as ticket lifetime."

The sync side also gained recovery semantics: on failure it records the file path and a safe error summary, and on resume it reuses documents already uploaded instead of re-sending from scratch. A failure in the waiting stage should not make finished work run again as an escort.

## Verification: local green is not enough, production reconciliation is

After 20 local tests passed, the fix re-ran the whole batch in production: on 2026-12-11 at 13:12 all 18 documents completed, file paths matching the source commit exactly, 18 unique document IDs. The originally stuck fourth document reused its ID; no duplicates were created. Only then was the 429 closed: not "no longer erroring," but the whole batch reconciling.

That batch later became the evaluation corpus for [article 99, "Measure Recall Before Tuning It: A Knowledge-Base Evaluation Baseline"](/writing/99-recall-baseline-before-tuning). Sync first delivers the data intact; only then does evaluation have something to measure. The order cannot be reversed.

## In short

Polling is waiting, not working, and everything done on the side during the wait gets amplified by polling frequency. Refreshing permissions and refreshing tickets are two different things; separate the flags, let each cache mind its own layer, and a 429 will not grow out of the waiting itself.
