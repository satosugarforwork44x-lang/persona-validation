#!/usr/bin/env python3
"""Drive the real product with each deep persona and check its expectations.

Usage:
    python3 run_personas.py personas.json adapter.py --base URL -o REPORT.md [--width 390 --width 1280] [--control]

The adapter is a small Python file you write for your product. It must define:

    async def run(page, persona: dict, base: str) -> str
        Open the product, answer or act as the persona would (use persona["answers"] if
        present, otherwise derive from traits, honesty and truth), and return the text
        the product showed as the result.

Optional in the adapter:
    LOCALE = {"ja": "ja-JP", "en": "en-US"}   # persona language -> browser locale
    async def setup(page, persona, base)       # reset state (pages are reused across personas)
    async def sabotage(page, persona, base, fault)   # break the product on purpose, in this page only (for --control)
    FAULTS = ["name", ...]                     # faults sabotage() can cause; each run is repeated for each

--control: runs the same personas after sabotage(). A run that still passes under every fault has expectations that
cannot notice a wrong product, so its pass in the normal run proves less than it seems (references/verification.md).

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
import re
import sys
from pathlib import Path


def load_adapter(path: Path):
    spec = importlib.util.spec_from_file_location("adapter", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod



MARKER = re.compile(r"\[[^\[\]\s]+\]")


def marker_coverage(personas: list[dict], rows: list[dict], emits: set | None = None) -> list[str]:
    """Markers named in expectations that no run ever returned. A `must` marker the adapter never emits fails every
    run for the wrong reason; a `must_not` marker it never emits passes every run without being tested
    (references/persona_schema.md, "Adapter markers"). A marker the adapter declares in MARKERS but no run returned
    is noted only for `must_not` when the adapter declares nothing: then nobody knows whether it can appear."""
    seen = {m for r in rows for m in r.get("seen", [])}
    out = []
    for kind in ("must", "must_not"):
        named = {m for p in personas for s in (p.get("expect") or {}).get(kind, []) for m in MARKER.findall(s)}
        for m in sorted(named - seen):
            if emits and m in emits:
                continue  # declared by the adapter: absent because it did not happen, not because it cannot be seen
            if emits is not None and m not in emits:
                note = " — the adapter's MARKERS do not include it: " + ("every run fails on it" if kind == "must" else "it passes without being tested")
            else:
                note = (" — every run fails on it; does the adapter emit it?" if kind == "must"
                        else " — passed in every run; check once (e.g. with a deliberate bad input) that the adapter can emit it, or declare MARKERS")
            out.append(f"`{m}` ({kind}): never returned by any run{note}")
    return out

async def run_one(page, ps: dict, adapter, base: str, w: int, errors: list[str], fault: str | None = None) -> dict:
    errors.clear()
    if hasattr(adapter, "setup"):
        await adapter.setup(page, ps, base)
    if fault:
        await adapter.sabotage(page, ps, base, fault)
    try:
        text = await adapter.run(page, ps, base)
    except Exception as e:  # report, keep going
        text = ""
        errors.append(f"adapter: {e}")
    overflow = await page.evaluate("document.documentElement.scrollWidth - innerWidth")
    exp = ps.get("expect", {})
    missing = [s for s in exp.get("must", []) if s not in text]
    present = [s for s in exp.get("must_not", []) if s in text]
    return {"id": ps["id"], "role": ps["role"], "seen": sorted(set(MARKER.findall(text))), "honesty": ps.get("honesty"), "width": w,
            "ok": not (missing or present or errors or overflow > 1), "missing": missing, "present": present,
            "errors": list(errors), "overflow": overflow, "detectable": ps.get("detectable", True),
            **({"control": True, "fault": fault} if fault else {})}


async def run_all(personas: list[dict], adapter, base: str, widths: list[int], jobs: int, fault: str | None = None) -> list[dict]:
    """One page per (width, locale, worker), reused across personas; the adapter's setup() must reset state.
    Opening a fresh page per persona is much slower on large single-file apps."""
    from playwright.async_api import async_playwright
    locales = getattr(adapter, "LOCALE", {})
    groups: dict[tuple, list[dict]] = collections.defaultdict(list)
    for ps in personas:
        # Explicit locale: headless Chromium is en-US otherwise (references/pitfalls.md).
        groups[locales.get(ps.get("context", {}).get("lang", "en"), "en-US")].append(ps)
    out: list[dict] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        async def worker(loc: str, w: int, chunk: list[dict]) -> None:
            page = await browser.new_page(locale=loc, viewport={"width": w, "height": 900})
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for ps in chunk:
                out.append(await run_one(page, ps, adapter, base, w, errors, fault))
            await page.close()

        tasks = [worker(loc, w, ps_list[i::jobs]) for w in widths for loc, ps_list in groups.items() for i in range(jobs) if ps_list[i::jobs]]
        await asyncio.gather(*tasks)
        await browser.close()
    return sorted(out, key=lambda r: (r["width"], r["id"]))


def honesty_effect(personas: list[dict], adapter) -> str | None:
    """Warn when the adapter answers the same whatever the honesty style (then the honesty rows mean nothing)."""
    if not hasattr(adapter, "answers"):
        return "The adapter has no answers(persona) function, so the effect of honesty styles could not be checked."
    styled = [p for p in personas if p.get("honesty", "honest") != "honest" and "answers" not in p]
    if styled and all(adapter.answers(p) == adapter.answers({**p, "honesty": "honest"}) for p in styled):
        return ("Honesty styles did not change any answer: the adapter ignores persona['honesty']. "
                "Results by honesty style below are therefore not informative (see references/honesty.md).")
    return None


def report(rows: list[dict], path: Path, warning: str | None = None, never: list[str] | None = None) -> int:
    fails = [r for r in rows if not r["ok"]]
    L = ["# Persona run", "", f"{len(rows)} runs, {len(fails)} failed.", ""] + ([f"> **Warning:** {warning}", ""] if warning else []) + [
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
    if never:
        L += ["", "## Expectation markers never returned", ""] + [f"- {n}" for n in never]
    L += ["", "## Failures", "", "Decide for each: is the product wrong, or the expectation? Record the decision.", ""]
    for r in fails[:200]:
        L.append(f"- {r['id']} ({r['role']}, {r['width']}px): missing {r['missing']} present {r['present']} errors {r['errors']} overflow {r['overflow']}")
    if not fails:
        L.append("- none")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(rows) - len(fails)}/{len(rows)} passed -> {path}")
    return 1 if fails else 0


async def run_control(users: list[dict], adapter, base: str, widths: list[int], jobs: int) -> list[dict]:
    """Run every persona once per fault. FAULTS names the faults sabotage() can cause (default: one)."""
    out = []
    for fault in getattr(adapter, "FAULTS", ["fault"]):
        out += await run_all(users, adapter, base, widths, jobs, fault)
    return out


def report_control(rows: list[dict], path: Path) -> int:
    """A run is blind when it passes under every fault: nothing it expects could notice that the product is wrong."""
    by: dict[tuple, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by[(r["id"], r["width"])].append(r)
    crashed = [r for r in rows if r["errors"]]
    blind = [rs[0] for rs in by.values() if all(r["ok"] for r in rs)]
    L = ["# Control run (product broken on purpose)", "",
         f"{len(by)} runs, {len(by) - len(blind)} noticed at least one fault, {len(blind)} noticed none.", "",
         "| Fault | Runs that noticed it |", "|---|---|"]
    for fault in dict.fromkeys(r["fault"] for r in rows):
        rs = [r for r in rows if r["fault"] == fault]
        L.append(f"| {fault} | {sum(not r['ok'] for r in rs)} of {len(rs)} |")
    if crashed:
        L += ["", f"{len(crashed)} runs failed with a script error. That is a crash, not a check noticing a wrong result; "
              "make sabotage() produce a plausible wrong result instead."]
    L += ["", "## Runs that noticed no fault", "",
          "Strengthen their expectations (ask for the correct result, not only for a result), or say in the report what they do not show.", ""]
    L += [f"- {r['id']} ({r['role']}, {r['width']}px)" for r in blind[:200]] or ["- none"]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"control: {len(by) - len(blind)}/{len(by)} runs noticed a fault, {len(crashed)} crashed -> {path}")
    return 1 if blind or crashed else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("personas", type=Path)
    ap.add_argument("adapter", type=Path)
    ap.add_argument("--base", required=True)
    ap.add_argument("--width", action="append", type=int, default=None)
    ap.add_argument("--jobs", type=int, default=4, help="pages in parallel per width and locale")
    ap.add_argument("--control", action="store_true", help="break the product with adapter.sabotage() and see which runs notice")
    ap.add_argument("-o", "--out", type=Path, default=Path("REPORT.md"))
    a = ap.parse_args()
    personas = json.loads(a.personas.read_text(encoding="utf-8"))["deep"]
    adapter = load_adapter(a.adapter)
    if a.control:
        if not hasattr(adapter, "sabotage"):
            raise SystemExit("--control needs sabotage(page, persona, base, fault) in the adapter (see examples/adapter_demo.py)")
        sys.exit(report_control(asyncio.run(run_control(personas, adapter, a.base, a.width or [390, 1280], a.jobs)), a.out))
    rows = asyncio.run(run_all(personas, adapter, a.base, a.width or [390, 1280], a.jobs))
    warning = honesty_effect(personas, adapter)
    if warning:
        print("warning:", warning)
    never = marker_coverage(personas, rows, set(getattr(adapter, "MARKERS", [])) or None)
    for n in never:
        print("warning: marker", n)
    sys.exit(report(rows, a.out, warning, never))


if __name__ == "__main__":
    main()
