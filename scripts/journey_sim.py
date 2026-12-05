#!/usr/bin/env python3
"""Estimate whether visitors reach what they came for, and where they give up.

Usage:
    python3 journey_sim.py personas.json pages.json journey.json -o JOURNEY.md [--runs 30]

personas.json  from make_personas.py (uses the "visitors" list)
pages.json     from measure_pages.py
journey.json   goals (route + scent words), which routes exist in which language,
               locale per language, optional assumption overrides (see examples/journey.example.json)

This is an estimate, not a measurement. The report starts with the assumptions table.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import statistics as st
from pathlib import Path

ASSUME = {  # value, source or "assumption" (references/assumptions.md)
    "first10_leave": ({"general": 0.30, "stake": 0.175, "pro": 0.12}, "direction: Liu, White & Dumais 2010; sizes: assumption"),
    "scent_factor": (0.5, "assumption: leaving early halves when the goal word is on the first screen"),
    "scan_s_per_screen": (3.0, "assumption"),
    "search_lands_on_goal": (0.5, "assumption"),
    "translate_speed": (0.5, "assumption"),
    "translate_share": (0.7, "assumption"),
    "max_hops": (6, "assumption"),
    "explore": (0.6, "assumption: share who try a menu path when no link names the goal"),
}


def setting(cfg: dict, key: str):
    return cfg.get("assumptions", {}).get(key, ASSUME[key][0])


def next_hop(cur: str, target: str, routes: list[str], page) -> str | None:
    """First step of the shortest link path from cur to target (breadth-first)."""
    prev = {cur: None}
    queue = [cur]
    while queue:
        r = queue.pop(0)
        if r == target:
            while prev[r] != cur and prev[r] is not None:
                r = prev[r]
            return r
        for l in page(r)["links"]:
            if l["h"] in routes and l["h"] not in prev:
                prev[l["h"]] = r
                queue.append(l["h"])
    return None


def visit(v: dict, pages: dict, cfg: dict, run: int) -> dict:
    rng = random.Random(f"{v['id']}:{run}")  # per persona id: stable when others are added
    c = v["context"]
    goal = cfg["goals"].get(v.get("goal") or "browse")
    target = goal["route"] if goal else None
    scent = goal.get("scent", []) if goal else []
    langs = cfg["lang_routes"]
    home_lang = next(iter(langs))
    lang, speed, share = c["lang"], c["speed"], c["read_share"]
    if lang not in langs or (target is not None and target not in langs[lang]):
        if c.get("translate"):
            lang = home_lang
            speed *= setting(cfg, "translate_speed")
            share *= setting(cfg, "translate_share")
        else:  # cannot read the product's language and does not translate
            return {"reached": False, "why": "language", "t": rng.uniform(3, 12), "blocks": 0}
    loc = cfg["locale_of"][lang]
    width = cfg.get("width_of", {"mobile": 390, "desktop": 1280})[c["device"]]
    unit = "w" if c.get("speed_unit") == "words" else "c"
    per_s = speed / 60
    budget = c["patience_s"]
    routes = langs[lang]
    entry = c.get("entry", "home")
    if entry == "link" and target is not None:
        cur = target
    elif entry == "search" and target is not None and rng.random() < setting(cfg, "search_lands_on_goal"):
        cur = target
    else:
        cur = routes[0]

    def page(r: str) -> dict:
        return pages[f"{loc}|{width}|{r}"]

    P = page(cur)
    leave = setting(cfg, "first10_leave").get(c.get("stake", "general"), 0.30)
    if any(s.lower() in P["scent"].lower() for s in scent):
        leave *= setting(cfg, "scent_factor")
    if rng.random() < leave:
        return {"reached": False, "why": "left in 10 s", "t": rng.uniform(2, 10), "blocks": 0}
    t, blocks = 0.0, 0
    for _ in range(int(setting(cfg, "max_hops"))):
        P = page(cur)
        if target is None or cur == target:
            for b in P["blocks"]:
                dt = b[unit] * share / per_s
                if t + dt > budget:
                    break
                t += dt
                blocks += 1
            return {"reached": target is not None, "why": "read" if target else "browsed", "t": t, "blocks": blocks}
        links = [l for l in P["links"] if l["h"] == target and l["h"] in routes]
        if not links:
            links = [l for l in P["links"] if l["h"] in routes and any(s.lower() in l["t"].lower() for s in scent)]
        if not links:
            # No direct or labelled link: some visitors explore menus. Follow the next hop of the
            # shortest path in the site's link graph, with probability "explore" (assumption).
            nxt = next_hop(cur, target, routes, page)
            if nxt is not None and rng.random() < setting(cfg, "explore"):
                links = [l for l in P["links"] if l["h"] == nxt]
        if not links:
            return {"reached": False, "why": f"no path from '{cur or 'home'}'", "t": t, "blocks": blocks}
        l = min(links, key=lambda x: x["y"])
        t += max(1.0, l["y"] / P["H"]) * setting(cfg, "scan_s_per_screen")
        if t > budget:
            return {"reached": False, "why": "patience", "t": budget, "blocks": blocks}
        cur = l["h"]
    return {"reached": False, "why": "too many hops", "t": t, "blocks": blocks}


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("personas", type=Path)
    ap.add_argument("pages", type=Path)
    ap.add_argument("journey", type=Path)
    ap.add_argument("-o", "--out", type=Path, default=Path("JOURNEY.md"))
    ap.add_argument("--runs", type=int, default=30)
    a = ap.parse_args()
    V = json.loads(a.personas.read_text(encoding="utf-8"))["visitors"]
    pages = json.loads(a.pages.read_text(encoding="utf-8"))["pages"]
    cfg = json.loads(a.journey.read_text(encoding="utf-8"))
    res = {v["id"]: [visit(v, pages, cfg, r) for r in range(a.runs)] for v in V}

    L = ["# Journey estimate", "", f"{len(V)} visitors × {a.runs} runs. **Estimate, not measurement.** Compare designs under the same assumptions.", "",
         "| Assumption | Value | Source / status |", "|---|---|---|"]
    for k, (val, src) in ASSUME.items():
        L.append(f"| {k} | {cfg.get('assumptions', {}).get(k, val)} | {src} |")
    L.append("| reading speed, read share, patience | per persona (personas.json) | see references/assumptions.md |")
    L += ["", "## By role", "", "| Role | People | Reach goal | Median time (s) | Blocks read (mean) | Main reason for not reaching |", "|---|---|---|---|---|---|"]
    flags = []

    def table(key: str, label: str) -> None:
        groups = collections.defaultdict(list)
        for v in V:
            groups[v[key] or "browse"].append(v)
        for g, vs in sorted(groups.items()):
            rs = [x for v in vs for x in res[v["id"]]]
            goal_rs = [x for v in vs if v.get("goal") not in (None, "browse") for x in res[v["id"]]]
            reach = sum(x["reached"] for x in goal_rs) / len(goal_rs) if goal_rs else None
            why = collections.Counter(x["why"] for x in rs if not x["reached"] and x["why"] != "browsed").most_common(1)
            L.append(f"| {g} | {len(vs)} | {pct(reach) if reach is not None else '—'} | {st.median(x['t'] for x in rs):.0f} | "
                     f"{st.mean(x['blocks'] for x in rs):.1f} | {why[0][0] if why else '—'} |")
            if reach is not None and reach < 0.8:
                flags.append(f"{label} '{g}': reaches the goal in {100 * reach:.1f}% (below 80%)")

    table("role", "Role")
    L += ["", "## By goal", "", "| Goal | People | Reach goal | Median time (s) | Blocks read (mean) | Main reason for not reaching |", "|---|---|---|---|---|---|"]
    table("goal", "Goal")
    L += ["", "## By language", "", "| Language | Auto-translate | People | Reach goal |", "|---|---|---|---|"]
    by = collections.defaultdict(list)
    for v in V:
        if v.get("goal") not in (None, "browse"):
            by[(v["context"]["lang"], v["context"].get("translate", False))] += res[v["id"]]
    for (lg, tr), rs in sorted(by.items()):
        L.append(f"| {lg} | {'yes' if tr else 'no'} | {len(rs) // a.runs} | {pct(sum(x['reached'] for x in rs) / len(rs))} |")
    L += ["", "## Flags", ""] + ([f"- {f}" for f in flags] or ["- none"])
    a.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(flags)} flag(s) -> {a.out}")


if __name__ == "__main__":
    main()
