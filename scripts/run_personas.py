#!/usr/bin/env python3
"""Drive the real product with each deep persona and check its expectations.

Usage:
    python3 run_personas.py personas.json adapter.py --base URL -o REPORT.md [--width 390 --width 1280]

The adapter is a small Python file you write for your product. It must define:

    async def run(page, persona: dict, base: str) -> str
        Open the product, answer or act as the persona would (use persona["answers"] if
        present, otherwise derive from traits, honesty and truth), and return the text
        the product showed as the result.

Optional in the adapter:
    LOCALE = {"ja": "ja-JP", "en": "en-US"}   # persona language -> browser locale
    async def setup(page, persona, base)       # e.g. clear storage

Checks: every string in expect.must appears in the returned text, no string in
expect.must_not appears, no page errors, no horizontal overflow. Exit code 1 if anything fails.
Requires: pip install playwright && playwright install chromium
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import importlib.util
import json
import sys
from pathlib import Path


def load_adapter(path: Path):
    spec = importlib.util.spec_from_file_location("adapter", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def run_all(personas: list[dict], adapter, base: str, widths: list[int]) -> list[dict]:
    from playwright.async_api import async_playwright
    locales = getattr(adapter, "LOCALE", {})
    out = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for w in widths:
            for ps in personas:
                lang = ps.get("context", {}).get("lang", "en")
                # Explicit locale: headless Chromium is en-US otherwise (references/pitfalls.md).
                page = await browser.new_page(locale=locales.get(lang, "en-US"), viewport={"width": w, "height": 900})
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                if hasattr(adapter, "setup"):
                    await adapter.setup(page, ps, base)
                try:
                    text = await adapter.run(page, ps, base)
                except Exception as e:  # report, keep going
                    text, errors = "", errors + [f"adapter: {e}"]
                overflow = await page.evaluate("document.documentElement.scrollWidth - innerWidth")
                exp = ps.get("expect", {})
                missing = [s for s in exp.get("must", []) if s not in text]
                present = [s for s in exp.get("must_not", []) if s in text]
                ok = not (missing or present or errors or overflow > 1)
                out.append({"id": ps["id"], "role": ps["role"], "honesty": ps.get("honesty"), "width": w,
                            "ok": ok, "missing": missing, "present": present, "errors": errors, "overflow": overflow,
                            "detectable": ps.get("detectable", True)})
                await page.close()
        await browser.close()
    return out


def report(rows: list[dict], path: Path) -> int:
    fails = [r for r in rows if not r["ok"]]
    L = ["# Persona run", "", f"{len(rows)} runs, {len(fails)} failed.", "",
         "| Role | Runs | Passed |", "|---|---|---|"]
    by = collections.defaultdict(list)
    for r in rows:
        by[r["role"]].append(r)
    for role, rs in sorted(by.items()):
        L.append(f"| {role} | {len(rs)} | {sum(r['ok'] for r in rs)} |")
    L += ["", "## By honesty style", "", "| Style | Runs | Passed | Detectable by the product |", "|---|---|---|---|"]
    byh = collections.defaultdict(list)
    for r in rows:
        byh[r["honesty"]].append(r)
    for h, rs in sorted(byh.items(), key=lambda x: str(x[0])):
        L.append(f"| {h} | {len(rs)} | {sum(r['ok'] for r in rs)} | {'no' if not rs[0]['detectable'] else 'yes'} |")
    L += ["", "## Failures", "", "Decide for each: is the product wrong, or the expectation? Record the decision.", ""]
    for r in fails[:200]:
        L.append(f"- {r['id']} ({r['role']}, {r['width']}px): missing {r['missing']} present {r['present']} errors {r['errors']} overflow {r['overflow']}")
    if not fails:
        L.append("- none")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(rows) - len(fails)}/{len(rows)} passed -> {path}")
    return 1 if fails else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("personas", type=Path)
    ap.add_argument("adapter", type=Path)
    ap.add_argument("--base", required=True)
    ap.add_argument("--width", action="append", type=int, default=None)
    ap.add_argument("-o", "--out", type=Path, default=Path("REPORT.md"))
    a = ap.parse_args()
    personas = json.loads(a.personas.read_text(encoding="utf-8"))["deep"]
    rows = asyncio.run(run_all(personas, load_adapter(a.adapter), a.base, a.width or [390, 1280]))
    sys.exit(report(rows, a.out))


if __name__ == "__main__":
    main()
