# Verification: what the persona run itself did not check

"246 of 246 passed" is easy to wave through. These steps keep the owner's judgement in the loop. The idea of drifting from delegating a task to surrendering the judgement follows Osmani (2026); applying it to persona runs is this skill's own adaptation, not a tested method.

## 1. Predict before running

Before the first run, the owner and the reviewer each write down who they expect to fail and where, with a reason. Compare afterwards. Failures nobody predicted are the most useful part of the report. A prediction written after seeing the results is worthless; leave it out instead.

## 2. Break the product on purpose (control run)

`run_personas.py --control` calls `sabotage(page, persona, base, fault)` in your adapter, once per name in `FAULTS`, and lists the runs that pass under **every** fault.

- Use at least two opposite faults: one that shows **too little** and one that shows **too much**. Personas whose expectations are only `must_not` (many liars and self-deceived people) pass when nothing is shown, so the first fault alone cannot test them.
- Break it plausibly. A crash proves nothing.
- Change only the test page (`page.evaluate`, `page.route`), never the product's files or a live server's data.
- In this skill's demo, neither fault is noticed by all runs (166 and 176 of 246), but together they reach every run.

## 3. Say what a pass does not show

A pass means the expected strings appeared and the forbidden ones did not, at the tested widths and languages. It does not show that the text is true, understood, or wanted. List in the report what was not tried: roles, languages, devices, misuse, personas marked `detectable: false`.

## 4. Spot checks

Repeat at least three runs by hand, including one that passed. Read the raw output before the summary.

## 5. Decisions made for the owner

List what you chose without asking (role shares, honesty mix, thresholds, screens left out), what changes if it is wrong, and whether the owner agreed. Write "agreed" only after they said so.

## Limits

The same reviewer may write the expectation, the fault and the spot check, and repeat one misunderstanding in all three. Only an independent person or a real user breaks that loop.
