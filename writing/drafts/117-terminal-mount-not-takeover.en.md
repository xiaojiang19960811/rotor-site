# Mounting a Terminal Is Not Taking Over the Product

> Column: Garden ｜ Collection: Agent Systems ｜ Source: Feasibility study on connecting an orchestration tool to a desktop agent (2026-12-27, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: an orchestration tool that can mount any terminal command line only proves it can start a process. It does not prove it can take over your product. Studying on 2026-12-27 whether an orchestration tool called Orca could control our own desktop agent, the answer split into two layers: the terminal layer mounts fine, the product layer does not mount at all. What is missing in between is not adapter code, but an entrance that carries identity and audit.

## The scene: a handy orchestrator, an unreachable product

The question came from real feedback: many developers find this orchestration tool handy. It schedules several command-line agents in parallel, each working in an isolated workspace, with a human deciding only at key nodes. So the natural question followed: can it directly control our desktop agent client?

The check found this: it mounts terminal command-line agents, and our desktop agent exposes no command-line entrance of its own. The only thing it can mount is the bare command line of the underlying base: a kernel that can converse and call tools. Everything the desktop product grows on top of that kernel stays behind: memory and user profile, knowledge-base selection scope, approval cards. Those are not decoration. They are the product itself.

## The base and the product are two layers

The misunderstanding here is common: mistaking the base for the product. The base provides sessions, tool calls, and plugin slots; the product adds identity, memory, knowledge, approval, and quotas on top. An orchestration tool coming in through the terminal naturally reaches only the base layer.

Driving the base while bypassing the product layer costs more than a few features. The whole governance layer disappears:

1. Identity disappears: who started the task, and on whose behalf it runs, are concepts a terminal process does not have.
2. Approval disappears: actions that require human confirmation in the product execute directly in the bare command line.
3. The audit chain breaks: asked later who approved this change, the log holds only a process.

This is the same misalignment as [No. 113, "Read-Only Locks Writes, Not Reads"](/writing/113-read-only-locks-writes): the way in decides where the boundary sits, and coming through a side door makes the gate decorative.

## Default allow is a product stance

There is a subtler layer: for smoothness, tools like this enable a no-approval mode by default, letting every tool call through. For an individual developer that is efficiency; for an enterprise product it switches the approval system off wholesale. A default is not neutral. It is a product decision the tool's author makes for you.

So evaluating an orchestration tool means asking not only what it can schedule, but what it gives up on your behalf by default. Parallel workspace isolation and decision gates at key nodes are designs worth borrowing; default no-approval must be switched off before integration is even discussed.

## Build the entrance first, then orchestrate

The correct order runs the other way: not the orchestration tool reaching for the product, but the product first growing a proper entrance.

1. The entrance carries identity: every external call knows who started it, on whose behalf, and what scope it may touch.
2. The entrance carries audit: calls, approvals, and results leave traces that reconcile with gateway-side usage records.
3. The entrance can stop things: approval cards take effect at the entrance layer, instead of relying on the caller to behave.

With such a headless entrance, what the orchestration tool mounts is the product itself: memory, knowledge, and approval all included. Without it, however smoothly it mounts, it mounts only the kernel, and the governance layer that makes the product valuable stays outside the door.

## Summary

Mounting a terminal proves process-level compatibility; taking over a product requires identity, approval, and audit to come along. Evaluating any tool that claims to control your agent, ask three questions first: does it mount the base or the product, what does it give up for you by default, and when something goes wrong, can the log answer who approved it? If those three have no answers, handy is just a handy side door.
