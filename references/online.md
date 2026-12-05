# Online self, generation and culture

People do not behave online exactly as they say they do, and they present themselves differently on different platforms. Add this layer for social features, communities, games with chat or profiles, and any product used mainly on phones.

## Online self-presentation

| Finding | Source | How to use it in personas |
|---|---|---|
| In 184 undergraduates, high agreeableness and neuroticism best predicted using Facebook for belonging; extraversion went with more frequent communication; self-presentation was best predicted by low conscientiousness and high neuroticism. | Seidman 2013 | `belonging_need` ↑ with A and N; `self_presentation` ↑ with N and low C; `communicates` ↑ with E |
| In 101 Indian university students (18–25), extraversion negatively predicted idealised persona curation; neuroticism was positively associated with the "ideal self" and "multiple selves". | Gahlot & Imran 2025 | `ideal_self` and `multiple_selves` ↑ with N, `ideal_self` ↓ with E. Small convenience sample: use direction only |
| With self-reports, personality was less related to Facebook use than expected, and the motivation to communicate mattered. | Ross et al. 2009 | Do not infer usage only from traits; give each persona a motive |
| When self-reports were replaced by objective measures of what users uploaded, the link between personality and Facebook behaviour was strong. | Amichai-Hamburger & Vinitzky 2010 | Test **behaviour** (what they post, click, share), not just what personas would say about themselves |
| In 503 students, conscientiousness and openness, education, income and life satisfaction predicted social media use; the other factors did not. | Özgüven & Mucan 2013 | Add education and income as context when they matter |
| Personality can be inferred from social network profiles, both from what people share and how they say it (survey of methods). | Kaushal & Patwardhan 2018 | Privacy check: a product that profiles users from their content must say so |
| Personality affected communication type, pattern and engagement in online discussion, but not message length (70 students). | Chen & Caropreso 2004 | Forums and team chat: vary who starts threads, who replies, who stays silent |

Fields added by this layer (0–1 unless stated): `ideal_self`, `multiple_selves`, `belonging_need`, `self_presentation`, `communicates`, `lurker` (reads, rarely posts), `motive` (`communicate`, `belong`, `present`, `inform`, `play`).

## Generation (cohort) as context, never as a stereotype

| Finding | Source | Caution |
|---|---|---|
| Gen Z (roughly born 1995–2010) are described as true digital natives; core behaviours are anchored in a search for truth: individual expression, avoiding labels, mobilising for causes, belief in dialogue. | Francis & Hoefel 2018 (McKinsey, survey in Brazil; sample size not given in the attached copy) | Consultancy report; use for scenarios, not numbers |
| A study of more than 750 Gen Z students at 15 US institutions described their learning, engagement and communication preferences. | Seemiller & Grace, "Generation Z: Educating and Engaging the Next Generation of Students" (practice article; year not shown in the attached copy) | US college students only |
| Narcissism scores of US college students rose 0.33 SD from 1982 to 2006 (85 samples, n=16,475). | Twenge et al. 2008 | One study of one population |

Use generation to set **context** (device, channels, expectations of speed and transparency) and keep personality spread **within** each generation as wide as in any other.

## Culture and language

- Bicultural people differ in how compatible they feel their two cultural identities are (bicultural identity integration; Benet-Martínez & Haritatos 2005). Include personas who switch language or norms by context.
- Add readers of another language: some read only that language, some use the browser's auto-translation (slower and shallower reading is an **assumption**), some read the product's language a little.
- Headless browsers default to `en-US`. If the product picks its language from the browser, set the locale explicitly in tests (see `pitfalls.md`).

## Games and communities: typical persona set

Build from the layers above, each with a source or an assumption:

| Persona | Layers |
|---|---|
| Thrill seeker | high sensation seeking; risky choices |
| Socialiser | high E and A; belonging motive; chat-heavy |
| Lurker | low E; reads, rarely posts |
| Curator | high `ideal_self`; profile and screenshots |
| Griefer or manipulator | Dark Triad high; tests moderation and reporting |
| Returning player | low patience for re-learning; needs a short path back |
| Tired evening player | low vitality; short sessions |
| Younger player | age-appropriate limits; no purchase pressure |
