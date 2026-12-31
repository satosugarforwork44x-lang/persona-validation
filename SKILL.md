---
name: persona-validation
description: 現実に近い利用者のペルソナ（性格、正直さ、ネット上での見せ方、世代、端末、言語、視力、片手操作、ストレス）を多数つくり、Webアプリ、ゲーム、アンケート、診断、オンラインサービスを公開前に試すスキル。利用者が目的を果たせるか、どこで離脱するか、診断やクイズの結果が妥当か、画面やデザイン案が見やすく押しやすいか（文字の濃さ、色覚、ボタンの大きさ、拡大、最初の画面）を調べる。利用者の視点での検証、使い勝手の確認、離脱の原因調べ、UI・UXの点検を頼まれたときに使う。Simulate source-grounded users to test a web app, game, questionnaire or online service before release, find where they drop out, validate a diagnostic or quiz, or check screens for UI/UX problems.
---

# Persona validation

Make many realistic synthetic people, write down **what each of them should get** from the product, and then check automatically whether they get it. Personas here are test fixtures, not marketing portraits.

Reply in the user's language. Keep every number traceable to a source, or label it **assumption**.

## When this works, and when it does not

- It works for: questionnaires and self-checks, onboarding flows, content sites, games and community features, anything where "who reaches what, and who gives up where" matters.
- It does **not** replace real users. Personas built on assumptions can mislead; data-rich personas are better than assumption-based ones (Marshall et al. 2015; Matthews et al. 2012). Say this in every report.
- Self-report cannot catch people who answer consistently in their own favour, or who are unaware of their own behaviour. Design personas for these cases and report which ones the product cannot detect.

## Procedure

Track these as a task list.

0. **Profile the product first** (`references/profile.md`): type, purpose, who it is for and **not** for (negative personas), whether minors, managed devices, sensitive use or interaction between users apply, device shares, stakes. Write it as `profile` in the spec. The generator refuses roles in `not_for` and warns about roles outside `for`. Never test the product against people it is not for; check only that they are not harmed if they arrive by mistake.
1. **Fix the goal.** Write, in one sentence each, what the product must let a user find out or do. These become the expectations. Ask the user if unclear; do not invent goals. Before the first run, write down who the owner and you expect to fail, and why; never add predictions afterwards.
2. **Collect sources for the population.** Who uses it (roles and rough shares), what situations they are in, and typical numbers. Prefer official statistics, peer-reviewed studies and the user's own research. Record each source with sample size (n). Anything without a source is an assumption and is labelled as one.
3. **Write the spec** (`spec.json`, see `references/persona_schema.md`): roles, weights, trait ranges, honesty mix, online layer, generation, devices, languages, and the expectations per role. Start from the closest preset in `examples/presets/` (questionnaire, content, onboarding, shop, community, game, learning, public_service; see `references/domains.md`).
4. **Generate people.** `python3 scripts/make_personas.py spec.json -o personas.json` (deterministic seed). Two populations:
   - **deep users**, who go through the main flow (questionnaire, signup, checkout, game session, lesson);
   - **visitors**, who glance and leave (patience, reading share and entry point matter most).
   Then hand-write 10–30 **edge personas** (full list in `references/persona_schema.md`) the generator will not produce: liars, the self-deceived, people in danger, minors, third parties (professionals, family), people who only read another language, people using auto-translation, assistive-technology users, device extremes, managed devices, shared devices, and **misuse personas with their targets** (`references/misuse.md`).
