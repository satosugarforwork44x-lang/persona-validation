# UI layer: seeing, touching, attending, reading, trusting

Devices, settings, browsers, networks and managed environments are in `devices.md`.

Use this layer to check screens and design mock-ups, not only flows. Each persona gets UI attributes; `scripts/ui_audit.py` renders the real page (or a mock-up) under each persona's conditions and measures what can be measured.

## Attributes

| Attribute | Values | Default share | Source / status |
|---|---|---|---|
| `cvd` (colour vision) | `none`, `protan`, `deutan` | Japan: men about 5%, women about 0.2%; Northern European men about 8% | Japanese Ophthalmological Society and Japan Ophthalmologists Association (2013); Nakamura (2023) |
| `one_hand` | true / false | 49% of phone users touching the screen held it one-handed; 36% cradled it, 15% used two hands | Hoober 2013 (observations of more than 1,300 people) |
| `presbyopia` (needs larger text) | true / false | rises from the 40s | assumption for the share; use your own age data |
| `text_zoom` | 1.0, 2.0 | a minority | assumption; WCAG requires text to work at 200% |
| `reduced_motion` | true / false | a minority | assumption; the OS setting exists on all major platforms |
| `distracted` | true / false | phone users on the move | assumption |
| `stress` | 0–1 | high in crisis or conflict | assumption; set per role |
| `digital_literacy` | low / mid / high | | assumption; set per role |
| `reading` | `scan` / `read` | most visitors scan | direction from Nielsen 2008 (about 20% of words read) |

## Checks in `ui_audit.py`

| Check | Threshold | Source |
|---|---|---|
| Text contrast | 4.5:1; large text (≥ 24 px, or ≥ 18.66 px bold) 3:1 | WCAG 2.2, SC 1.4.3 (AA) |
| Contrast under colour-vision simulation | same thresholds after simulating protan and deutan vision | WCAG 1.4.3 with a simulation (Machado, Oliveira & Fernandes 2009 matrices); the simulation is an approximation |
| Target size | at least 24 × 24 CSS px or enough spacing (AA); 44 × 44 recommended (AAA, 2.5.5) | WCAG 2.2, SC 2.5.8 and 2.5.5 |
| Reflow | no horizontal scrolling at 320 CSS px width | WCAG 2.2, SC 1.4.10 (AA) |
| Smallest text | flag text under 12 px for everyone and under 16 px for `presbyopia` personas | assumption (WCAG has no minimum size) |
| First screen | the goal words are visible without scrolling | direction: Nielsen Norman Group 2018 (about 57% of viewing time above the fold, 74% in the first two screens) |
| Thumb reach | primary actions in the top corners are hard for one-handed users | direction: Hoober 2013 and later thumb-zone work; the zone boundaries are an assumption |
| Motion | animations still running when reduced motion is requested | WCAG 2.2, SC 2.3.3 (AAA) and the `prefers-reduced-motion` media query |
| Names | images without `alt`, buttons and links without an accessible name | WCAG 2.2, SC 1.1.1 and 4.1.2 (A) |

These checks are mechanical. They catch problems; they do not prove a design is good. Always combine with a few people looking at the screen ("find X: where do you tap first?").

## Personas to cover in every UI check

| Persona | Conditions |
|---|---|
| Phone, one hand, on the move | 390 px, `one_hand`, `distracted`, `scan` |
| Older reader | `presbyopia`, `text_zoom` 2.0 |
| Red–green colour vision | `deutan` or `protan` |
| Reduced motion | `reduced_motion` |
| Under stress | high `stress`, low patience: needs the next step and help without reading much |
| Low digital literacy | plain labels, no icon-only buttons |
| Desktop, careful reader | 1280 px, `read` |

## Design mock-ups

Mock-ups are often fixed-width boards (for example 390 px). Skip the reflow check for them and say so in the report; check reflow again on the built page. Replace template variables (for example `{{accent}}`) with their default values before measuring, and say which values were used.

## First impression and trust

Mechanical checks cannot measure whether a page feels official, intimidating or safe. Record the product's own design requirements (for example "calm, not official-looking, green, rounded type") as expectations and check them by looking, with the persona conditions above in mind.
