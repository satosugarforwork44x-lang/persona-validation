# Personality layer

## Core: Big Five as continuous levels

Use five continuous dimensions — Openness (O), Conscientiousness (C), Extraversion (E), Agreeableness (A), Neuroticism (N) — stored as z-scores (mean 0, SD 1). Describe a persona with words only at the extremes (|z| ≥ 1).

- **Do not use type labels such as MBTI.** In 468 adults (267 men, 201 women, ages 19–93), the MBTI did not measure dichotomous types; its four indices behaved as continuous dimensions that overlap with four of the five factors (McCrae & Costa 1989).
- **Conscientiousness predicts persistence at tasks.** A meta-analysis of the Big Five and job performance found conscientiousness to be the most consistent predictor across occupations (Barrick & Mount 1991; the attached copy is a scan, so sample sizes were not re-checked). Using it to scale patience or completion in a product is an **assumption**; keep the multiplier small.
- **If you write your own trait items**, one scale should measure one construct; check with factor analysis (Briggs & Cheek 1986).

## Optional layers (use when the product needs them)

| Layer | What it adds | Source | Typical use |
|---|---|---|---|
| Sensation seeking and risk | Generalised risk-taking across six areas was related to impulsive sensation seeking, aggression and sociability, not to neuroticism (n=260). | Zuckerman & Kuhlman 2000 | Shops and finance (impulse, risky offers), safety messages, games (risky choices) |
| Dark Triad | Machiavellianism, narcissism and subclinical psychopathy share a core of callous manipulation. | Furnham, Richards & Paulhus 2013 (review) | Harassment, scams and manipulation in any feature where people interact; moderation tests |
| Narcissism by cohort | NPI scores of US college students rose 0.33 SD from 1982 to 2006 (85 samples, n=16,475). | Twenge et al. 2008 | Only as a range for self-promotion features; one study, US students, do not generalise |
| Motives | Power, affiliation and achievement motives (the leadership motive pattern) predicted managerial advancement over the long term. | McClelland & Boyatzis 1982 (attached copy is a scan; details not re-checked) | Competitive versus social versus mastery orientation in teams, learning and games |
| Vitality and energy | Subjective vitality covaries with well-being and physical symptoms, and is lower in people with chronic pain (six studies). | Ryan & Frederick 1997 | Fatigue: long sessions, late-night use, health and care apps |
| Online discussion style | In 70 students grouped by Big Five profile, personality affected communication type, pattern and task engagement, but not message length. | Chen & Caropreso 2004 | Forums, chat, collaborative tasks |

## Sampling

- Sample each dimension independently from N(0, 1) unless the spec gives role offsets (for example, a role you know skews conscientious). Independence is an **assumption**; real dimensions correlate a little.
- Clip at ±2.5 to avoid caricatures.
- Use role offsets only with a source.

## From traits to behaviour (all assumptions unless sourced)

`make_personas.py` maps traits to context with small, visible multipliers in the spec, for example:

| Context | Default mapping | Status |
|---|---|---|
| Patience | × (1 + 0.10·C − 0.10·N) | assumption |
| Reading share | × (1 + 0.10·O) | assumption |
| Risky choices (purchases, bets, in-game risks, fast decisions) | probability ↑ with sensation seeking | direction from Zuckerman & Kuhlman 2000; size is an assumption |
| Social features use | ↑ with E for communication | direction from Seidman 2013; size is an assumption |

Report these as assumptions and show how results change when they are set to zero (no personality effect). If the conclusion flips, the conclusion depends on the assumption.

## Data-driven personas from interviews

When you have interviews, cluster behaviours first and then write personas, as in the study that interviewed 53 peer-nominated engineering innovators and derived 10 personas (Ferguson et al. 2017).
