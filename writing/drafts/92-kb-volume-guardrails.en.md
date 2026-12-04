# When the Knowledge Base Grows Up, Cap Its Size First

> Column: Knowledge Garden ｜ Collection: Engineering Tools ｜ Source: Knowledge-base volume limits and sustainable maintenance rules, plus the archive and lint scripts (added 2026-11-30, desensitized) ｜ Status: Drafted, coming soon

Conclusion first: what a knowledge base should fear most is not too little content, but hot-path files growing without end. The main log had accumulated five months and more than 8,000 lines, so every open meant reading all of history; three project home pages had each grown past three or four hundred lines, so changing one thing meant paging through half the file first. The fix is not periodic deletion, but size limits: past the limit, archive or split; archiving must be lossless, and the checker only warns, never blocks.

## The state of things: the main log shed more than 8,000 lines in one pass

On archiving day, the main log shed more than 8,500 lines at once, all filed by month into five archive files: the earliest two months held only a few dozen to just over a thousand lines each, the largest month held more than 3,600, and the five files totalled more than 8,300 lines. Afterward the main log was 56 KB and 502 lines, keeping only the most recent month.

The numbers themselves do not matter much. What matters is what they show: log files only ever grow, so without an exit they will sooner or later reach a size nobody wants to open. The main log exists to answer "what happened recently" quickly; once it also carries five months of history, that purpose is dead.

## Three limits: set the numbers first, then talk about action

The rules set three limits, with the numbers hard-coded in the checker:

1. Main log over 150 KB, or spanning more than one calendar month: archive by month, keep only the latest month.
2. Active page over 40 KB: move old release history and troubleshooting out into a separate history page; move independently reusable procedures out into a separate runbook page.
3. Master index over 40 KB: push full-index coverage checks down into the domain maps, so startup never reads an overlong directory.

Each limit has its own job: the first governs the timeline, the second a single page, the third navigation. The value of a limit is that the call needs no debate: past it, act; under it, leave it alone. Nothing gets split early just for looking long, and nothing waits until it cannot be opened.

## Lossless archiving: entry-count conservation is the only acceptance test

The easiest archiving mistake is turning "moved away" into "deleted". This time the archive script wrote losslessness into the process:

1. Dry-run by default: it only previews and writes nothing; only an explicit flag makes it write to disk.
2. Entries are kept verbatim: no rewriting, no merging, no reordering by time.
3. Entry-count conservation is asserted before and after: entries kept plus entries archived must equal the total before archiving; if they differ, the run refuses to execute.
4. Before writing, a scan checks for sensitive information: a private-key header or a key or token assignment, once found, rejects the whole batch rather than skipping entries one by one.
5. Archive files are excluded from the index, and their entries are collected in an auto-generated archive index block at the top of the main log: the old content is still there, it just no longer takes part in every startup index.

Of these five, the third matters most: the acceptance test for archiving is not "the main log got smaller", but "not one entry is missing". A smaller file is the result; a conserved count is the evidence.

## Splitting: when a home page exceeds the limit, history gets its own page

The same day, three project home pages were split under the second limit: each shed three to six hundred lines of old release history and version history into its own history page, leaving the home page with only current state and valid entry points.

Splitting has two places that are easy to miss:

1. What moves out must stand on its own in its new page: the history page carries its own title and note, stating which archiving pass generated it and which home page it was split from, not a pasted block with no head or tail.
2. Every in-site link pointing at a moved section must be rewritten one by one: a link that used to point at a section of the home page must now point at the matching place in the history page, or the link survives while the content behind it no longer matches, which quietly manufactures a batch of broken links.

In that same change, the knowledge map and the master index updated their entries in step: a split is never the home page's business alone; every navigation pointer aimed at it has to follow.

## Two supporting habits: append at the end, create no empty records

Beyond the limits, two habits went into the rules as well:

1. New log entries are always appended at the end of the file; inserting at the top is forbidden: a top insert pushes every old entry down, and chronological order should be expressed by position, not by rearranging on every write.
2. A repeat check with no new knowledge or evidence creates no page, no date, and no log entry: the check itself is not content, so with nothing new, write nothing.

These two govern the entrance: archiving and splitting manage the stock, appending and restraint manage the flow. Manage the stock and ignore the flow, and the limits will be broken again sooner or later.

One sentence to close: a knowledge base stays sustainable not by writing less, but by giving growth an exit: past the limit, archive or split; accept an archive only when the entry count is conserved; append entries at the end, never insert at the top.
