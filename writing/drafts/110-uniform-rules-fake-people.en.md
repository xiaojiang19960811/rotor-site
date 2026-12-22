# Uniform Saving Is the Easiest Rule, and the Least Human

> Column: Build Log | Collection: Solo Building | Source: AI town saving-rule change (2026-12-21) | Status: Drafted, coming soon

The conclusion first: apply one behavior rule to people with different personalities, and the system gets easier to manage while the people stop looking like people. On 2026-12-21, in my own AI town, I removed uniform auto-saving: whether to save, and how much, is no longer decided by one system-wide cut, but by each resident's personality, mood, dreams, and means. The system keeps only a don't-starve floor. What triggered the change was one question: is everyone being forced to save?

## Where the uniform rule came from: fixing "the whole town is poor"

The town's economy was added later. On 2026-12-20 I reported two problems: the bank could not be found, and everyone was poor. The fix was properly engineering-minded: give the bank a sign on the map and an entry point, then rebalance the economy: wages up, living costs down, income from outside the town, and auto-saving to keep a buffer. In simulation, total town deposits rose from 395 to 745, and the numbers looked better at once.

Auto-saving was a reasonable tourniquet at the time: residents generally could not accumulate money, so lock away part of every income by rule and the ledger stabilizes. The problem is that it fixed the ledger, not the behavior. Every resident, whatever their personality, saved passively by the same logic: the frugal and the pleasure-seeking saved in exactly the same shape. The deposit numbers were real; the differences between residents were fake.

This connects directly to the judgment left open in [No. 108, "Add Everything, Then Subtract"](/writing/108-add-everything-then-subtract): do not rush to tune unbalanced numbers, leave them to the ledger. This time the ledger spoke, and what it said was not that the numbers were wrong, but that the shape of the rule was.

## The objection was not to saving, but to "uniform"

The next day, looking at the residents' deposits, I asked: is everyone being forced to save? Then I decided: cancel uniform auto-saving, set no uniform limit, and let saving and spending follow each resident's personality, mood, dreams, and means.

That sentence is worth taking apart. What was rejected was not saving itself: residents can still save. What was rejected was "uniform": the same ratio, the same trigger, the same judgment, applied to everyone. A uniform rule, at its core, moves individual judgment up into the system: the system makes the same decision for everyone, so everyone's behavior becomes isomorphic. In a simulation that reads as unreal; in a real product it reads as treating all users as the same person.

After differentiation, saving became a function of four inputs:

1. Personality: frugal types save first and spend later; pleasure-seeking types spend first.
2. Mood: a good mood loosens spending; a low mood may tighten it, or trigger revenge spending.
3. Dreams: someone with a clear goal saves toward something; without a goal, saving is only a habit.
4. Means: wallet thickness sets risk tolerance; the same expense is a different magnitude for different people.

Simulation after the change showed the difference immediately: pleasure-seeking residents spent roughly four to five times what frugal residents spent, and frugal residents voluntarily saved more than six times what the pleasure-seeking saved. Same town, same prices, and behavior diverged. Those multiples are not pretty numbers tuned into existence; they prove the difference comes from individual parameters, not system instructions.

## Cancelling uniformity is not cancelling the floor

The easiest misreading: cancelling uniform limits does not mean letting go entirely. Three floor rules stayed:

1. Eat first when hungry: basic survival outranks every spending preference.
2. No single purchase may spend away the next meal: no expense may empty the wallet past the next meal's footing.
3. A near-empty wallet gets a subsidy: at rock bottom the town props residents up; nobody starves.

The difference between these floors and uniform saving: a floor governs only the lower bound, not the ceiling or the path. A uniform rule says "this is what you should do"; a floor says only "this is the worst it may get." The first decides for people; the second leaves them room to decide and only pulls them back at the cliff edge.

That boundary generalizes to much system design: wherever individual preference is involved, uniform rules trade realism for management convenience; wherever a survival or safety lower bound is involved, rules must be hard and uniform. Mix the two and you either govern too widely and all behavior turns fake, or let go too far and someone starves. The right move is to separate them: uniform floor, differentiated paths.

## Summary

Uniform auto-saving raised town deposits from 395 to 745, yet made every resident save in exactly the same shape; after removing it, the pleasure-seeking spent four to five times what the frugal spent, the frugal saved more than six times what the pleasure-seeking saved, and the town looked more real. Realism does not come from finer uniform rules; it comes from differentiated individuals plus a uniform survival floor. Next time you want to add a "for everyone's good" uniform rule to a group of people, ask first: is this rule guarding a floor, or making the same decision for everyone?
