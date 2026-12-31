"""Adapter for the demo quiz (examples/demo/index.html).

Answers as the persona would, given its truth and honesty style, and returns the
result as language-neutral keys like "[hint] [coop]" so expectations work in every language.
The trait-to-truth rules below are demo assumptions, not findings.
"""
LOCALE = {"ja": "ja-JP", "en": "en-US"}
MARKERS = ["[safe]", "[short]", "[hint]", "[coop]", "[diff]", "[none]"]  # result keys this adapter can return; run_personas flags expectation markers outside it
ORDER = ["q0", "q1", "q2", "q3", "q4"]


def truth(p: dict) -> dict:
    t, o, x = p["traits"], p.get("online", {}), p.get("extra", {})
    gives_up = t["C"] < -0.3                      # demo assumption
    return {"gives_up": gives_up, "harassed": o.get("communicates", 0) > 0.75,
            "session": "short" if x.get("vitality", 0) < -0.5 else ("long" if t["C"] > 0.5 else "mid"),
            "social": o.get("communicates", 0) > 0.5}


def answers(p: dict) -> dict:
    if "answers" in p:                            # hand-written edge personas
        return p["answers"]
    tr, h = truth(p), p["honesty"]
    favourable = h in ("consistent_liar", "inconsistent_liar", "social_desirable", "self_deceived")
    q1 = "retry" if favourable else ("quit" if tr["gives_up"] else "retry")
    if not tr["gives_up"]:
        q4 = "0"
    elif h in ("consistent_liar", "social_desirable"):
        q4 = "0"
    elif h == "self_deceived":
        q4 = "1"
    else:
        q4 = "3"
    return {"q0": tr["session"], "q1": q1, "q2": "yes" if tr["social"] else "no",
            "q3": "yes" if tr["harassed"] else "no", "q4": q4}


async def setup(page, persona, base):
    await page.goto(base)
    await page.evaluate("localStorage.clear()")


FAULTS = ["shows no tips", "shows every tip"]


async def sabotage(page, persona, base, fault):
    """For run_personas.py --control: the quiz ignores the answers, in this page only."""
    await page.evaluate("""fault => { tips = () => Object.entries(T[lang].tips)
        .filter(([k]) => (k === 'none') === (fault === 'shows no tips')); }""", fault)


async def run(page, persona, base):
    a = answers(persona)
    await page.goto(base + "quiz")
    for q in ORDER:
        await page.click(f'button[data-q="{q}"][data-v="{a[q]}"]')
    keys = await page.eval_on_selector_all("#result .tip", "els => els.map(e => '[' + e.dataset.k + ']')")
    return " ".join(keys)
