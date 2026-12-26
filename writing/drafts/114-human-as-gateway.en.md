# When Quotas Depend on a Person Watching, That Person Becomes the Gateway

> Column: Knowledge Garden ｜ Collection: Infrastructure & Gateway ｜ Source: Team model-usage conflict review (2026-12-25, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: if a team's model quota depends on one person watching it, topping it up, and explaining it, that person is no longer a maintainer. They are the most fragile component in the system: a human gateway. A quota problem looks like not enough allowance; in substance it is rules that never entered the system. Who is using it, where it went, and who answers for overruns all travel by word of mouth, so conflict is only a matter of time.

## The scene: usage doubles, responsibility stays single-point

The usage screenshots from 2026-12-25 carry a few numbers worth keeping: one colleague consumed roughly a billion tokens in a day, and the whole pool roughly ten billion in a week. The numbers are not the problem; the structure is. Tool calls and everyday development shared a single key, so one heavy run tripped rate limiting and everyone else got stuck with it. When limiting hit, the first person found was the nominal maintainer. Raising the quota and explaining usage to finance also landed on the same person first.

Yet that person was not the only one who could operate the backend. Several people could; only one got found when something broke. Nominal maintenance and actual operability did not match, and responsibility did not match permission. That mismatch was the exhausting part of the conversation that day: not that the allowance was small, but that every anomaly had to be routed by hand to the same person, who then had to teach, chase, and explain.

Taken apart, four jobs that belong to the system were all resting on a person:

1. Detecting anomalies: by someone reading screenshots, not by system alerts.
2. Locating the source: by asking who was running what, not from usage records split by key and person.
3. Adjusting the allowance: by manual top-ups, not by preset caps and approval.
4. Explaining the cost: by a person briefing finance, not by a per-person usage report.

A person doing these four jobs is inevitably slow and aggrieved: slow because the system stalls when they are absent, aggrieved because the cost of explaining and the quota being consumed sit on different people.

## Rules into the system, the person out of the routing

The one-page rule set prepared that day has five lines, each returning one manual job to the system:

1. Keys must be split: tool calls and development get separate keys, so one heavy run only blocks itself, not the whole pool.
2. Quotas get hard caps: the cap lives in the system and stops usage when reached, instead of relying on someone's in-the-moment judgment about topping up.
3. Usage syncs per person: who used how much is visible in a report automatically, with nobody asking or aggregating.
4. Rate limiting alerts automatically: when a 429 fires, the alert goes to the person consuming, not to the maintainer.
5. Whoever raises a quota explains the usage: the act of raising and the duty of explaining cost bind to the same person.

None of the five is a technical challenge. The hard part is replacing "find a person" with "read the rule." It is the same lesson as [article 111, "Filler Changes Costume: Briefing Categories Need Caps Too"](/writing/111-filler-changes-costume): a cap not written into the system reappears in another form. In a briefing it reappears as filler items; in quotas it reappears as a human gateway.

One more easily missed point: rules must be set before the conflict. Negotiated during a conflict, every line reads as aimed at someone; set in calm times, caps, splits, and alerts are simply prior agreements being executed. A rule's persuasiveness comes from when it was set, not from how correct it is.

## Acceptance: the maintainer takes a week off

Whether rules like these work needs no document review, just one scenario: the maintainer takes a week off, and does the system keep turning on its own? Someone runs heavy, and split keys keep the impact on themselves. The allowance runs out, the hard cap stops it first, and the alert reaches the consumer. Finance asks about cost, and the per-person report answers directly. A quota genuinely needs raising, and the person raising it walks the approval and does the explaining. None of the four jobs needs that particular person present; only then have the rules entered the system.

Conversely, as long as one job must wait for a specific person to come online, that person is still the gateway, just not drawn on the architecture diagram. Components missing from the diagram are the most dangerous: no redundancy, no alerting, no on-call rota. Their only monitoring is themselves saying they are tired.

## Summary

When quotas depend on a person watching, that person becomes the gateway: detection, location, adjustment, and explanation all rest on one pair of shoulders, with responsibility and permission out of alignment. The fix is not a bigger allowance but rules written into the system: split keys, hard caps, per-person usage visibility, alerts to the consumer, and whoever raises a quota explains it. When the system turns on its own, the person exits the routing.
