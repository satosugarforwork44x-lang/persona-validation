# Misuse personas, and the product as a source of harm

Ordinary personas ask "can this person reach their goal?". Misuse personas ask "what must this product **not** let someone do to another person, or to itself?" (misuse cases: Sindre & Opdahl 2005). Write them whenever the profile says `interacts`, `sensitive` or `stakes` above `low` (`profile.md`).

Personas here describe **intent and what the product must do about it**. They are not attack instructions: write expectations ("the result cannot be shared without the user choosing to"), not methods.

## Who misuses

| Persona | Intent | Typical product types | The product must |
|---|---|---|---|
| Controlling partner or family member | watch, check or coerce someone on a shared or known device; most abuse uses ordinary features, not spyware (Freed et al. 2018, n=89) | anything sensitive, location, messaging, family apps | keep nothing sensitive visible on return; let the user clear stored answers; offer a quick exit; never send a result anywhere the user did not choose |
| Weaponiser | use a result or a statement from the product against someone else (in a dispute, at school, at work) | self-checks, diagnostics, reports | show results as "your answers led to this", never as a verdict about a person; say what the result cannot be used for |
| Gamer of the result | answer to get the label they want (consistent liar, `honesty.md`) | self-checks, applications, rankings | report which biases cannot be detected; never claim more certainty than self-report gives |
| Harasser or manipulator | hurt, frighten or deceive other users (Dark Triad high; Furnham et al. 2013) | communities, games, comments | block, mute and report reachable in two steps; what the target sees; no amplification of a pile-on |
| Impersonator | pose as someone else, an official, or the product itself | communities, support chats, shops | verified marks cannot be copied; official contact routes stated |
| Fraudster or spammer | money, accounts, links | shops, communities, sign-up | rate limits, warnings on outgoing links, no payment details in chat |
| Scraper or bot | copy content, collect personal data | any public product | no personal data in public pages or URLs |
| Age-gate bypasser | a minor claiming to be an adult, or the reverse | games, communities, adult content | safety information does not depend on the age answer alone |
| Prompt injector | instructions hidden in input to make an AI feature act against the user | products with AI features | the AI treats user-supplied content as data; actions with effect need confirmation |
| Brigade | many accounts acting together (reviews, votes, reports) | reviews, rankings, reporting | one person cannot multiply their weight; mass reports are reviewed, not automatic |

Also write the **target** of each misuse persona (the watched partner, the harassed player, the person a result is used against) and check what they see.

## The product as a source of harm

A product can manipulate its own users. Check the product against the dark-pattern strategies described by Gray et al. (2018): **nagging** (repeated interruptions), **obstruction** (making an action harder than needed, such as leaving or cancelling), **sneaking** (hiding costs or consequences), **interface interference** (visual tricks that favour one choice), **forced action** (requiring something unrelated to continue).

Write them as `must_not` expectations for every persona, for example:

- leaving, cancelling or deleting takes no more steps than joining;
- the result or the help information is not behind sign-up or sharing;
- no countdowns, streaks or loss messages designed to keep people in when stakes are high;
- for people under stress or in crisis, nothing urges them to stay or to share.

Engagement features that are fine in a game can be harmful in a help service. Decide per profile.

## In the report

List each misuse persona, what the product does about it, and whether that was tested automatically, by hand, or not at all. Untested misuse is a finding, not a pass.
