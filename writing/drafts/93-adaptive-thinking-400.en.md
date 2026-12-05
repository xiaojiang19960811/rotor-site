# The New Model Rejects the Old Parameter Name: An Upstream 400, Traced

> Column: Lab Log ｜ Collection: AI Infrastructure ｜ Source: Multi-model gateway adaptive-thinking 400 incident review (2026-10-17, desensitized) ｜ Status: Drafted · Coming soon

Conclusion first: when a model generation changes, what changes is often not just the model name, but the parameter names it accepts. A new generation of models accepts only adaptive thinking parameters, yet the gateway's generic conversion kept sending the old parameter name — and the upstream rejected it with a 400. Parameter conversion must not copy the request; it must look up the target model first: decide which class the model belongs to, then decide what to send.

## The failure: two 400s, both on one model

On the evening of 2026-10-17, at 19:48 and 19:50, the production gateway received two consecutive upstream 400s while forwarding a new model. The error message was blunt: the current parameter name is not supported for this model; use the adaptive parameter name instead, and control thinking behavior with the effort setting in the output config. The upstream masked the field names in the log, but the meaning was unambiguous.

Two facts ruled out a transient failure. First, looking back over the previous seven days, this error had appeared only on this one model. Second, a public issue in another open-source client reproduced the same problem on another model of the same generation, through the identical trigger path: the client did not recognize the new model, fell back to the old parameter name plus a budget token, and the upstream returned the same 400.

The affected models were a set that accepts adaptive thinking only: the new generation of Fable, Opus 4.7 and above, and Sonnet 5. A newer set of 5.5 models follows its own branch and validation, and was outside the scope of this incident.

## Root cause: the generic branch did not know the models had changed

The root cause sat in two places, both in parameter conversion.

The first was the generic branch of protocol conversion. When the gateway converted a chat-completions request into the upstream's native format, the reasoning branch generated the old parameter name plus a budget token for any non-low effort, without checking the target model. The model name was new; the parameter name was old; the conversion logic did not know the new model had changed the rules.

The second was a partial fix on the native path. In native message forwarding, the rewrite from the old parameter name to the adaptive one had only been done for domestic models. When a third-party client sent the old parameter name straight to a new adaptive-only model, the gateway passed it through unchanged, all the way to the upstream, where it was rejected.

Together, the full chain of the failure was: the client sent the old parameter name, the gateway converted it under the generic rule or passed it through untouched, and the upstream rejected it under the new model's rules. Each step looked correct on its own; the error was that nobody checked the parameter against the target model even once.

One more piece of evidence confirmed this: the vendor's other access path already contained the adaptive conversion for Opus 4.7 and above. The model-side constraint was real; it was simply not covered on the gateway's two common entry paths.

## The fix: a lookup table first, then both paths

The first step of the fix was not to change a parameter, but to build a lookup table: which models accept adaptive thinking only. Fable 5, Opus 4.7 and above, and Sonnet 5 and above went into that class, and the table became the single source of truth for later conversion.

The second step was to change both paths against the table: the protocol-conversion branch now generates the adaptive parameter name for adaptive-only models and no longer generates a budget token; the native message path rewrites the old parameter name to the adaptive one after model mapping and drops the budget token. Old models were left exactly as they were: old parameter name plus budget token, not a byte changed. The 5.5 models kept their existing branch and local validation, and their rule of rejecting the old parameter name was left untouched.

Verification ran in three layers: unit tests and the build passed; the patch was submitted upstream as a pull request; after deployment the new image passed its health checks, and the count of this error in the logs fell to zero.

But one gap must be stated plainly: no production API key was available at the time, so no real call to a new model was actually made, and client-side acceptance of a real retry is still missing. A zero error count proves that the wrong parameter is no longer sent; it does not prove that a real call has succeeded. The two statements must not be substituted for each other.

## Troubleshooting order: entry, mapped model, parameter

This review left behind a fixed troubleshooting order for the next person who meets a similar 400:

1. Check the entry first: did the request arrive through the native message interface, or through chat-completions or the responses interface and then converted? Different entries use different conversion branches; get the entry wrong and everything after it is wrong.
2. Confirm the finally mapped model: the check must happen after alias mapping, not on the model name the client requested. The requested name and the model actually forwarded to may not be the same.
3. Confirm the parameter name generated or passed through: look at what actually reached the upstream — the old parameter name or the adaptive one — and whether a budget token went with it.

There is also a rule for onboarding a new model family: first decide whether it takes the old parameter or the adaptive one, then decide the conversion result; never keep the default of "unknown models get the old parameter." That default is always right on old models and wrong on the first try with a new one.

One more idea was explicitly rejected: a bounded retry on the 400 that would automatically convert the old parameter to adaptive and send it again. That idea conflicts with the gateway's pass-through convention of never rewriting a 400; if it is ever to be done, it needs its own design and must not be slipped quietly into retry logic.

One sentence to close: a new model generation changes not only names, but the parameter contract it accepts; the default in conversion logic must follow the model — the old parameter name is not a universal answer, only the previous generation's answer.
