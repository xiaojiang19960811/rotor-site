# Are You Buying Coverage, or Verification?

> Column: Garden ｜ Collection: Engineering ｜ Source: build-or-buy decision on bank statement analysis (2026-12-24, desensitized) ｜ Status: drafted, coming soon

The conclusion first: when evaluating a document-parsing service, split the quote into two things — coverage and verification. Coverage is how many formats it recognizes; verification is whether it can prove the numbers it read are internally consistent. On 2026-12-24, deciding whether bank statement analysis should be built in-house or bought, we chose to build. Not because building is cheaper, but because of the two things on the quote, the one that actually matters is the one we can do ourselves, and the expensive one is the one we would never use.

## A vendor sells two different things as one

Statement-analysis vendors usually bundle their selling points: templates covering tens of thousands of institutions, hundreds of clients served, authenticity checks included. Unbundled, these are two things of entirely different natures.

**Coverage** solves the long tail: every bank formats its statements differently — headers, column order, date styles, memo fields all vary. Coverage of tens of thousands means almost any statement can be parsed on arrival, with no downtime for a new format.

**Verification** solves trust: do the parsed numbers agree with each other? Is the balance continuous transaction by transaction? Does the interest match principal, rate, and term? Do the totals equal the sum of the line items? These are arithmetic identities, independent of format.

Bundle the two into one quote and the decision gets dragged by the biggest number. Tens of thousands of templates sounds like a moat, but the first question is: how many will we actually meet?

## Coverage is worth what your distribution says

Coverage is inventory. Inventory is worth not its total, but its turnover. The bank formats you actually receive in a year may be the same dozen or so, recurring; the other tens of thousands are stock kept for someone else, and you would be paying rent on their long tail.

So the first step is not comparing features, it is counting your distribution: sort the statements you have actually received by source bank, and look at how many formats there really are and how often a new one appears. A narrow distribution with slow additions makes coverage worth little — adding a parser when a new format shows up is pay-per-use. A wide distribution with a constant long tail makes coverage real money, and you should buy it.

After counting our own distribution, the conclusion was that covering the bank formats we actually encounter is enough, adding one parser at a time as new ones appear. That is not thrift; it is spending where turnover is high.

## Verification is identities, and you can build it solid

Verification is the opposite in nature: it does not depend on a template library, it depends on getting three identities right.

1. Balance continuity: previous balance plus or minus this transaction must equal this balance. A break anywhere means a missed row, a misread, or a statement that has been tampered with.
2. Interest checks: interest amounts must be explainable by principal, rate, and days. Unexplainable interest is an anomaly signal.
3. Statistical checks: summary rows must equal the sum of details; subtotals must reconcile with totals.

None of these knows any bank's format, yet together they catch most misreads and altered numbers. They belong to the judgment layer, and their conventions should stay in your hands: what counts as an anomaly, how it is flagged, whether the flag reaches the conclusion — those definitions belong to the user, not to a vendor's defaults.

This is the same line as [No. 112, "Swap Two Filenames, and the Amount Changes"](/writing/112-file-order-changes-amount): parsing can be swapped and extended, but verification acceptance cannot be vague. The same batch of statements in original order, renamed and shuffled, and with an overlapping statement added must produce identical results across three runs. That is the acceptance test a self-built solution must pass before launch; buying a service does not make it true automatically.

## State the boundary of building in advance

Choosing to build does not mean the vendor has no value. Part of authenticity checking is beyond identities: whether a statement is forged, whether seals and layout are right, whether it matches the bank's retained copy. Those judgments depend on sample libraries and channels — that is the vendor's real moat.

So the decision needs a review trigger written down: if the business long tail suddenly widens, or forged statements become the main risk — the class of problems identities cannot catch — re-evaluate buying. With the trigger stated, building is not stubbornness; it is a bounded, staged choice.

## Summary

Build or buy, split the quote first: value coverage by your actual distribution, and do not pay rent on a long tail you never use; value verification by identities, and build solid whatever conventions you should define yourself. A vendor's biggest number is usually coverage; what you use every day is verification. Tell the two apart, and the decision stops being a feature comparison and becomes counting your distribution.
