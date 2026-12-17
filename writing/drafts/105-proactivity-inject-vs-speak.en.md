# Proactivity, Split in Two: Updating Context Is Not Speaking Up

> Column: Garden ｜ Collection: Agents & Digital Humans ｜ Source: Desktop agent proactivity architecture discussion and on-machine capability check (2026-12-17, desensitized) ｜ Status: Drafted, coming soon

The conclusion first: making an agent proactive does not start with adding timers. It starts with splitting two things apart: **silent updates** and **speaking up**. Updating context should not disturb the user, and speaking up should not interrupt the turn the user is in. In an early-morning discussion on 2026-12-17 about proactivity for a desktop agent, three host capabilities were checked on the machine first and all three held, and only then was the architecture settled: one resident main session per user receives every proactive delivery, background tasks run in isolated sessions and return only their results, and silent synchronization and audible reminders travel on two different channels. No change, no noise.

## Check capabilities before architecture

Proactivity easily stays at the level of wishes: hope it remembers, hope it reminds, hope it wakes itself up. This time the wish was split into three checkable questions, verified one by one on the machine:

1. Can a session survive a restart? Finding: a session is a persistent append-only event log and can be restored by its session identifier after restart; auto-resuming an interrupted turn, however, is an optional plugin, not default behavior.
2. Can you deliver into an existing session and wake it? Finding: yes, follow-up messages can be queued into an existing session, and a running turn can be steered mid-course; but one kind of injection only places content into context without waking the session.
3. Can a plugin wake itself? Finding: it can subscribe to host events, register in-memory timers, or create persistent scheduled tasks through the built-in scheduling service.

The most important part is the second half of item two: injection does not wake. That is not a defect; it is the foundation of the division of labor. If every delivery woke the session to speak, the agent would have only two states: noisy, or knowing nothing.

## Two channels: injection for knowing, follow-up for speaking

The split was settled as follows:

1. **Silent injection**: state changes, the latest snapshot of pending decisions, and intermediate results from background tasks are injected into the main session's context first. When the user next speaks, the agent already knows, without first delivering a report.
2. **Queued follow-up**: things the user genuinely needs to know or decide are queued as follow-up messages into the main session and spoken after the current turn ends — no talking over, no interruption.
3. **Mid-turn steering**: reserved for turns heading in the wrong direction. It is a correction tool, not a routine delivery method.

Injection carries one discipline: keep only the latest state, never accumulate. Layering stale snapshots into an idle session leaves the returning user with a context full of old news, and the agent must figure out which copy is current. State injection should be overwriting: the new snapshot replaces the old one, and history lives in the ledger, not in the context.

This is the same line as [Article 102, "One Question, One Session Owner"](/writing/102-one-question-one-session-owner): a session has an owner, and deliveries need a home. Background tasks work in their own isolated sessions so they do not pollute the main session's context; they deliver conclusions, not process. The main session is the line between user and agent, and every proactive message goes out on that line, so the user always knows who is speaking.

## Proactivity and audit share one set of mount points

The discussion reached one more consensus: do not design proactivity and audit separately. Both need to observe the same events: turn ending, before a tool executes, session persistence, authorization checks. The event system already offers different mount modes — observing, serial appending, intercepting, parallel persistence, vetoing — and each takes its place:

1. Observing mounts record: what happened goes into the ledger.
2. Serial mounts at turn end append: pending decisions produced by this turn go into the pending-decision ledger.
3. Intercepting mounts before tool execution approve: side effects pass the gate before they run.
4. Parallel mounts at persistence store: ledger and session are saved together without blocking each other.
5. Vetoing mounts at authorization enforce identity: wrong identity, direct refusal.

One set of mount points supports proactive delivery on one side and audit trails on the other. Designing them separately usually ends with proactivity shipping first and audit patched in later, by which time events have already gone unrecorded. This matches the judgment in [Article 36, "The Model Only Proposes Plans: Three Gates for Agent Side Effects"](/writing/36-agent-side-effect-gates): the gate for side effects belongs on the execution path, not in an after-the-fact report. Proactivity is the same: the authorization boundary belongs on the delivery path. What may be injected silently, what must be spoken, and what needs user approval first should be written into the channel definitions, not left to the model's discretion.

## Landing order: ledger first, speaking later

The order was set in four steps, each independently verifiable:

1. Pending-decision ledger plus a morning check: first a place to record what awaits the user's call, then talk of reminders.
2. Anomaly alerts: speak only about clear anomalies; err on saying less.
3. Proactive preparation: get materials ready ahead of time so the user's question meets a conclusion.
4. Proactive execution: last, only after authorization and audit are in place.

The logic: the value of proactivity is not how often the agent speaks, but how far things have gotten when the user returns. With the ledger and morning check done, the experience has already changed even if the agent never speaks first. Reverse the order — execution first, ledger later — and you get a system that acts on its own while nobody can say what it did.

## Summary

Proactivity is not making the agent talk more; it is making it appear on the right channel: what it knows gets injected silently, what it must say gets queued, what it wants to do passes the approval gate first. Updating context is not speaking up — keep the two apart, and proactivity never turns into interruption.
