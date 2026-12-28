# A Shared Name Is a Clue, Not an Identity

> Column: Garden ｜ Collection: Engineering ｜ Source: Risk due-diligence workbench, same-name flows and account-coverage checks (2026-12-23, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: two names that look alike only mean the pair is worth a look. They do not mean the same person, the same company, or the same account. Treat a shared name as identity and the system starts concluding on people's behalf: this payment is a related-party transaction, this person is a judgment debtor, this account's documents are missing. Checking the workbench's same-name flow feature on 2026-12-23, the whole design really does one thing: it pushes a shared name back to where it belongs — a clue.

## The scene: account names in statements, names in the ownership map

The scene is concrete. Bank statements carry a counterparty account-name column; the ownership map carries the names of the subject, related companies, and related people. Matching the two sides by name can hint "this payment may involve someone in the map", and opening an amount shows the individual entries and locates the registration basis. That is the value of name matching: it helps people find where to look.

The danger sits in the same place. Identical account names may be the same entity, or merely the same name; a similar memo or a matching abbreviation is not identity evidence either. Once the interface writes a candidate as a determination, every amount summary, interview outline, and document request built on top rests on an unverified premise — and looks quite certain doing it.

## Three layers: clue, candidate, determination

The checks keep three layers strictly apart:

1. Clue: identical names are used only for grouping and hints. In related-person checks, shared names only group; a controller's roles and investments in other companies stay as clues, viewed separately.
2. Candidate: an account name matching the subject, a related company, or a related person is marked as a candidate, traceable back to its registration basis. Candidates can be ranked and summarized, but the wording must stop at "same-name flows".
3. Determination: account transfers, related-party transactions, operating income — an account-name match proves none of these; the handler confirms them with other evidence. Consumption restrictions, dishonest judgment debtors, and judgment debtors each require separate checks of date, identity, and dedicated sources; ordinary documents cannot prove a person's enforcement status.

This is the other side of the name collisions in [No. 107, "Light Ontology First: You May Already Be Doing It"](/writing/107-light-ontology-first): a name is a weak form of identifier, and when names collide the system should admit uncertainty first instead of merging in a hurry.

## Matching rules: miss rather than guess

Four disciplines at the rule layer:

1. Normalize only the undisputed: ignore whitespace and Chinese/English bracket differences. Memos, counterparty account numbers, and fuzzy abbreviations never take part in identity inference, however similar they look.
2. Unverified stays out: relationships that are merely same-name and pending verification do not enter matching; registration records themselves marked pending may prompt, but the prompt must carry the pending state, not launder it into certainty.
3. Priority is fixed: subject before company, company before person. When the same subject appears in multiple registration records, each payment counts once, so an amount is never tallied as many times as a name appears in the map.
4. Original rows are kept: opening an amount shows entry by entry, and labels locate the registration basis. A candidate's value comes from traceability; a summary with no basis to trace is just a number.

## No hit is not a conclusion either

The other half of same-name checking is restraining reverse inference. Checking same-name accounts sorts results into three columns: seen, counterpart-only, and no own-statement seen, with incomplete account numbers or identical accounts on both sides listed separately. "Not seen" only means this account's own statement did not appear in the range read; it does not prove the account does not exist, and still less that documents are missing. Check the account list and actual periods first, then let the handler judge whether to request more.

Invoice verification follows the same discipline: a receipt with the same name, same amount, and a date no earlier than the invoice date is only a candidate. No candidate does not imply unpaid; a hit does not directly write the invoice off. One invoice with many receipts, or one receipt covering many invoices, is listed separately with original rows kept, and split or combined receipts still need human checking. Hit or miss, the system only puts the question in front of a person; it does not answer it for them.

## Summary

Same-name matching done right looks like this: normalize only the undisputed, never guess; candidates carry their basis, their state, and a way back to the source; amounts count once; a miss is never written as absence. The system points to where it is worth looking; identity determination stays with evidence and people. A shared name is a clue, and writing a clue as an identity is the system lying on someone's behalf.
