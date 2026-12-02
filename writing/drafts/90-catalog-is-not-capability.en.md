# The Catalog Says It Can. That Proves Nothing.

> Column: Lab Log | Collection: AI Infrastructure | Source: wiki/projects/multi-model gateway node, model capability catalog investigation (desensitized) | Status: Drafted, coming soon

The conclusion first: on November 30, an investigation of the all-in-one group model capability catalog on the live multi-model gateway found four distortions in the catalog. One model that supports images was listed as text-only; new models from three vendors had no capability fields at all. The root cause was not a single wrong value. The answer to "what can this model do" is stitched together from four sources: template defaults, an offline registry, a model whitelist, and upstream sync. A gap in any one of them distorts the catalog. A catalog is a reference, never proof of real capability.

## Symptoms: the catalog disagrees with reality

An all-in-one group bundles several upstream accounts behind one entry point. The catalog showed two symptoms.

First, Grok 4.6 and 4.7 were listed as "text only". According to the registry, both models accept text and image input. The catalog had dropped the image capability.

Second, glm-5.4, the kimi-k3 family, and minimax-m3 had no capability fields at all. Not wrong values, but entirely blank columns: the catalog did not know what these three models could do.

Behind the symptoms, check the evidence chain first: the capability snapshots saved on the transit accounts were all empty, and another vendor's account snapshots were stuck on October 27, containing only older models. Asking the upstream model list directly returned only identity fields such as model IDs, disclosing no capabilities at all. In other words, of the catalog's four sources, hardly any could testify.

## Four root causes, four kinds of distortion

There were four root causes, each a different kind of distortion.

First, a template default overwrote the registry. The Grok template's default input type is text only, and during merging that default overwrote the registry's "text and image" value. Combined with a rule that only allows the official domain, a transited Grok ended up text-only. A default is supposed to mean "fill this in when unknown"; here it became "ignore what is known".

Second, the offline registry was missing vendors and was case-sensitive. It contained no entries for three domestic vendors, so glm-5.4, the kimi-k3 family, and minimax-m3 simply had no one to look up. More subtly, lookups were case-sensitive: lowercase minimax-m3 could not match MiniMax-M3 with a capital M. Missing vendors is a coverage problem; case sensitivity treats one name as two names.

Third, the whitelist missed one model. kimi-k3.1-pro was in neither the model check nor the known-vendor model table. The catalog did not fail to say what it could do; it failed to recognize who it was.

Fourth, online sync had no fallback. The public registry had no entry for this transit provider, and when the transit address failed to match, sync failed outright, so new models could not be completed online. If any link in the sync chain mismatched, the whole chain broke, with no second path.

None of the four root causes was "one wrong value": overwriting, missing, unrecognized, and no fallback are four different distortions. The fix is already written, including a fallback that routes third-party transit to the first-party catalog by platform; targeted tests and static checks pass, but it has not been merged or released yet, and the live accounts have not been re-synced: the catalog is still distorted today.

## A catalog entry cannot prove real capability

Another investigation on November 18 reached the same conclusion. Checking a new model then: the model list had an ID but disclosed no input types, context, or reasoning tiers; another endpoint returned text-only, a 272,000 context window, and a reasoning tier of none. The completion rule set at the time was layered sourcing: channel declaration, account snapshot, trusted catalog, and adapter configuration, used in that order; context, image input, and default tiers with no evidence were left blank; when a group had several candidate accounts, only the capability shared by all of them counted.

The same day exposed another weak link: the desktop client's model discovery copied only the input-type field, so its dialog showed image capability alone. The catalog itself was correct, but the consumer misread one field and the display distorted. From generation to display, every link in the chain can distort a catalog.

So this sentence has to be written in stone: a catalog entry cannot by itself prove what an inference endpoint can actually do. All it can say is "according to the sources available, this model probably can do this".

## Rules for a capability catalog

1. Source capability claims in layers, with the priority fixed: channel declaration, account snapshot, trusted catalog, adapter configuration, used in that order; fields with no evidence stay blank, never guessed.
2. Defaults may only fill gaps, never overwrite: a template default in a merge may only fill a blank; overwriting an existing value is distortion.
3. The registry must cover every vendor in use, and lookups must be case-insensitive: miss one vendor and that vendor's whole lineup distorts; upper and lower case are the same name.
4. Failed sync needs a fallback: when the online lookup finds nothing, fall back to the first-party catalog instead of failing outright.
5. Several accounts mean the common capability: when a group has several candidate accounts, only the capability shared by all of them counts.
6. A catalog is a reference, not proof: the only way to prove real capability is a real request; for capabilities such as image inference, a catalog entry does not count, only a live test does.

[Article 38, "Available" Is a Market Status, Not a Pass](/writing/38-available-not-a-pass) made the same point from the other side: a catalog upgrade is not your install, and "available" is not "usable by you". This adds the next sentence: what the catalog says it can do is not what it really can do.

One sentence to close: a capability catalog is a reference answer stitched together from four sources, and a gap in any one of them distorts it; to confirm what a model can really do, do not check the catalog, send one real request.
