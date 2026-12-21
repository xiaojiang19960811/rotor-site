# Listing, Creating, Moving: Three Different Folder Permissions

> Column: Garden ｜ Collection: Engineering ｜ Source: Shared-folder permissions and archiving contract for an enterprise knowledge base (2026-12-21, local development, not released) ｜ Status: Drafted · Coming soon

The conclusion first: a shared knowledge base's folder tree looks like one feature, but permission-wise it is three actions. The contract set on 2026-12-21 for shared folders in an enterprise knowledge base: listing folders takes read permission, creating and renaming take manage permission, and moving documents in bulk takes write permission. Three permissions match three kinds of consequence; merge them into one "can operate on folders" switch and sooner or later one side is too loose and the other too tight.

## Split Permissions by Action, Because Consequences Differ

Listing is looking: it exposes structure and changes nothing, so read permission is enough. Creating and renaming change structure: folder names are navigation shared by the whole library, and one rename shifts everyone's finding path, so it takes manage permission. Moving documents changes placement: the document itself is unchanged, but where it appears and who stumbles onto it has changed, so it takes write permission, only within the same library, at most 200 documents per batch after deduplication.

This split sits on a different layer from [article 33, "Multi-Space Permissions: Intersection, Not Union"](/writing/33-permission-intersection): that one is about how a person's effective permission is computed; this one is about which permission level an action must ask for. Both layers have to be right, or someone with read access renames folders for the whole library, or an admin gets blocked moving a single document. The lesson of [article 80, "The Menu Granted Access. The API Still Said 403."](/writing/80-rbac-mapping-drift-403) holds here too: when new actions ship, the permission registry must keep up, and if an old client's resource allowlist lacks these four new actions, the interface should treat them as nonexistent.

## Omitted and Empty Are Two Different Meanings

The easiest part of the folder contract to get wrong is not permissions but filter semantics:

1. Omit the folder filter: search the whole library, any folder.
2. Pass an empty string: only documents in the root.
3. Pass a specific folder: only that folder's own level, and the count covers only that level, not subfolders.

Omitted and empty get casually merged into "not provided" in many APIs, but here they are two different questions: "what does the library hold" and "what sits in the root". Merging them means the root can never be queried exactly, or a whole-library query silently narrows to the root. Semantics like this must be fixed in the contract and implemented identically on every side, not guessed per client.

## Decide Who Owns an Empty Folder

The folder tree has an ownership question: where does a folder with no documents live? The split this time: empty folders are kept by the control plane, while paths of existing documents stay with the native storage. The reasoning is direct: document paths are storage's fact, and the control plane should not copy them and reconcile against the copy; but an empty folder has no carrier in storage, and unstored it vanishes on refresh. Two sources of truth, each owning a stretch, with the boundary written into the contract instead of argued over when reconciliation fails.

Likewise, synced material that needs reclassification should be adjusted at the source, not moved by hand inside the library: the next sync overwrites by source structure, and a manual move only postpones the conflict to sync day. Approval must check two things: whether the target library is right and whether the archiving result is right. What gets approved is not a click but a landing spot.

## Moving and Async Parsing Fight Each Other

The last detail comes from the storage layer: a document moved while async parsing is in flight can be overwritten when parsing finishes and saves the old object, quietly returning it to its original folder. The fix is an isolation regression at the storage layer proving an old object's save cannot overwrite a new placement. This class of bug is silent in the interface: the user clearly moved it, and a while later it moved itself back. Whenever an operation succeeds and later undoes itself, suspect an async task writing from a stale snapshot before suspecting the user's memory.

Submission and approval must also distinguish two kinds of "put it in the root": inheriting the parent placement, and explicitly rooting it. One is no statement, the other is a statement; recording them as the same thing means explicitly rooted documents get carried along when the parent structure changes later.

## Summary

The shared-folder contract compresses to four lines: permissions split by action, not by page; omitted and empty are two meanings; empty folders and document paths have different owners; an async save must not overwrite a move that just happened. The folder tree is the least conspicuous feature in a knowledge base, but it touches permissions, semantics, ownership, and concurrency at once, which earns it a contract before code. One status note: this contract is local development, not yet released, and full integration acceptance is unfinished; this article records the judgment, not a launch conclusion.
