# Persona schema

A persona is a test fixture: an archetype built from data, with expectations written before the test runs. It represents a pattern of goals, behaviour and motives, not a real or average person (Blomkvist 2002; Pruitt & Grudin 2003).

## Deep user (goes through the main flow)

| Field | Meaning | Example |
|---|---|---|
| `id` | Stable id | `P017` |
| `role` | Role from the spec | `first_time_user`, `returning_customer`, `teacher`, `new_player` |
| `title` | One line a human can picture | "Fills in forms on the phone during a lunch break" |
| `background` | Typical situation, with source ids | "Applies for a benefit for a parent; one in five applicants apply for someone else [S04]" (example) |
| `sources` | Source ids used | `["S04", "S11"]` |
| `traits` | Big Five as z-scores, plus optional layers (see `personality.md`) | `{"O": 0.4, "C": -1.1, "E": 0.2, "A": 0.0, "N": 1.3}` |
| `honesty` | One of six response styles (see `honesty.md`) | `self_deceived` |
| `online` | Self-presentation layer (see `online.md`) | `{"ideal_self": 0.8, "multiple_selves": 0.3, "belonging_need": 0.6}` |
| `generation` | Birth-cohort band, used as context only | `1995-2010` |
| `extra.ui` | UI conditions (layer `ui`, see `ui.md`) | `{"cvd": "deutan", "one_hand": true, "presbyopia": false, "text_zoom": 1.0, "reduced_motion": false, "stress": 0.6, "literacy": "mid", "reading": "scan"}` |
| `context` | Device, language, auto-translation, patience, reading speed, reading share, entry | `{"device": "mobile", "lang": "en", "translate": false}` |
| `truth` | What is actually the case | "Gives up when a form asks for a document they do not have" |
| `answers` | What they will answer or do in the product | product-specific |
| `expect` | What must and must not happen | `{"must": ["list of required documents before step 1"], "must_not": ["error with no way back"]}` |
| `detectable` | Whether the product could notice the gap between `truth` and `answers` | `false` for a consistent liar |

Keep `truth` and `answers` separate. That is what makes it possible to test whether the product notices bias, lying and self-deception.

## Visitor (glances and leaves)

| Field | Meaning | Default source |
|---|---|---|
| `role`, `title`, `weight` | Who, and how common | spec |
| `goal` | What they want to find (a route or `browse`) | spec |
| `entry` | `home`, `link` (deep link to the goal), `search` | spec |
| `device` | `mobile` share | assumption unless you have analytics |
| `patience_s` | Seconds before leaving | see `assumptions.md` |
| `read_share` | Share of text actually read | Nielsen 2008 |
| `speed` | Characters (or words) per minute | language-specific, see `assumptions.md` |
| `lang`, `translate` | Language read; whether auto-translation is used | spec |

## Edge personas to write by hand

The generator samples the middle of the distribution. Always add these by hand when they apply:

- consistent liar (answers coherently in their own favour) — usually `detectable: false`
- inconsistent liar (contradicts themselves) — should be detected
- self-deceived (believes their own account) — often `detectable: false`
- socially desirable responder (looks good) and self-blamer (too harsh on self)
- someone in danger (the product must show safety information first)
- minors (age-appropriate content, no harmful detail)
- third parties (professionals, relatives) who use the product on behalf of someone
- readers of another language, with and without auto-translation
- low vision, screen-reader or one-hand phone users (inclusive design; Marshall et al. 2015)
- device and setting extremes: smallest phone, phone held sideways, tablet in split view, laptop at 150% scaling, large text, dark mode, forced colours, in-app browser from social media, slow network (`devices.md`)
- managed environment: blocked external resources, category web filter, storage cleared on exit; and the IT or procurement reviewer who decides whether the product may be used (`devices.md`)
- shared device and observer: someone else uses the device or can see the screen or history
- interrupted and returning user: leaves halfway, comes back on another device or days later
- assistive technology: screen reader, keyboard only, switch or voice control; low working memory or dyslexia (plain language, short steps)
- operator, moderator or administrator, when the product has a back office
- negative personas (`profile.md`): people the product is not for; check only that they are not harmed if they arrive by mistake
- misuse personas and their targets (`misuse.md`): controlling partner, weaponiser of results, gamer of results, harasser, impersonator, fraudster, scraper, age-gate bypasser, prompt injector, brigade
- by product type: see `domains.md` (for example harassers and their targets in communities, people buying for someone else in shops, helpers acting for someone in public services)

## Expectations

Write expectations as checks a script can run: text that must appear, text that must not appear, a route that must be reachable within N steps, a result category. Each expectation names the source or rule it comes from. If a check fails, decide whether the product or the expectation is wrong, and record the decision.

## Adapter markers

`run_personas.py` checks that every string in `expect.must` appears in the text the adapter returns and that none in `expect.must_not` does. Write expectations as markers the adapter emits, such as `[result]`, `[error]`, `[consent-shown]`: a marker means one observable fact on the screen the persona is on, found by selector, never by searching the whole page for a word. A help link, a footer or a badge can contain the same word and turn a failure into a false pass (see `pitfalls.md`; the same trap is documented in persona-tech and persona-builder `references/handoff.md`).

Personas exported from persona-builder carry one check per goal (`goals[].check`, merged into `expect.must`); each check must be a marker your adapter can emit, or the goal is never tested.

Declare what the adapter can return in a module-level list, `MARKERS = ["[result]", "[error]", ...]`. The run report then lists, under "Expectation markers never returned", every marker named in an expectation that no run returned: outside `MARKERS` it is untestable (a `must` fails every run, a `must_not` passes every run untested); without `MARKERS`, a `must_not` that never appeared is flagged so that someone checks once, with a deliberate bad input, that it can appear.
