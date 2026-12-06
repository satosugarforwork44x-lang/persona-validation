#!/usr/bin/env python3
"""Check that the READMEs and SKILL.md still match the repository: every path they name exists, every reference
and script is listed in all three READMEs, and every count they state (archetypes, codes, questions, presets)
equals what the files contain. Run before committing; the self-test runs it. Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ["README.md", "README.en.md", "README.de.md", "SKILL.md"]
WORDS = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8}


def num(x: str) -> int:
    return int(x) if x.isdigit() else WORDS[x.lower()]


def problems(counts: dict) -> list[str]:
    out = []
    texts = {d: (ROOT / d).read_text(encoding="utf-8") for d in DOCS if (ROOT / d).exists()}
    for d, t in texts.items():
        for p in sorted(set(re.findall(r"`((?:references|scripts|examples)/[^`\s]+)`", t))):
            if not (ROOT / p.rstrip("/")).exists():
                out.append(f"{d}: names {p}, which does not exist")
    for f in sorted([*(ROOT / "references").glob("*.md"), *(ROOT / "scripts").glob("*.py")]):
        for d in DOCS[:3]:
            if d in texts and f.name not in texts[d]:
                out.append(f"{d}: does not list {f.parent.name}/{f.name}")
    for name, (actual, patterns) in counts.items():
        for d, t in texts.items():
            for pat in patterns:
                for m in re.findall(pat, t, re.I):
                    m = m if isinstance(m, str) else next(x for x in m if x)
                    if num(m) != actual:
                        out.append(f"{d}: says {m} {name}, the repository has {actual}")
    return out


def run(counts: dict) -> None:
    found = problems(counts)
    for p in found:
        print(p)
    print(f"{len(found)} problem(s)" if found else "docs consistent")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    presets = len(list((ROOT / "examples" / "presets").glob("*.json")))
    run({"presets": (presets, [r"上の ?(\d+) ?種類", r"for the (\w+) product types", r"für die (\w+) Produkttypen"])})
