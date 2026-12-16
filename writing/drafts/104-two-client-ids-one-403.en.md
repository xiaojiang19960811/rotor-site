# Two Identifiers Called "client", One 403

> Column: Experiment Log ｜ Collection: Engineering Tools ｜ Source: enterprise knowledge-base per-library management delegation fix (2026-12-13, desensitized) ｜ Status: drafted, coming soon

The conclusion first: the most dangerous thing in a permission system is not a missing identifier, but two different identifiers that look too alike. On 2026-12-13, per-library management in the enterprise knowledge base returned 403. The root cause was a mismatch between the gateway's default delegation code and the production allowlist: that gateway setting corresponds to the delegation code in the identity system, while API token exchange uses a separate OAuth client identifier. Both names contain "client"; they are two different things. Put one where the other belongs and the system never says "wrong value" — it just quietly refuses.

## The scene: the list opens, single-library management does not

The shape of this failure is typical: the overall chain worked, and only the per-library management segment was stuck. The fix record left exactly three judgments:

1. The 403 came from the gateway's default delegation code not matching the production allowlist.
2. The gateway's delegation-code setting corresponds to the identity system's clientCode.
3. API token exchange uses an independent OAuth clientId.

Put together, the problem was not "is there permission" but "what proves the permission". The delegation code answers "who may manage on behalf of others"; the token-exchange identifier answers "which application is requesting a ticket". The first goes on the allowlist, the second goes in the exchange request. They sit next to each other in configuration, their names are similar, and both values are strings. Swap them or cross-fill them and no layer warns you: the format is valid, the type is valid, only the meaning is wrong. This is the same class of problem as [article 97, "When the System Doesn't Recognize You, Check the Three Identity Facts"](/writing/97-identity-three-checks): when an identity check fails, verify each element before doubting the permission itself.

## Why this kind of error only shows up as 403

A crossed identifier produces no configuration error, only an authorization failure, because each layer validates only its own segment:

| Layer | What it checks | What a crossed value looks like |
| --- | --- | --- |
| Token exchange | Is the application identifier valid | Valid; the ticket is issued as usual |
| Allowlist | Is the delegation code on the list | It is not; 403 |
| Per-library recheck | Is there management rights over this library | Never reached, or refused the same way |

That makes troubleshooting easy to misdirect: seeing 403, the first instinct is to check the user's roles and grant records, find them all normal, then suspect caching and sync delays. What actually needs checking is "which identifier did this request carry out, and is it the same kind of thing as what the list has registered". In [article 80, "The Menu Granted Access. The API Still Said 403."](/writing/80-rbac-mapping-drift-403), the 403 came from routes and the permission map drifting apart as two sources of truth; this time it came from two identifiers sharing a name but not a meaning. The common point: 403 is only the symptom; the lesion is always "two things treated as one".

## The fix's trade-off: keep per-library rechecks, keep explicit denial

One line in the fix record is easy to skip: per-library rechecks and explicit denial were kept. The fix was not to widen the allowlist, nor to open a bypass around per-library checks for the gateway, but to align the delegation code with the list while every library's management operation still gets rechecked one by one, and refused explicitly when it fails.

That trade-off deserves its own paragraph. Under incident pressure, the cheapest fix is to widen: let the whole list through, restore the feature, refine later. But delegated management is exactly the most sensitive segment; once a channel that can operate a single knowledge base on someone else's behalf is widened, tightening it later is hard, because nobody knows who used it while it was open. Explicit denial matters for the same reason: refusal should happen in the open, with a reason attached, not be hidden behind "not found, so let it through". Better a wrong configuration that keeps returning 403 than one that quietly becomes full access.

## The other confusion fixed alongside: unknown is not zero

The same fix set a display rule: when the document total is unavailable, show "—"; only a genuinely empty library shows 0. This is the same disease as the identifier mix-up: two different states sharing one representation. "Total not yet known" and "total is zero" are completely different information for the user: the first means the system has not obtained the number, the second means the library really has no documents. Show 0 for both and users will mistake a failure for an empty library, and may even decide to delete or rebuild based on it.

The rule is small; the principle is not: "no data" and "data is zero" must be separated, and so must "cannot be found" and "does not exist". One extra placeholder in the interface saves a round of misdiagnosis later.

## The verification boundary: claim only as far as you checked

The verification record for this fix is restrained: at 01:25 Beijing time the public version matched the commit, and health checks and detail resources returned 200; the logged-in directory and real call statistics were still awaiting acceptance. Deployment consistency and basic availability were verified; the full logged-in management chain had not finished acceptance. The conclusion stops there and claims not one step more. That is how this kind of fix should close: the 403's root cause found, the code aligned, the version matched — but "users can actually manage now" waits for a logged-in test.

## The checklist: verify each identifier's identity

When a 403 involves delegation, token exchange, and an allowlist, answer four questions first:

1. Which kind of identifier did this request carry? A delegation code or an application's exchange identifier — similar names do not count.
2. Which kind of identifier is registered on the list? Are both sides the same kind of thing, compared character by character?
3. At which layer did the refusal happen? Exchange, allowlist, or per-library recheck — the lesion is near the layer that refused.
4. Did the fix widen the boundary? Were per-library rechecks and explicit denial kept? Restoring a feature is not the same as removing the gate.

## Summary

Two identifiers both called "client" does not mean they can stand in for each other. In permission troubleshooting, verify each identifier's identity before discussing authorization; display unknown and zero separately, handle denial and allowance separately, and the system will not use a quiet 403 to hide your mistake for you.