5. **Write expectations first** for every persona: what must appear, what must not appear, and whether the product can detect their bias (`detectable: false` is allowed and must be reported).
6. **Run them through the real product.** Write a small adapter (see `scripts/run_personas.py`) that answers like the persona and reads what the product shows. Check expectations. Run at a phone width and a desktop width. Then run once more with `--control`: `sabotage()` in the adapter breaks the product in the test page only, and runs that still pass under every fault have expectations that cannot notice a wrong product (`references/verification.md`).
7. **Estimate journeys.** Measure pages (`scripts/measure_pages.py`), then `scripts/journey_sim.py` estimates time on page, drop-out and which goals visitors reach. Its report starts with the assumptions table; keep it there.
7b. **Check screens (UI).** With the `ui` layer, `scripts/ui_audit.py` renders each screen or design mock-up under every persona's device (phones from 320 px to tablets, laptops and desktops, portrait and landscape), font scale, colour vision, dark mode, forced colours and motion setting, and reports contrast, target size, text size, reflow, first-screen goal words, thumb reach, motion, missing names, controls that vanish in forced colours, keyboard focus, external hosts (blocked on managed networks) and load time, per screen, device class and role. It works on any persona file, including personas made before this skill (they get a `ui` block seeded by id). Mechanical checks find problems; still have a few people look at the screen. See `references/ui.md`.
8. **When something fails, decide whose error it is**: the product's, or the persona's expectation. Fix one or the other and write down which, and why. Never silently loosen an expectation.
9. **Optional deeper checks**: exhaustive combination checks for scoring logic (every answer combination; check monotonicity), ablation (remove questions and see how much understanding is lost), interim results (show partial results earlier and measure how many more people get something).
10. **Report** in a table: who passes, who does not reach the goal, where people drop out, which biases go undetected, and every assumption. Add what was **not** tried, the control run, three spot checks repeated by hand, and the decisions you made for the owner (`references/verification.md`). Never write only "all passed".

## Persona layers (details in `references/`)

| Layer | Use | Reference |
|---|---|---|
| Role and goal | What they came for; goal-directed design | `persona_schema.md` |
| Situation | The actual facts of their case, separate from what they answer | `persona_schema.md` |
| Personality | Big Five as continuous levels, not types; optional sensation seeking, Dark Triad, motives, vitality | `personality.md` |
| Honesty | Six response styles, including consistent lying and self-deception | `honesty.md` |
| Online self | Self-presentation, belonging, ideal and multiple selves, behaviour versus self-report | `online.md` |
| Generation and culture | Cohort context as ranges, never stereotypes; bicultural identity; language and auto-translation | `online.md` |
| Context | Device, patience, reading speed and share, entry point | `assumptions.md` |
| UI | Colour vision, one-handed use, presbyopia and zoom, reduced motion, distraction, stress, digital literacy, scanning vs reading | `ui.md` |
| Device and environment | Device class and model size, orientation, input, font scale, dark mode, forced colours, browser (including in-app), network, managed devices (IT governance), shared devices | `devices.md` |
| Misuse | People who would use the product against someone, and the product's own dark patterns | `misuse.md` |
| Profile | Which of all the above apply to this product | `profile.md` |
| Product type | Which layers and edge personas matter for questionnaires, content, onboarding, shops, communities, games, learning, public services | `domains.md` |

## Rules

- **Never base a persona on an identifiable real person** (the user, their family, colleagues, customers or players). Use archetypes compiled from data (Blomkvist 2002). If the user offers their own story, turn it into a general pattern with no names, places or dates.
- Do not use MBTI-style types; use continuous dimensions (McCrae & Costa 1989).
- Treat generation labels as context with wide spread. Do not write "Gen Z users are X".
- Every behaviour multiplier derived from personality is an assumption unless a source gives the size. Keep them small and visible in the spec.
- LLM-generated personas are plausible text, not data. Use an LLM to draft, then tie each attribute to a source or mark it as an assumption.
- Before trusting results, read `references/pitfalls.md` (headless browser locale, stored value formats, random-seed drift, and more).

## Files

- `scripts/make_personas.py` — generate deep users and visitors from a spec (stdlib only).
- `scripts/measure_pages.py` — measure routes with Playwright: characters, blocks, links, what is visible on the first screen.
- `scripts/journey_sim.py` — Monte Carlo of visitors over measured pages; writes a Markdown report with the assumptions table.
- `scripts/ui_audit.py` — check screens and mock-ups under each persona's UI conditions (WCAG 2.2 thresholds; colour-vision simulation).
- `scripts/run_personas.py` — drive the real product with an adapter and check expectations; `--control` breaks the product on purpose to test the expectations themselves.
- `examples/presets/` — starter specs for eight product types, each with an example `profile`.
- `examples/` — a small bilingual demo (a game check page, chosen only because it is short), its spec, adapter and edge personas, used to self-test the scripts.
- `references/` — schema, personality, honesty, online and generation, product types, assumptions with sources, verification, pitfalls, bibliography.

## Packaging

`scripts/build_skill.py` checks this file's front matter against Claude's skill limits and writes `dist/persona-validation.skill` for upload; `--check` validates only.
