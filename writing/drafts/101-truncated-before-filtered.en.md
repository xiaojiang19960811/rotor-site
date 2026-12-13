# Truncated Before Filtered: The Last Page Still Hides Documents

> Column: Lab Log | Collection: Engineering | Source: Enterprise knowledge-base document-list pagination truncation investigation (2026-12-13, desensitized) | Status: Drafted, coming soon

The conclusion first: reaching the last page without finding a document does not mean the document is gone. On 2026-12-13, investigating the old document list of an enterprise knowledge base turned up two layers that each truncated first and filtered second: the middle layer scanned at most 1,000 records before filtering, and the desktop plugin loaded at most 500 before building the folder tree. Documents beyond the truncation line were not deleted; they never entered the candidate set. However small the paginator's total looks, it cannot prove the list is complete.

## The scene: two truncations, stacked

The first sat in the middle layer. It pulled documents from the knowledge-base engine page by page, requesting 200 per page for at most 5 pages — a scan of at most 1,000 records. Only after deduplication did it filter by type, status, and keyword, sort, and paginate the result. The problem is the order: filtering happened after truncation. If the only document matching a keyword sat at position 1,001, the returned total could be tiny, even zero, looking like "no such document" when the truth was "never scanned that far."

The second sat in the desktop plugin. It requested documents by type, 100 per page for at most 5 pages including the first, built the folder tree from the merged set of at most 500, then filtered by folder and paginated locally. The paginator took its length from the filtered array, so page count and total were internally consistent and the UI showed no anomaly at all. A folder appearing only after record 501 lost its whole subtree from the tree.

Stacked, the two are harder to trace: the user sees the plugin's 500 cap while the middle layer keeps its own 1,000 cap. Fixing one layer leaves the other truncating; reading one layer's total says nothing about what the other dropped. Investigation has to reconcile upstream records, API totals, and UI totals separately before completeness means anything.

This is a close relative of [No. 78, "50 on the Left, 106 in Reality: A Page Count Is Not a Total"](/writing/78-page-count-is-not-total), but not the same thing: that time a page count was mistaken for a total; this time the total itself counted only the truncated subset, so the definition was wrong at the source.

## The harm: not just invisibility

Invisibility is the surface. The old folder tree, path options, and breadcrumbs all depended on the loaded document set, so unloaded meant unlisted folders. Worse, operation scope depended on the same set:

1. The delete-folder confirmation count came from the loaded set; the real deletion could cover more.
2. Sync-source prompts covered only visible documents; a synced document on the last page was absent from the prompt.
3. Comparing the library badge total with the list total first requires aligning permission, type, and folder scope, or the comparison mixes two definitions.

Truncation therefore affects not only display but "what I think I am operating on." If the number in a confirmation dialog comes from a truncated subset, the scope the user confirms is not the scope the system executes. When the full scope cannot be confirmed, the right move is to block the risky operation, not to proceed as usual.

## Regression checks: pin the boundary on the truncation line

Small samples cannot catch this. The 7 tests run on the day of the investigation all passed, with samples of 18 pagination records and 4 folder records — far from the 500 and 1,000 lines. The rework is still awaiting acceptance, and the regression checks are already listed, centered on pinning data volume to both sides of each boundary:

1. With fixed-order datasets of 499, 500, 501 and 999, 1,000, 1,001 records, verify cross-page IDs have no gaps and no duplicates.
2. Place the only subfolder and the only matching item at positions 501 and 1,001 respectively, and verify both remain visible.
3. Simulate an upstream page shorter than requested while more pages remain, duplicate pages, and mid-stream failure; check the system does not falsely report "fully loaded."
4. Check folder counts for conservation: the total should equal root-level direct count plus each level's direct count, with parent recursive counts never double-added.
5. Verify whole-folder operations with simulated data only: put a synced document solely on the last page and check the prompt, the confirmation count, and the target scope.

Item 3 is the easy one to miss: the early-stop conditions (no new items on a page, fewer than requested, cumulative count reaching the upstream total) are reasonable in themselves, but a short page does not mean there is no next page. Treating "this page was not full" as "loading is complete" is another form of silent truncation.

## Summary

Pagination should filter first and paginate second; truncating before filtering means deciding in advance who is allowed to be seen. Totals, page counts, and folder trees derived from a truncated subset prove only that the subset is self-consistent, never that it is complete. An invisible list entry cannot prove the original is lost — first find which layer drew the truncation line.
