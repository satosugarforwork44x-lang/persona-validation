# Pitfalls learned the hard way

| Pitfall | What happens | Fix |
|---|---|---|
| Headless browser locale | Headless Chromium reports `en-US`. A product that picks its language from `navigator.language` renders English, and every text check fails or every reading-time estimate changes. | Create pages with an explicit locale (`browser.new_page(locale='ja-JP')`) and test each language on purpose. |
| Stored value format | Tests write `localStorage.setItem('lang', 'ja')` while the product reads with `JSON.parse`, so the value is silently ignored. | Write values in the same format the product reads (`JSON.stringify('ja')`). |
| Random-seed drift | Adding personas to a generator that draws from one random stream reshuffles everyone after them; results move although nothing changed. | Seed each persona from its id (`random.Random(id)`); report sample sizes next to every percentage. |
| Model lags the product | The simulation still assumes an old behaviour (for example, that foreign visitors read the native-language pages through translation, after the product began choosing the language from the browser). | When a product change alters how users arrive, update the simulation in the same commit. |
| Expectation matched anywhere on the page | The adapter returns the whole page text, so an expected word found in a help link, footer or badge passes a goal the persona never reached (in persona-tech, one such fix turned 96 correct failures into 122 false passes). | Emit markers for facts read by selector from the screen the persona is on (`persona_schema.md`, "Adapter markers"). |
| Green runs that cannot fail | Expectations are empty or too weak, so the run passes whatever the product shows. | Run `run_personas.py --control` with one fault that shows too little and one that shows too much (`verification.md`). |
| Loosening expectations | A failing test is "fixed" by weakening the expectation. | Decide whether the product or the persona is wrong; write the decision down. |
| Personas from real people | A persona copied from the user's own life, family or players leaks identity and biases the test. | Archetypes only; strip names, places, dates and unusual details. |
| Stereotyped generations | "Gen Z users want X" becomes a test oracle. | Generation sets context; personality varies within it. |
| Self-report as truth | The persona answers well, so the product "passes". | Keep `truth` separate from `answers`; include liars and the self-deceived. |
| Only the middle | Generated personas cluster near the mean; edge cases never appear. | Add edge personas by hand (see `persona_schema.md`). |
| Hidden assumptions | Numbers in a report look like measurements. | Assumptions table first; label estimates as estimates. |
| One width | A layout that works on desktop overflows on a phone. | Run at 390 px and 1280 px at least; check horizontal overflow. |
| Content warnings in tests | Text checks fail because sensitive content is collapsed behind a warning, or pass because the warning is missing. | Test both: the warning is closed by default, and the content is right when opened. |
| A fresh page per persona | On a large single-file app, opening a new browser page for every persona takes seconds each; hundreds of personas time out. | Reuse one page per width and locale, reset state in the adapter's `setup()`, run a few pages in parallel (`--jobs`). |
| Adapter ignores honesty | The adapter answers from traits only, so every honesty style passes and the "by honesty" table means nothing. | Make `answers()` depend on `persona["honesty"]`; `run_personas.py` warns when it does not. |
| Goals reachable only through menus | If the home page does not link to a goal, the estimate depends on how many visitors explore menus (the `explore` assumption). | Report goals that need menus separately; if possible, compare with a second, independent model before trusting the number. |

