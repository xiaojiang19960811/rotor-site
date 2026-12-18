# News Is a Stream, Not a Library

> Column: Garden ｜ Collection: Engineering ｜ Source: Industry-briefing RSS and knowledge-base division discussion (2026-12-16, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: daily news should not be dumped wholesale into a knowledge base. News is **time-sensitive**; it is managed as a stream. A knowledge base manages what has settled; its unit is the entry. On 2026-12-16, deciding how a daily industry briefing should enter a team knowledge base, the division settled on this: the briefing's news layer is archived by day and distributed as a stream, and only distilled material is promoted into the settled layer. The test is one question: will anyone still look this up in three months?

## Two different lifespans

News and knowledge differ not in importance but in lifespan. A day's headline earns its value in the few days after publication: who announced what, which line it affects, whether to follow up. A month later it is mostly archaeology. A policy entry, a class of risk events, a deep-dive conclusion earn their value by being looked up afterwards: when does it take effect, how often has this happened, what was the basis for the last judgment?

Putting two lifespans in one library hurts both:

1. The library drowns in news: search results mix new and old, and settled entries sink behind the day's headlines.
2. The stream slows to library procedure: filing, deduplication, and upkeep eat the speed that made the stream useful.
3. Neither side can state its freshness: a hit might be a current conclusion or an expired snapshot, and nothing says which.

This is the same line as [No. 92, "When a Knowledge Base Grows, Set Volume Guardrails First"](/writing/92-kb-volume-guardrails): guardrails on size only work after deciding what should never enter at all.

## The division: streams deliver, libraries retain

What shipped is two layers:

1. **The news layer distributes as a stream**: the briefing emits two feeds, one per issue for people, one per item with tags for systems to subscribe to. Generation rides the daily deploy and updates itself; nobody has to remember to send it.
2. **The settled layer is maintained as entries**: policies, risk events, deep dives, and research are what enter the library, each with a source and a date, each re-checkable. By that evening the policy library held 64 entries and the risk-event library 120, every one distilled item by item from the stream, none bulk-copied.
3. **Promotion passes one judgment**: whether an item is worth distilling depends on whether it will still be looked up in three months. If yes, it becomes an entry. If no, it stays in the stream, archived by day.

The second layer is not a backup of the first. The stream is the original text in time order; the library is judgment in distilled structure. Importing the whole stream into the library does not produce a knowledge base. It produces a news pile with a different interface.

## A calendar is the bridge

That same evening a policy-calendar page went live, sitting exactly between the layers: its data comes from the settled policy library, its shape is stream-like reminding. Coming into effect, open for comment, recently published, each anchored to its own date: effective date, feedback deadline, publication date. One anchor per group, so a glance tells the reader what question each card answers.

The page tested a hunch: what colleagues usually need is not "what is in the library" but "which date do I need to act by". Build lookup before push; verify demand before productizing. The resource stays personally maintained until the direction is proven.

## The unverified step

One item stayed unverified: whether the team knowledge base actually supports subscription import, whether a full import deduplicates, and whether tags survive. The order matters: build the stream's outlet first, then test the library's inlet. If the test fails, the stream still works and the settled layer still grows by distillation. The trade-off matches [No. 102, "One Question, One Session Owner"](/writing/102-one-question-one-session-owner): entry points may be many, but the home is one. News lives in the stream; knowledge lives in the library.

## Summary

News is a stream, knowledge is a library, and between them sits one act of distillation: will anyone look this up in three months? The stream makes information arrive on time; the library makes judgments survive re-checking. Mix the two and both get worse.
