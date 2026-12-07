# Rejected Before Reaching the App: A 413, Traced Layer by Layer

> Column: Experiment Log ｜ Collection: AI Infrastructure ｜ Source: Multi-model gateway request-body limit incident record (2026-09-19, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: the app did not reject this request — the app never saw it. A 54.45 MiB request was stopped at the edge proxy and answered with a 413, while the app layer would have accepted more than five times that size. The first instinct in debugging is to check the app logs and the business code, but this time the app logs held nothing — because the rejection happened before the app. Ask which layer the request reached first, then ask which layer rejected it.

## The symptom: a 413, but nothing in the app logs

On September 19, 2026, a self-hosted multi-model gateway reported an error: a caller sending to `/v1/responses` got a 413. The request body was 57,099,918 bytes, about 54.45 MiB.

The odd part was that the app logs had no trace of the request. The gateway's usage logs showed earlier successful requests from the same client, but the 413 attempts left nothing in the app layer. Had the request reached the app, it would have left at least one record; with none at all, it must have been stopped before the app.

And 54.45 MiB is not large: the app layer's default request-body limit is 256 MiB. A request far below the app limit was rejected, so the layer that rejected it was not using the app's limit.

## The location: the edge limit sat below the app limit

Checking the edge proxy's configuration made the answer obvious. The reverse proxy in front of the gateway had a 50 MiB request-body limit on both its HTTP and HTTPS entries; the 54.45 MiB request exceeded 50 MiB, so the proxy returned a 413 directly and the request never entered the app container behind it.

That completes the picture: the request had to pass two gates, the first limited to 50 MiB and the second to 256 MiB. The first gate was narrower than the second, the request jammed at the first gate, and the app's 256 MiB limit never had a chance to apply.

The fix itself was straightforward: align both entries to 256 MiB to match the app layer; validate the configuration and reload smoothly, then confirm the health check returned normally. At 17:27 the same day, a request from the same caller returned 200, and no new 413 appeared after 17:17.

## The root cause: configuration drift, not a security policy

What is worth writing down is not the fix, but how that 50 MiB got left there.

It was not a "50 MiB security policy" anyone had confirmed; it was configuration drift. Two months earlier, the deployment baseline document had already set the generic reverse-proxy limit to 256 MiB. But the release flow only switched the app container and ran health checks — it did not manage the reverse proxy's configuration file. When the app-layer limit later rose to 256 MiB, no step in the process carried the edge configuration along. The edge configuration file's modification time was still four months old, while the app had moved on two generations.

Each layer's limit looked reasonable on its own; together they contradicted each other, and the contradiction only surfaced when a request body grew large enough to wedge between the two layers. Ordinary small requests passed both gates, so the drift could sit quietly for months until a client's request first exceeded the narrower gate.

## A second trap in the process: editing the file is not applying it

There is a second, separate lesson in this incident. On the first change attempt, the configuration file had actually been edited, but the reload never ran. The change script first ran a comparison command, which returns a nonzero exit code when differences exist; the script was set to stop on error, so it aborted before the reload. The file was changed, the service was not reloaded, and the old 50 MiB stayed in effect.

Only at 17:25, when the reload was run manually and succeeded, did the new limit actually take effect. File contents and running state are two different things: editing a configuration changes text on disk; reloading changes behavior in memory. Debugging by reading the file alone would conclude "already fixed" while production still ran the old configuration.

The rule generalizes: any claim of "configuration changed" needs matching evidence that "the running state is confirmed." Configuration validation passed, process state normal, the reloaded configuration showing the new value, a real request returning 200 — without that last step, the earlier steps only mean "I thought it was fixed."

## Attribution must stop short: an IP alone cannot convict

The same incident holds one more attribution detail. The edge proxy does not parse API keys before rejecting a request, so its logs hold only the source IP and client identifier. Attributing a 413 to a particular user requires cross-checking the app logs in the adjacent time window: which account the successful requests from the same IP and client belong to.

The affected user could be confirmed this time because the successful requests from that IP in the adjacent window all belonged to one account. But the historical logs hold other oversized requests, between 50.8 and 63 MiB, and some egress IPs are shared by multiple accounts. Those entries can only be candidate associations; an IP alone cannot declare a single user. Precise attribution would need desensitized account identifiers correlated at the app entry or in the edge logs, not the raw key.

## Closing: five rules

1. Layer the request before locating the fault: the app, the proxy, and the load balancer each have their own limits; first ask which layer the request reached, then which layer rejected it.
2. Align the limits across layers: when the edge limit sits below the app limit, the narrower gate is the real limit; if the baseline document changes, the release flow must also cover the edge configuration, or the result is configuration drift.
3. Editing a file is not applying it: configuration validation, process state, the reloaded configuration, and a real request returning 200 — all four are required.
4. Raising a limit is not removing it: do not set it to unlimited; raising only lifts the first gate and does not fix request bloat, so keep watching request size, memory, and error rates before settling a long-term value.
5. The lasting fix is on the client: callers should still avoid unbounded resends of full history, tool definitions, and attachments; widening the proxy only lifts the first gate, it does not solve request bloat itself.

One line to close: when a request is rejected before reaching the app, find which layer it jammed in — not why the app rejected it.
