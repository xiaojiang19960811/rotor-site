# One Question, One Session Owner

> Column: Garden | Collection: Agents & Digital Humans | Source: Enterprise knowledge-base plugin Q&A entry product decision (2026-12-14, desensitized) | Status: Drafted, coming soon

The conclusion first: a working Q&A had already been built inside the knowledge-base plugin, and it was still dropped. On 2026-12-14 the design changed twice in one day and settled here: the plugin keeps only the question entry point, document search, and knowledge management; submitting a question creates a native session in the desktop agent host's default workspace and asks there directly, with no answer generated inside the plugin first. The reason fits in one sentence: do not maintain two Q&A interfaces. One question should have one session owner, and that owner should be the host, not the plugin.

## The scene: narrowed twice in one day

The morning design was already narrowing. The plugin would open on a Q&A home page, knowledge management would stay a separate entry, one-off queries would not create the plugin's own history, and multi-turn discussion would hand back to the host's main session. The source checked at that point proved only the retrieval base: searching within selected libraries and reading citations. Generative Q&A and session handoff were not yet proven.

By afternoon, the in-plugin Q&A source was on record: filter retrieval results to valid items inside the selected scope, take at most 6 excerpts, generate with the host's default model, require answers grounded in the excerpts with citations, and return the answer only after citation numbers validate. No basis, timeout, or invalid citations fall back to retrieval results or a notice. The front end had streaming-preview polling, request timeouts, an overall deadline, and cancel cleanup; test cases covered citation validation and terminating tasks on cancel, identity change, and controller disposal.

Then the design narrowed again, harder: the current design replaces the same-day "quick answer in the plugin, deep discussion moves to the main session" plan, and questions go straight into a native host session. The old implementation stays as development evidence, not as the implementation basis for the current design; the new design itself does not claim to be implemented or accepted.

## Why two Q&As cost so much: not the input box

An input box is cheap. A Q&A is expensive. The source list above is the bill:

1. Retrieval filtering and excerpt limits need a defined scope, or answers lose their basis.
2. Citations need numbering and validation; invalid ones must be detected and fall back.
3. Streaming needs polling, timeouts, and cancellation; identity changes and view disposal must terminate tasks.
4. Model selection must track the host; when the host changes its default, the plugin copy must decide whether to follow.
5. History must be stored, listed, and deleted, and explained against the host's history: which is which.

The host's main session already answers every one of these. Building them again in the plugin means answering the same questions twice, and the two answers drift apart: cancel works here but not there, citations are clickable here but not there. Users get confused first; maintainers pay later. It is the same principle as [article 67, "Taking Over a Slot Means Taking Over Its Full Cost"](/writing/67-slot-takeover-inherits-the-cost): taking over a surface means taking over all the state behind it.

"Quick answer" sounds like saving one page jump. In fact it creates a new session owner. The line between a simple question and a deep discussion will not hold either: when the user asks a follow-up, does it continue in the plugin, or does the context move to the main session? Every time that line is defended, another piece of handoff logic appears; stop defending it, and the plugin grows into a second chat product.

## The split: entry to the plugin, session to the host

After narrowing, the split is clean:

1. The entry point belongs to the plugin: users ask inside the knowledge base's context, without switching elsewhere to frame the question.
2. The session belongs to the host: submitting creates a native session, and history, streaming, cancellation, and model choice all use the host's one implementation.
3. Document search stays in the plugin: finding documents is deterministic lookup, the result is a list, and no session is needed to carry it.
4. Knowledge management stays separate: managing libraries and asking questions are two mindsets, not one interface.

One easily missed detail: the host's native input can select knowledge libraries, and the selected scope constrains that session's retrieval without becoming a global setting for other sessions; users can inspect answer sources. Scope bound to the session, not globally, means two sessions can search different libraries without contaminating each other; a new session chooses again instead of silently inheriting the last choice. A global setting saves one click and charges it back as debugging: every session must first confirm which library it is actually searching.

## The test: who owns this first

Before adding AI features to a plugin, answer three questions:

1. Does this interaction produce a result, or a session? Results can stay in the plugin; sessions belong to the host.
2. Is the plugin reimplementing something the host already has? If yes, doubt that second implementation first.
3. Where is state bound? Session-bound scope lives and dies with the session; global scope must explain itself to every session.

Code already written is not a reason to keep it. That in-plugin Q&A had retrieval, citation validation, streaming, and cancellation, which is exactly the proof of its full cost: the more complete it is, the more it is a standalone product rather than an entry point. Here sunk cost is evidence, not an argument.

## Summary

A plugin's value is its entry point and context, not a second session system. Questions enter through the plugin, answers grow in the host's session, and library scope travels with the session. One less interface, one less place for state to disagree.
