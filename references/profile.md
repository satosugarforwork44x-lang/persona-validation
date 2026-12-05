# Step 0: product profile

Decide what the product is **before** generating anyone. Personas that would never use the product make the results look worse or better for the wrong reasons. The profile also decides which layers, devices and edge personas apply.

Write it in the spec as `profile`. `make_personas.py` refuses roles listed in `not_for` and fills device shares from the profile.

## Questions to answer

| Field | Question | Example values |
|---|---|---|
| `type` | Which product type (see `domains.md`)? | `questionnaire`, `content`, `onboarding`, `shop`, `community`, `game`, `learning`, `public_service`, `internal_tool` |
| `purpose` | One sentence: what must a user be able to find out or do? | "Find out whether a child has taken on an adult role, and where to get help" |
| `for` | Who it is for (roles) | `["parent", "adult_child", "professional"]` |
| `not_for` | Who it is not for: **negative personas** (Cooper et al. 2007). Do not test the product against them; at most check that they are not harmed if they arrive by mistake | `["small children", "people looking for legal representation"]` |
| `arrives_by_mistake` | Who may land here anyway, and what they must see | `[{"role": "searching for a lawyer", "must": ["this is not legal advice", "where to find legal help"]}]` |
| `minors` | Can minors use it? | `false`, `"with_guardian"`, `true` |
| `devices` | Shares by device class (`devices.md`). From analytics if the product exists; otherwise an assumption | `{"phone": 0.75, "tablet": 0.1, "laptop": 0.1, "desktop": 0.05}` |
| `entry` | Where people come from | search, social media in-app browser, QR code, internal portal |
| `managed` | Share of users on managed (company or school) devices and networks | `0.1` for consumer sites; `0.9` for internal tools |
| `sensitive` | Does using it reveal something about the user (health, family conflict, money, sexuality, job search)? | `true` → shared-device and observer personas are required |
| `interacts` | Do users interact with each other or with an AI? | `true` → misuse personas (`misuse.md`) are required |
| `stakes` | What happens if a user is misled or harmed | `low`, `medium`, `high` |

## What the profile switches on

| If | Then |
|---|---|
| `minors` is not `false` | minor personas, age-appropriate expectations, guardian personas |
| `sensitive` | shared-device user, observer (someone looking at the screen or history), quick exit, clearing stored answers |
| `interacts` | misuse personas: harasser, impersonator, spammer, manipulator, and their targets |
| `managed` > 0 | managed-device personas: blocked sites and fonts, old browser, no installs |
| any `stakes` above `low` | the product's own dark patterns are checked too (`misuse.md`) |
| `type` is `internal_tool` | operators and administrators are deep users; visitors are few; device shares lean to laptops |

## Check after generating

- Every role in the spec appears in `for` or `arrives_by_mistake`.
- No role appears in `not_for`.
- Device shares and languages match the profile, not the defaults.
- The report starts with the profile, so readers know who the results are about.
