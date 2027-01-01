# persona-validation

[日本語](README.md) · **English** · [Deutsch](README.de.md)

A skill for building many realistic, source-grounded personas and using them to test a web app, questionnaire, game or online service before real users see it.

Sister skills: [persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder) (design personas from research), [persona-tech](https://github.com/satosugarforwork44x-lang/persona-tech) (technical tools), [persona-biz](https://github.com/satosugarforwork44x-lang/persona-biz) (business cases).

## What you get

- **Many viewpoints**: 150–350 personas per run (bundled presets), each with 14 fields such as personality, honesty, generation, device and online self-presentation — people a single maker would not think of
- **Fewer tokens**: screens are measured by a script and only the result is read. Well-known public web app 2048: 61,277 characters of source, 1,429 characters of measurement (about 2.3%)
- **Repeatable**: every random draw is seeded from the persona id, so the same spec gives the same people (checked twice for all 9 bundled specs). The page measurement matched on both runs

How this was measured: [docs/EFFECTS.md](docs/EFFECTS.md) (measured 2027-01-01)

## What it does

| Step | Contents |
|---|---|
| Profile the product first | Who it is for and not for (so personas who would never use it are not applied), minors, managed devices, sensitive use, interaction between users, device shares |
| Build personas | Role and goal, personality (Big Five as continuous values), honesty (six styles), online self-presentation, generation, culture and language, device, patience, reading speed |
| Write expectations first | What each person must get, what must not appear, and whether the product can detect their bias |
| Run them through the real product | Playwright answers as each persona and checks the expectations (phone and desktop widths) |
| Estimate journeys | Time on page, drop-out and goal reach, by Monte Carlo with sourced assumptions |
| Check misuse | People who would use the product against someone (controlling partner, weaponiser of results, harasser, impersonator and more), their targets, and the product's own dark patterns |
| Check screens (UI) | Give personas a device (from 320 px phones to tablets, laptops and desktops, portrait and landscape), font scale, dark mode, forced colours, in-app browser, network, managed device, colour vision, one-handed use, presbyopia, reduced motion and stress, then check screens and design mock-ups against WCAG 2.2 thresholds (contrast, target size, text size, reflow, goal words on the first screen, controls that vanish in forced colours, keyboard focus, external requests, load time), by device class |
| Report | Assumptions table first; estimates are labelled as estimates |

## Principles

- Personas are **people for testing**, not marketing portraits.
- Keep the "actual situation" separate from the "answers". This shows whether the product can detect consistent lying or self-deception.
- Every number has a source; anything without one is labelled an assumption.
- Never base a persona on a real person (yourself, your family, colleagues, customers or players).
- Treat personality as continuous dimensions, not types such as MBTI. Treat generation as context, not a stereotype.

## Usage

To build roles from user research, make design personas with [persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder) first and export them with `export_spec.py --target validation`. Make each goal's check a marker the adapter reads from the screen the persona is on (`references/persona_schema.md`, "Adapter markers").

To use it as a skill, add this repository folder to Claude as a skill (`SKILL.md` is the entry point).

To use only the scripts:

```bash
pip install playwright && playwright install chromium
python3 scripts/check_docs.py      # README and SKILL match the repository (paths, counts)
cd examples && ./selftest.sh        # run everything on the demo (reports in /tmp/pv-selftest)
```

For your own product:

1. Pick the closest product type in `examples/presets/` and write `spec.json` (roles, shares, personality offsets, languages, expectations).
2. `python3 scripts/make_personas.py spec.json --edge edge.json -o personas.json`
3. Write an `adapter.py` for your product (`examples/adapter_demo.py` is the model).
4. `python3 scripts/run_personas.py personas.json adapter.py --base URL -o REPORT.md` (run it again with `--control` to break the product on purpose and see whether the expectations notice)
5. `python3 scripts/measure_pages.py --base URL --routes "" page1 page2 --locale ja-JP --locale en-US -o pages.json`
6. `python3 scripts/journey_sim.py personas.json pages.json journey.json -o JOURNEY.md`
7. `python3 scripts/ui_audit.py personas.json --config ui.json -o UI.md` (works on existing persona files too)

## Contents

| Path | Contents |
|---|---|
| `docs/EFFECTS.md` | How the effects were measured, and the results |
| `SKILL.md` | Procedure and rules |
| `references/persona_schema.md` | Persona fields; edge personas to write by hand |
| `references/personality.md` | Big Five, sensation seeking, Dark Triad, motives, vitality |
| `references/honesty.md` | Six honesty styles and what they mean for product design |
| `references/online.md` | Online self-presentation, generation, culture and language |
| `references/domains.md` | Starting points by product type (questionnaires, content sites, signup and onboarding, shops, social networks, games, learning, public help services) |
| `references/profile.md` | Step 0: the product profile |
| `references/devices.md` | Devices, orientation, input, OS settings, browsers (including in-app), networks, managed devices (IT governance) |
| `references/misuse.md` | Misuse personas and the product's own dark patterns |
| `references/ui.md` | UI layer: seeing, touching, attending, reading, trusting; thresholds and sources |
| `references/assumptions.md` | Behaviour assumptions and sources |
| `references/verification.md` | Checking the run itself: predictions first, control run, spot checks, decisions made for the owner |
| `references/pitfalls.md` | Common traps (headless browser locale, stored value formats, random-seed drift and more) |
| `references/bibliography.md` | Bibliography (PDFs not included, for copyright reasons) |
| `examples/presets/` | Spec templates for the eight product types above |
| `examples/` | A small demo for self-testing (a game check page, only because it is short), spec, adapter, edge personas |
| `scripts/` | Generation, running, measuring and estimating (Python; generation and estimating use the standard library only) |

## Install as a Claude skill

```bash
python3 scripts/build_skill.py          # checks SKILL.md and writes dist/persona-validation.skill
python3 scripts/build_skill.py --check  # check only
```

- **Claude (app)**: add `dist/persona-validation.skill` as a skill, where your organisation allows uploads. A skill with the same name is replaced as a whole.
- **Claude Code**: unzip it and put the `persona-validation/` folder in `~/.claude/skills/` (personal) or a project's `.claude/skills/`.
- Checked: `name` in lowercase letters, digits and hyphens, at most 64 characters; `description` at most 1,024 characters, no angle brackets. `.git`, `dist` and caches are left out.

## Limits

- Personas do not replace real users. Data-based personas are more trustworthy than assumption-based ones.
- People who answer consistently in their own favour, or who are unaware of their own behaviour, cannot be detected by self-report alone.
- Converting personality into behaviour is an assumption unless a source gives the size of the effect.

## License

MIT (see `LICENSE`). Papers listed in `references/bibliography.md` are not included.
