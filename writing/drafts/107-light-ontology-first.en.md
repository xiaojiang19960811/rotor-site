# Light Ontology First: You May Already Be Doing It

> Column: Garden ｜ Collection: Engineering ｜ Source: Discussion on when ontology fits a knowledge base (2026-12-16, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: before asking whether a knowledge base needs ontology, look at what you are already doing. On 2026-12-16, while building a team knowledge base, the question came up: when does ontology actually apply? Checked against the two libraries at hand, the judgment was this: light ontology is already being done, just not under that name; heavy frameworks and graph storage wait until cross-library relational questions become a real need. This is a recommendation awaiting a decision, not a settled plan.

## Ontology governs meaning, not storage

First, the term: **ontology** governs what types of things exist in the library, how they relate, and who exactly a given name refers to. It does not decide where files live or which retrieval algorithm runs. It decides whether meaning can be understood by machines reliably, instead of guessed by a human on each read.

Split that way, everyday work becomes visible:

1. Typing pages: concepts, decisions, bugs, projects — each type carries different required information.
2. Structured fields on pages: type, status, aliases, kept in a fixed place outside the body text.
3. A permission model: resources, grants, spaces, quotas, enforced by the system rather than by convention.

The personal knowledge base then held 335 pages, split by type, each with structured fields; on the team side, the governance model was already the source of truth for permissions, machine-enforced. Both are ontology, only light: a set of types, a set of fields, a set of executable rules — no formal ontology language, no graph database.

## A name collision is an ontology problem

The 403 in [No. 104, "Two Identifiers Called \"client\", One 403"](/writing/104-two-client-ids-one-403) looked like a permission problem; its root was identity: two different things shared one name, and the system validated one by the other's meaning. A human reading context can tell them apart; a machine cannot.

Incidents like this are the gauge for how heavy the ontology needs to be: while collisions stay manageable by convention, light ontology suffices; when they outgrow convention, you need a formal term and identifier registry — a machine-checkable record of who a name refers to, its aliases, and what it is not. A registry is still light: it is a table, not a framework.

## When heavy becomes necessary

Formal ontology and graph storage solve a different class of problem. Consider them when four signals appear:

1. Meaning must align across systems: several systems share the same concepts, and divergent usage already causes real errors.
2. The questions themselves are relational: people ask not "what does this page say" but "which projects does this decision affect".
3. Governance rules must be machine-checkable: rules cannot live only in documents; programs must verify them one by one.
4. Term collisions escape control: same name, different thing, repeatedly causing incidents despite conventions.

Adopting a heavy framework before any signal holds buys maintenance cost, not capability: a model to tend, a sync pipeline, a query abstraction layer, while the library's actual problems remain "can we find it, and is it right". This is the same restraint as [No. 106, "News Is a Stream, Not a Library"](/writing/106-news-is-a-stream-not-a-library): identify which layer the problem belongs to before choosing the weight of the tool.

One check is directly actionable: take the questions an acceptance run left uncovered by recall, and examine each — is it a relational question? If not, what is missing is content and recall, not ontology; if yes, and the share is growing, signal two is knocking.

## Light ontology is three small things

Before the signals arrive, light ontology needs only three small things, all inside the existing structure:

1. **Relation fields into the spec**: relations such as references, supersedes, and scope go into the structured-field specification, not scattered through body text as tone.
2. **A term and identifier registry**: one row per name — who it refers to, its aliases, its look-alikes; register new names before use.
3. **Governance stays in the execution layer**: permission and quota rules remain enforced by the system model, not copied into knowledge-base documents as decoration.

None of the three needs new storage, migration, or downtime. Together they move meaning from "humans understand" to "machines can check" — which is ontology's actual job, done in its lightest form.

## Summary

Ontology is not a framework to adopt or reject; it is a layer of meaning management that already exists: types, fields, identifiers, rules. Make it light and explicit first; consider the heavy form only when cross-library interconnection and relational questions truly arrive. Reverse the order, and the framework pins the library down before it has grown.
