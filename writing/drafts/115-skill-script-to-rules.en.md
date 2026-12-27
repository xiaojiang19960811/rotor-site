# A Script That Runs Is Not a Method That Transfers

> Column: Knowledge Garden ｜ Collection: Agents & Digital Humans ｜ Source: Risk due-diligence workbench and expert-skill solidification discussion (2026-12-23/24, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: an expert who turns her method into a skill with scripts, running well in her own hands, has not yet made that method transferable to a team. A script is the execution form of personal experience, not the form of a team asset. Turning a method into a team standard takes one more step: extract the conventions hidden in the script into declarative rules, distribute them by version, and pin every workpaper to the rule version it used.

## The scene: spreadsheet plus skill already does most of it

In a discussion around 2026-12-23, the facts came first: a highly cooperative credit-review colleague, using a spreadsheet plus a financial-statement skill she wrote herself, could already do most of the financial analysis. She wanted to share that method with colleagues who have no AI background, and that set the positioning of the graphical workbench: the workbench is for credit-review colleagues; the report is only a demonstration layer.

But connecting her skill into the workbench hit a snag immediately: the formulas in the handover package were Python scripts, and on import the client read only the documentation; the adjacent script modules were never registered as runnable tools. The package format check passed, yet the function was never actually connected. Worse was the convention risk: on fixed samples, over a thousand extraction points and more than five hundred check rows were traceable, but change the file order and the value extracted could be another year's amount — the same class of counterexample as [No. 112, "Swap Two Filenames, and the Amount Changes"](/writing/112-file-order-changes-amount). Passing every sample still cannot vouch for real-world parsing.

This is not about anyone writing badly. The script is correct in its author's hands because her head holds a set of unwritten conventions: which column is period-end, which difference counts as anomalous, when to stop and ask a human. The script executes those conventions, but the conventions themselves are not in the script — or exist only as code, which others cannot read, review, or dare to change.

## The three impossibilities of script form

Delivering an expert method only as scripts has three structural problems:

1. Unreviewable: extraction conventions, reconciliation formulas, and anomaly thresholds are all buried in code. Confirming "is this rule right" in business terms first requires someone to translate code back into business language, and the review cost is high enough that nobody reviews.
2. Unmanageable: a platform can register a standalone skill but cannot manage its version distribution. Who is on which version, who received an update, whether to roll back — all of it runs on sending files and verbal notice.
3. Irreproducible: after a workpaper is computed, the rules quietly update, and three months later nobody can answer what conventions that conclusion was computed under. The conclusion remains; its basis is gone.

These are a different stage from [No. 20, "Writing Skills People Actually Use"](/writing/20-writing-skills): that piece is about writing a skill so it gets reused; this one is about what happens after reuse begins — how a method passes from one person's hands into the team's.

## Extract rules; separate shell from rules

The direction settled in discussion: extract the skill into declarative rule files, and let the workbench be only a shell.

1. Declarative rules: extraction conventions, formulas, thresholds, and prompt text are declared separately as rules, not written as procedural code. Business review reads rule files, not scripts.
2. Versioned distribution: rule files carry version numbers and are distributed uniformly through the platform. An update means publishing a new version, not swapping a file; who has not updated yet is visible to the platform.
3. Workpapers pin versions: every workpaper records the rule version it used. A rule upgrade never rewrites old workpapers; an old conclusion can always state which version produced it, and updates require confirmation with a trace left behind.
4. The shell owns four things: workpapers, evidence, permissions, and orchestration. Multiple skills mount in rule form; the shell rewrites nobody's conventions.

One more grading discipline: personal experience decides prompts and reading order only; it does not form formal rules. An expert's habit of "look at this item first" can live in the prompt layer, but becoming a judgment everyone must execute requires the rule review and versioning process. Mix prompts and rules together, and the team standard gets quietly rewritten by personal habit, with nobody noticing.

## Acceptance: change the person, change the version, trace back

Whether this form works is not judged by architecture diagrams but by three things: a different person runs the same workpaper and gets the same result, with every conclusion pointing to a specific rule; rules publish a new version, old workpapers still trace back to their version, and new workpapers explicitly use the new one; a colleague who has never written a script can use it independently and, for any prompt, ask "who set this, and in which version". When all three hold, the method has actually passed from the expert to the team.

Conversely, as long as conventions live only in scripts and the author's head, so-called sharing is just sending someone a file. The file arrived; the method did not.

## Summary

A script that runs proves the expert's method holds in the expert's hands. A method that transfers needs a different form: conventions extracted into declarative rules, versioned distribution, workpapers pinned to versions, updates confirmed with traces, and a workbench that owns only workpapers, evidence, permissions, and orchestration. Personal experience goes to the prompt layer; formal judgments go to the rule layer. Finish that step, and personal experience becomes a team asset.
