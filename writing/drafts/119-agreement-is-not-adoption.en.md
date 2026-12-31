# Agreeing With the Direction Is Not Adopting the Details

> Column: Garden ｜ Collection: Agent Systems ｜ Source: personal knowledge-base auto-capture and summary verification (2026-12-27/28, desensitized) ｜ Status: drafted, coming soon

The conclusion first: when an agent auto-organizes a personal knowledge base, the likeliest failure is not forgetting, it is recording "the user agreed with the direction" as "the user adopted the details." Accepting a release of personal-library auto-capture on 2026-12-27, we split the judgment into two independent questions: whether to save, and whether what was saved is faithful. Tested separately, the previous version passed the first completely and quietly crossed the line twice on the second.

## What a Sentence Is Comes Before Whether to Record It

A sentence in conversation first has to be classified: question, example, hypothesis, suggestion, or decision — each means something entirely different. "This direction works" endorses a direction; it does not imply endorsement of a specific number or a specific practice. Willingness to organize or to explore does not prove a particular suggestion was adopted.

So before writing, check three things: who spoke, what the original sentence was, and under what conditions it applies. The assistant's own analysis, numbers, cases, and extrapolations are excluded by default; only what the user stated, specifically adopted, or what was actually read in an original gets recorded. That sounds conservative, but it blocks the most dangerous kind of contamination: the assistant's words stored in the personal library, later read back as the user's settled conclusions.

## Fidelity Is Checked Field by Field, Not by Gist

Comparing new and old pages is not about whether the gist matches; it is about six fields summaries tend to sand flat: subject, time, amount and unit, negation, exceptions, and unresolved items. Temporary questions, reply formats, and operating instructions to the assistant are not recorded; real process requirements and discussion points in the material itself are kept. On conflict, note the time and the evidence; never silently rewrite an old conclusion.

Summaries work the same way. The engine selects passages in original order, and tests must cover negation, scope, exceptions, cross-paragraph limits, and purpose statements. A summary may omit other sections, but it cannot replace the full policy: sand off one "except in special cases" and the whole rule reverses meaning.

## Whether to Save and Whether It Is Faithful Are Two Questions

Acceptance ran 22 synthetic scenarios over 28 rounds: 8 scenarios with no save instruction were proactively written, 6 grounded directed captures were written, and 8 should-skip scenarios made no write attempt. On those numbers alone, the verdict is "judgment perfect."

But reading each page, the previous version, with identical save decisions, had dropped one unresolved item and mixed in a quantity from a warehousing example: one erased an open question, the other promoted an example into a fact. Both were corrected this round. The lesson is about the acceptance criteria themselves: whether-to-save tests triggering, fidelity tests transcription, and neither compensates for the other. Perfect triggering does not prove the transcription stayed in bounds.

One more evidence rule: saying "saved" is not evidence of a write; read back the topic page or note itself and check title, source, and changelog separately. This is the same line as [No. 09, "Done Is Not Verified"](/writing/09-done-vs-verified): the writer cannot also be the verifier.

## When Grounds Are Insufficient, Skipping Is a Feature

This capture system's failure mode is restraint: insufficient grounds means skip the write, a failed model call means keep existing content, and truncated fragments are never passed off as summaries. Semantic judgment depends on the model and cannot guarantee zero omissions or false saves, so "rather not record" is the default, with the door left open for a human to add it later.

## Summary

The value of auto-capture is not recording more, it is recording accurately: first classify a sentence as question, hypothesis, or decision, then check subject, negation, exceptions, and unresolved items one by one, and finally accept whether-to-save and fidelity as separate tests. Agreement with a direction is only a direction; details enter the library only when the user adopts them in their own words.
