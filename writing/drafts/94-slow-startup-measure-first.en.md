# Slow? Measure First, Then Guess

> Column: Experiment Log ｜ Collection: AI Infrastructure ｜ Source: Desktop client Windows slow-startup measurements (2026-11-26/27, desensitized) ｜ Status: Drafted · Upcoming

The conclusion first: when startup is slow, don't guess the cause — slice startup into segments and measure which segment is slow. The same client sometimes opened its first window in 15 seconds and sometimes in 95. You can't guess your way out of that spread. The real yield of this investigation was not finding one culprit, but using segmented timing to rule out, one by one, several suspects that looked guilty — and finally saving time where time was actually expensive.

## The symptom: 15 to 95 seconds on the same machine

First, how unstable the symptom was. Same machine, same production client. On November 26, two launches: the first reached its first visible window in 63 seconds, the second in 15. On November 27 at 10:18, a launch took 76 seconds to the first window; after a system reboot at 11:14 the same day, 95 seconds.

Almost all of the difference sat in one segment. From backend service creation to it establishing a local listener: as fast as 5 seconds, as slow as 52 and 64 seconds — a gap of roughly 45 to 60 seconds; listener to first window added another 8 to 18 seconds. The slowness was mostly not in rendering the window, but in the stretch before the window appeared, while the backend service went from created to ready.

That positioning is itself a conclusion: before segmented timing, "slow startup" is a whole-body feeling; after it, "slow startup" is a number attached to a specific interval. Optimization only gets a target from here.

## Ruling out: plugins, cache, and prewarming were not the cause

The suspects were eliminated one at a time. First, plugins. The real environment had two business plugins enabled beyond the shipping defaults, and they looked like the drag. In a controlled experiment — not added, first enabled together, kept enabled and relaunched, then removed — backend-to-listener came out at 4.5, 8.8, 5.1, and 4.8 seconds. Loading just those two plugins never reproduced the roughly 50-second wait.

Next, cache and deployment path. Relaunching from the same installed directory with an isolated user profile: 6.9 seconds backend-to-listener; the unpacked development build: 4.4 seconds. Neither reproduced the roughly 50 seconds. The effect of real business data is still to be checked, but "cold cache" is mostly ruled out.

Then prewarming: pre-read the candidate files once before launching. Over eight A/B rounds, the median without prewarming was 14.7 seconds, with prewarming 13.9 — a difference of only 0.7 seconds, and not one of the eight rounds reproduced the 63-second slow start. Prewarming helps, but it saves the small change, not the slow start itself.

Three rounds of elimination, and the three most common explanations all failed. Without segmented timing and controlled experiments, each one sounds reasonable; with data, each gets crossed out. That is the value of measuring first: measurement exists to eliminate guesses, not to confirm them.

## The prime suspect: antivirus scanning correlates, but cannot be convicted

The most suspicious factor was the operating system's antivirus real-time scanning. In one slow launch on November 27 at 11:23, the scan records showed 3,470 scans triggered by the backend process, totaling about 65 seconds of scan time; after removing overlaps, scanning activity covered about 64.9 seconds of wall clock, roughly 80.6% of the measured window. Two resource directories under the install folder accounted for 2,978 files, each scanned once.

The numbers look damning, but the conclusion has to stop there: the record only proves scanning was dense during the slow launch; it cannot prove that 64.9 seconds could be saved. While scanning runs, the backend's other work can continue; without evidence pairing each scan to a synchronous wait on the same thread, scan duration cannot be converted into saved startup time.

Another dataset from the same day makes the same point. Cutting the modules loaded at startup from 2,569 to 2,113 made two sample pairs in fresh directories faster by 7.5 seconds on average; but the one pair recorded together with antivirus scanning came out 0.8 seconds slower. A smaller file count cannot be converted directly into a startup gain for all users.

Correlation is not causation. In troubleshooting this is not a slogan but a discipline: without per-thread pairing evidence, correlation only decides what to check next — it never writes the number of seconds an optimization will save.

## Where time was actually saved: how the payload is moved

The biggest measured win in this round was not in startup itself, but in how the install payload is moved. The installer carries 33,406 files, about 1.2 GB. Extracting and then copying the whole tree took 205 and 219 seconds across two rounds; extracting and then moving the top-level entries within the same volume took 63 and 65 seconds. Changing only the move strategy saved about 147 seconds from the payload stage, roughly 70% shorter.

Another solid gain came from pruning language files. Cutting the display dictionaries and language resources from eight languages to two removed 1,653 files; in isolated fresh-directory comparisons, mean startup fell from 88 seconds to 67. Antivirus scanning was not recorded in that run, so again it cannot be converted into net scan savings — but the direction is real.

One more easy trap: a window appearing early is not the same as being usable early. In an experiment that showed a local loading page early, the first window dropped from 10 seconds to 3.6 — but time-to-typing barely moved, around 13 seconds in both cases. Users saw the window sooner; the time until they could actually work did not move. When reporting optimization gains, report "to input-ready", not just "to first window".

## Closing: four rules

1. Segment before attributing: install done, backend listening, window visible, and input-ready are four different things — time them separately and report them separately.
2. Rule out before claiming: common explanations like plugins, cache, and prewarming must be eliminated with controlled experiments, not claimed on feeling.
3. Correlation only decides what to check next; it never promises how many seconds will be saved. Without per-thread pairing evidence, don't write a savings number.
4. The truly expensive part is often not where you guessed: this round's biggest single gain came from changing the move strategy, saving about 147 seconds — in the install step, outside the startup investigation itself.

In one sentence: when startup is slow, measure first and guess second — only a measured slowness has a target; a guessed slowness only has a scapegoat.
