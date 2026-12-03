# Already on the Latest Version, Yet the Update Prompt Won't Go Away

> Column: Lab Notes ｜ Collection: AI Infrastructure ｜ Source: wiki/bugs/2026-10-21 desktop client false update prompt and macOS download failure (desensitized) ｜ Status: Drafted, coming soon

Conclusion first: the user was already on the latest published package, yet Settings kept showing "a new version is available". The update feed was fine, and the user had not failed to upgrade. The two sides of the comparison were speaking two different version dialects: the manifest carries the build version, while the client reports the product version. Under SemVer prerelease rules, the former is always greater than the latter, so "an update is available" was always true. The fix is one sentence: unify the dialect before comparing.

## The symptoms: two problems reported on the same day

Two problems arrived together:

1. The user was already on the latest published package, yet Settings still showed "new version…", the reminder card still popped up at the top-right of the window, and "Check for updates" still reported a new version.
2. On macOS, clicking "Download new version" did nothing at all: no browser opened, nothing downloaded, no error either.

Stacked together, the two symptoms left the user with only one conclusion: the update feature was completely broken. The prompt offered an upgrade that could not be completed, and completing the upgrade would not clear the prompt. Every external client was affected.

## Root cause: the manifest and the client were not speaking the same version

The update-check logic itself was correct. The fault was that the two values being compared each spoke their own dialect.

The version in the release manifest is the build version, for example `0.2.1-alpha.4.20261019.6`: the product version with a build date and serial number appended. The version the client plugin reads is the product version `0.2.1-alpha.4`, inlined into an environment variable by the build script at packaging time. The installed package's own runtime configuration confirmed this: the version it records is also the product version.

Under SemVer prerelease rules, `0.2.1-alpha.4.20261019.6` carries one more prerelease segment than `0.2.1-alpha.4`, so it is always judged newer. Running the repository's own version-comparison function on the two values returned "the former is newer". So the update check's "available" flag was permanently true: nobody could ever upgrade to the version in the manifest, because no one ever reported a version under that name.

This is a fault that is easy to miss: each side was right on its own. The manifest carrying the build version was right, the product version being reported was right, and the comparison function judging by the rules was right. What was missing was a rule that the dialect must be unified before comparing.

## The second symptom: nothing happened when macOS users clicked download

"Download new version" in the client goes through `window.open`. The desktop main window intercepts new windows and hands web addresses to the system browser: that path works on Windows, but on macOS it had no effect at all.

One boundary needs to be stated plainly: the macOS conclusion was drawn from reading the code only; it was never reproduced on real hardware. The two symptoms can be judged separately: the false version report was located and fixed, while the silent download still awaits one real click to confirm. If macOS still shows no response, the next step should be a shell-side IPC call that opens the browser directly, rather than continuing to rely on `window.open`.

## The fix: unify the dialect, then take a different download path

1. A new "installed version" lookup was added: prefer the build version, and fall back to the product version only when it is missing or invalid; the update check now compares with it and reports the current version from it.
2. The desktop now passes the build version along when it starts the host, so the value being compared shares the manifest's dialect; the product version itself is untouched, so account metadata reporting is unaffected.
3. "Download new version" now takes a path the desktop recognizes: inside the desktop, a same-origin navigation triggers the main window's navigation interception, which hands the address to the system browser; in a plain browser it still opens a new tab. If the shell later exposes a direct way to open external links, that takes priority.

None of the three changes redefine the product version. They solve one problem only: the two values being compared must be the same kind of version.

## Verification and boundaries

The update module's unit tests passed, 12 in total, including three new cases: comparing against the installed build version, reporting no update for the published build itself, and the desktop handing the installer address to the system shell instead of `window.open`. Type checking and linting passed as well.

But three boundaries must be written down:

1. The fix had not shipped yet: the public package was still the old build, so users on the old package would only see the new behavior after a new package.
2. The macOS download path had no real-hardware evidence: only Windows-side unit tests and type checks were done, and a real machine still needs one click to confirm the browser actually opens.
3. A separate group of desktop startup tests failed on the local machine, but failed identically with the change reverted: a pre-existing environment problem, not regression evidence for this fix.

## Preventing recurrence: three rules

1. The manifest version and the version the client reports must share one dialect; before release, run the update check once with the installed build version and assert "no update".
2. Local updater tests must carry an explicit "does not cover macOS" statement: cross-platform interactions, especially external links, cannot be closed on Windows conclusions alone.
3. The two update entry points (the Settings row and the reminder card) share one open function; neither writes its own `window.open`.

One sentence to close: before comparing version numbers, confirm both sides are speaking the same version; otherwise, however correct the comparison function is, it can only produce an always-true wrong answer.
