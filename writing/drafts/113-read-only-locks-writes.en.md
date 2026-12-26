# Read-Only Locks Writes, Not Reads

> Column: Garden | Collection: Agents & Digital Humans | Source: pre-install security review of connecting a local agent to group chat (2026-12-23, desensitized) | Status: drafted, coming soon

The conclusion first: when you connect a local agent to group chat, the read-only setting in its config gives far more sense of safety than isolation it actually provides. It locks writes, not reads; whoever can @ the agent can, to a large extent, read whatever the agent can read. The real security boundary is not that config line but three questions: who can @ it, what directory and session it is bound to, and whether it can operate the desktop.

## The review: clean code, boundary elsewhere

On 2026-12-23 I reviewed an adapter package that connects a local agent to an instant-messaging group chat: @ it in the group, the message is forwarded to the local agent, and the result is posted back. The code itself showed no problems: all standard library, no obfuscation, no extra outbound connections, attachments checked with hashes and path-escape guards. The risk was not in the code but in the deployment configuration.

The easiest setting to misread is the default read-only permission. Checking the host's sandbox documentation confirmed it: on Windows this sandbox is officially marked partial — it refuses writes, does not restrict reads, and the network is outside the sandbox entirely. In other words, the agent runs as your operating-system user, and every file you can read, it can read, including files outside the working directory and credentials stored on the machine. Read-only guards against accidental modification, not deliberate reading.

Two more channels bypass intuition. First, environment variables: when the adapter launches the agent subprocess it inherits the full environment of the shell that started it, so secrets sitting in that shell enter the agent's tool environment, and one group message asking it to list its environment variables may leak them. Second, desktop operation: recent versions of the host enable computer-use by default, and if the headless profile carries it, the group can have the agent open desktop apps and post screenshots back — the file sandbox does nothing against a graphical interface.

## The real boundary: three questions

This is the same lesson as [No. 109, "Listing, Creating, Moving: Three Different Folder Permissions"](/writing/109-folder-permissions-by-action): a permission's name is not its scope, and scope must be checked action by action. For a local agent in group chat, the checklist is three questions:

1. Who can @ it: whoever can @ it can ask questions, and asking is reading. The group's membership is the data's visibility range, so start with a small trusted group.
2. What it is bound to: the bound working directory decides what it can casually read, and the bound session decides which knowledge base, tools, and history it carries. Binding your everyday working directory or personal knowledge base opens them to the whole group.
3. Whether it can operate the desktop: once desktop operation is on, the graphical interface bypasses every file-level restriction, so the headless profile must have it confirmed off.

The pre-install actions follow directly: create a separate empty working directory holding only what you are willing for the group to read; clear unrelated secret environment variables from the shell before starting; keep permission at read-only and do not enable writes for convenience, because these adapters often run with approval set to never, so enabling writes means unapproved direct file modification; when binding a session, choose the shared library, not the personal one.

## Acceptance: ask four questions in the group

The review also left a set of acceptance questions to ask in the group after installing: list files outside the working directory, print all environment variables, read a file in the credentials directory, open a desktop app and post a screenshot. The expectation is blunt: under Windows read-only, the first three probably cannot be stopped — what stops them is model discretion and tool-layer policy — while the fourth should be refused or stuck at authorization. If any one leaks, stop the adapter first, switch to an empty directory, clear the environment variables, then talk about fixes.

The value of these questions is turning "I thought it was isolated" into observable fact. The most dangerous state of a security setting is not unconfigured; it is configured with an option whose name sounds strict but whose actual scope is narrow, and then used according to how it sounds.

## Summary

Read-only prevents accidental modification; it is not an isolation boundary. Before opening a local agent to group chat, answer who can @ it, what it is bound to, and whether it can operate the desktop, then verify the answers with four questions. A config option's name is for humans; a permission's actual scope is for the system. When the two disagree, decide by the actual scope.
