# When the System Doesn't Recognize You, Check the Three Identity Facts

> Column: Lab Log ｜ Collection: Engineering ｜ Source: Local ledger identity-claim troubleshooting notes (2026-12-07, desensitized) ｜ Status: Drafted · Coming soon

The conclusion first: a local ledger wouldn't open, and the page said the ledger owner and the current user had the same name. The name was right. What was wrong were the three things behind the name: who issued the identity, which tenant it belongs to, and which employee it maps to. A domain migration had changed the first one, the old ledger still recorded the old issuer address, and the system no longer recognized its owner. When troubleshooting, check these three facts one by one before talking about a fix; when fixing, back up first and then update the owner, and a fix on one machine only counts as one machine fixed.

## What happened

A ledger stored on a local machine stopped opening one day. The page said the ledger owner and the current user had the same name: the names matched, but the system wouldn't let the user in.

Checking further showed that the identity service's issuer address had recently moved from an old domain to a new platform. The owner recorded in the ledger was still the identity as issued under the old address. Same name, different issuer — the system judged them to be two different people. In this system, unregistered access and cross-tenant access are refused outright anyway, so "won't open" is not surprising by itself — what was surprising was that the name matched and it still wouldn't open.

The fix was: with the tenant and the employee identifier both matching, back up the old ledger first, then update the owner to the identity under the new address. Verified on this machine, the business fields stayed intact after the backup. One caveat: this fix only changed the installation state on this machine. Ledgers on other machines need to be verified separately — one machine fixed does not mean all of them are fixed.

## Identity is made of three facts

For a system to recognize a person, it doesn't rely on the name. It relies on three things together:

1. **Who issued it**: the service that issued the identity, with the issuer address as its signature. Move the domain and the signature changes, and the old record's signature stops being valid.
2. **Which tenant**: the tenant is the isolation boundary. In the same system, two same-named users in different tenants are two different people, and cross-tenant access is refused outright.
3. **Which employee**: the employee identifier inside the tenant. Registration recognizes people by a stable employee identifier, so multiple people, multiple windows, and reopening on a different machine all reuse the same registration — switching devices doesn't turn you into someone else.

All three are required: the name only shows up in the interface; the system recognizes people by these three facts. When troubleshooting, check them one by one — is the issuer address right, is the tenant right, is the employee identifier right — and whichever one changed is most likely where the problem sits.

## A recognition problem is not a permission problem

This is easy to confuse with a permission problem, but the two point in completely different directions.

A permission problem is about "what can you do": the menu grants access but the API still returns a rejection, because the permission map didn't keep up with a new route — what you check is the authorization relationship. A recognition problem is about "who are you": the name matches but the system doesn't recognize you — what you check is the identity itself.

Mix the two up and troubleshooting goes down the wrong road: adding permissions to a recognition failure achieves nothing, because the system never recognized you as a person in the first place. Tell recognition apart from authorization first, then decide which table to check.

## Three rules for the fix

The fix itself carries three rules worth recording separately:

1. **Back up before changing the owner**: the old ledger is the only proof of "who it used to be". Back up before changing, and a mistake can be undone; change it directly, and a mistake leaves no way back.
2. **Change only when both facts match**: update the owner only when the tenant and the employee identifier both match. Changing it on a matching name alone is the same as handing someone else's ledger to yourself.
3. **Don't generalize one machine's result**: the fix only took effect on this machine; the installation state on other machines must be verified separately. When "verified on this machine" goes into a conclusion, state the scope of the verification — don't let one machine's result speak for all of them.

## In short

When the system doesn't recognize you, don't rush to rebuild, reinstall, or re-register. Check the three identity facts first: who issued it, which tenant, which employee. The same name is not the same identity, and when the issuer changes, old records can stop being valid. Get the facts straight before fixing, back up before changing, and state the verification scope when you're done.
