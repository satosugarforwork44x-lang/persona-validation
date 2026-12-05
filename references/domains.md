# Starter sets by product type

Starting points, not answers. **Roles and shares are examples (assumptions)**: replace them with your own sources. Each set has a spec in `examples/presets/`; add your expectations, which are product-specific.

The layers are the same for every product type. What changes is which layers matter most and which edge personas you must write by hand.

| Product type | Main layers | Most important edge personas |
|---|---|---|
| Self-check or questionnaire | honesty, personality (N, C), situation vs answers | consistent liar, self-deceived, self-blamer, person in danger, minor, third party answering for someone |
| Information or content site | context (patience, read share, entry), language | arrives by deep link, reads 20%, reads another language, uses auto-translation, screen reader |
| Signup, onboarding, tools | context, personality (C, O), vitality | interrupted halfway and returns, low trust in data collection, expert who skips everything |
| Shop or booking | personality (C, N), risk, honesty (reviews) | compares many tabs and leaves, impulse buyer, buys for someone else, worried about fraud |
| Social network or community | online self, Dark Triad, generation | lurker, curator, harasser or manipulator, target of harassment, minor |
| Game | risk, motives, vitality, online self | thrill seeker, returning player, tired evening player, griefer, younger player |
| Learning or education | personality (C, O), online discussion style | silent participant, dominant poster, learner reading in a second language |
| Public service or help line | context, language, honesty | in crisis, low digital literacy, reads another language, helper acting for someone |

## Self-check or questionnaire

- Keep `truth` and `answers` apart for everyone; the honesty mix matters most here (see `honesty.md`).
- Ask specific behaviours with frequencies as well as general self-ratings, so inconsistent answers can show.
- Results show which answers led to them, never character judgements.
- Sensitive topics: content warnings closed by default, help visible without opening anything, minors get age-appropriate results.

## Information or content site

- Most visitors read about a fifth of a page (Nielsen 2008). Test that the goal word is on the first screen and that links to the goal are near the top.
- Include visitors who arrive on a deep link, from search, and from home.

## Signup, onboarding, tools

- Include personas who stop halfway and come back later; test that progress is kept.
- High-C personas read instructions; low-C personas skip them (direction only; size is an assumption).
- Low vitality (tired, late) means shorter sessions (Ryan & Frederick 1997 for vitality; the session effect is an assumption).

## Shop or booking

- Self-reports about spending are favourable; test with behaviour (what they click), not only what they say (Amichai-Hamburger & Vinitzky 2010 for behaviour versus self-report).
- Include people buying for someone else and people worried about fraud; check that price, total and cancellation terms appear before payment.

## Social network or community

- Self-presentation and belonging differ by personality (Seidman 2013; Gahlot & Imran 2025). Include curators, lurkers and people who post to belong.
- Include harassers or manipulators (Dark Triad; Furnham et al. 2013) and their targets; test blocking, reporting and what the target sees.
- Generation sets context (channels, expectations of transparency), never the oracle.

## Game

| Persona | Layers |
|---|---|
| Thrill seeker | high sensation seeking (Zuckerman & Kuhlman 2000); risky choices |
| Socialiser | high E and A; belonging motive (Seidman 2013); chat-heavy |
| Achiever | achievement or power motive (McClelland & Boyatzis 1982); rankings |
| Lurker | low E; watches, rarely posts |
| Curator | high `ideal_self`; profile and screenshots |
| Griefer or manipulator | Dark Triad high; tests moderation and reporting |
| Returning player | low patience for re-learning; needs a short path back |
| Tired evening player | low vitality; short sessions |
| Younger player | age-appropriate limits; no purchase pressure |

## Learning or education

- In online discussion, personality affected communication type, pattern and engagement, not message length (70 students; Chen & Caropreso 2004). Include silent participants and dominant posters.
- Include learners reading in a second language.

## Public service or help line

- Help must be reachable without reading much: test with low read share and short patience.
- Include people in crisis, low digital literacy, other languages, and helpers acting for someone else.
- Be honest about channels that are hard to reach and show alternatives.
