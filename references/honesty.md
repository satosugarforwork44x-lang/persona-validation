# Honesty layer: six response styles

Self-reports are biased. Two traditions describe the bias: self-deception (favourable but honestly held self-descriptions) versus impression management (favourable self-descriptions given to others), and enhancement (claiming positive attributes) versus denial (rejecting negative ones). Across three studies, impression management items loaded together, while self-deception split into enhancement and denial (Paulhus & Reid 1991).

Each persona gets one style. Write its `truth` and its `answers` separately.

| Style | What the persona does | Typical share in tests | Should the product detect it? |
|---|---|---|---|
| `honest` | Answers match the truth | majority | — (must get the right result) |
| `consistent_liar` | Answers coherently in their own favour, everywhere | a few | Usually **cannot**. Mark `detectable: false` and report it as a limit |
| `inconsistent_liar` | Favourable answers that contradict each other | a few | **Should**: contradictions between general and specific questions |
| `self_deceived` | Believes a favourable account of themselves (self-deceptive enhancement) | several | Partly: through behaviour-specific questions, not self-ratings |
| `social_desirable` | Presents well to others (impression management) | several | Partly: same as above |
| `self_blame` | Too harsh on themselves | a few | The product must not confirm harsh self-judgement |

## Self-serving explanations

People explain their own good outcomes by themselves and bad outcomes by circumstances; this self-serving attributional bias is large and widespread (meta-analysis of 266 studies, d=0.96; Mezulis et al. 2004). The simple "I explain myself by the situation, others by their character" pattern is close to zero overall, but appears for negative events and close relationships (meta-analysis of 173 studies; Malle 2006). In disputes, people report less of their own negative behaviour and more of the other side's (Rowen & Emery 2018).

## Design consequences for the product under test

- Ask **specific behaviours with frequencies** ("how many times in the last month…") as well as general self-ratings, and compare them. Inconsistent liars and some self-deceived personas show up as gaps.
- Ask about **the other person** too, and look for one-sided patterns (only the other side is at fault).
- Show results as "which answers led to this", not as character judgements. People accept and act on results they can trace.
- Report the limit plainly: consistent liars and the fully self-deceived cannot be caught by self-report alone.

## Mix for a test population

There is no published share of each style for product users. Use a mix as an **assumption**, for example 60% honest, 10% social desirable, 10% self-deceived, 7% self-blame, 7% inconsistent liar, 6% consistent liar, and report results per style. The point is coverage, not prevalence.
