# Swap Two Filenames, and the Amount Changes

> Column: Build Log ｜ Collection: Engineering ｜ Source: File-order counterexample from a risk due-diligence workbench (2026-12-23, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: given the same set of input files, a different read order must not produce a different amount. Order is an implementation detail, not a business rule. Once an amount follows the order, the deduplication logic has promoted "read first" into "wins" — a rule nobody ever approved.

## The counterexample: swapping two filenames

On 2026-12-23, a risk due-diligence workbench was tested with synthetic inputs. One folder held two bank statements for the same account with overlapping periods: a short table and a complete one. Swapping the two filenames, so the program read them in the other order, moved the inflow total from 12,000 yuan to 14,000 yuan.

A second case held too: in two invoicing detail files, the same invoice number carried two different amounts. After swapping filenames, the pre-tax total followed whichever value was read first. Whichever file came first became the conclusion.

Worse was where the warning lived. The folded detail view of the source archive showed a skip notice, saying some content had been deduplicated away; the income-verification summary layer did not show it at the same time. Whoever reads the summary sees one clean number, with no sign of what was skipped or conflicted behind it. The cleaner the number, the more easily it is taken as settled.

This is the same class of problem as [article 101, "Truncated Before Filtered"](/writing/101-truncated-before-filtered): operation order quietly changes what the result means, and the interface never says so.

## The root cause: first-come impersonating deduplication

Overlapping inputs are not themselves wrong. In real material, the same account exported twice, overlapping periods, and one invoice appearing in two detail files are all normal. The mistake is compressing three situations into one treatment:

1. Exact duplicates: the same record appears twice; dropping one copy is right.
2. Partial overlap: one file is a subset or intersection of another; the correct result is a per-record union, not taking whichever whole file arrived first. When the short table is read first, the extra part of the complete table is skipped as duplicate, and the total loses that slice.
3. Same key, different value: one invoice number, two amounts. That is not duplication; it is a conflict. A conflict has no right to be silently won by either side; it should be flagged for a human to judge.

"Keep the first read, skip the rest" works for the first case, loses numbers in the second, and hides conflicts in the third. File read order is usually decided by filenames, directory traversal, or import sequence — none of which carry business meaning. Letting it decide amounts lets filename sorting vote in place of business rules.

## The fix: decouple order from result

Three acceptance criteria were set at the time; the program had not yet been changed to meet them, so they are recorded here as the standard:

1. Normalize the set before computing: merge all inputs by per-record identity into one set, counting overlaps once, with the merged result independent of read order; only then summarize.
2. Flag same-key conflicts: same invoice number, different amount — take neither the first value nor the larger one; mark the conflict explicitly at the summary layer, and keep the mark on the total until it is resolved.
3. Carry notices to the conclusion layer: what was skipped and what conflicted must appear where the amount is presented, not only inside folded detail. Whoever sees the conclusion must see its reservations at the same time.

The acceptance test follows: a **permutation test**. The same inputs, with filenames and import order shuffled arbitrarily, must yield identical totals item by item; a constructed same-key-different-value input must report a conflict instead of producing a number. This needs no real data — synthetic inputs suffice — and it is exactly the kind most easily missed: functional tests check whether the computation is right; permutation tests check whether it stays right in another order.

## Summary

Amount systems have a plain invariant: same input set, same conclusion. Filenames, import sequence, and directory traversal order should never enter the conclusion. Deduplication handles duplicates, union handles overlap, conflict flags handle same-key-different-value; separate the three, and order exits on its own. Next time a total looks clean, ask first: read the files in another order — is this number still there?
