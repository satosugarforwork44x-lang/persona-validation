#!/usr/bin/env python3
"""Check screens under each persona's UI conditions (references/ui.md).

Renders every screen once per (width, reduced-motion) condition with Playwright, measures
contrast (also under protan/deutan simulation), target size, text size, reflow, first-screen
goal words, thumb reach, running motion and missing names, then maps the findings onto
personas. Works on any persona file: personas without a `ui` block get one, seeded by id.

  python3 ui_audit.py personas.json [more.json ...] --config ui.json -o UI.md
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_personas import make_ui  # noqa: E402

HEIGHT = {"mobile": 844, "desktop": 800}
WIDTH = {"mobile": 390, "desktop": 1280}
# Machado, Oliveira & Fernandes (2009), severity 1.0, applied to linear RGB.
CVD = {
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
}
TARGETS = ('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],'
           '[role=tab],[role=checkbox],[role=radio],[tabindex]:not([tabindex="-1"]),[onclick],[data-act]')

COLLECT = r"""(TARGETS) => {
  const vw = innerWidth, vh = innerHeight;
  const rgba = c => { const m = /rgba?\(([^)]+)\)/.exec(c || ''); if (!m) return null;
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const visible = el => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return null;
    for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e);
      if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return null; }
    return r; };
  const back = el => { const layers = []; let opacity = 1, grad = null, approx = false;
    for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); opacity *= parseFloat(s.opacity);
      const bi = s.backgroundImage || 'none', c = rgba(s.backgroundColor);
      if (/gradient/.test(bi)) { const st = (bi.match(/rgba?\([^)]+\)/g) || []).map(rgba).filter(x => x && x[3] > 0);
        if (!grad && st.length) grad = st; }
      else if (bi !== 'none') { if (!(c && c[3] > 0)) return {img: true, opacity}; approx = true; }
      if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; } }
    return {layers, opacity, grad, approx}; };
  const texts = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
    if (!own) continue; const r = visible(el); if (!r) continue;
    const s = getComputedStyle(el), b = back(el);
    texts.push({t: own.slice(0, 40), color: rgba(s.color), bg: b.layers || null, img: !!b.img, op: b.opacity, grad: b.grad || null, approx: !!b.approx,
      size: parseFloat(s.fontSize), weight: parseInt(s.fontWeight) || 400, x: r.left, y: r.top + scrollY, w: r.width, h: r.height});
  }
  const targets = [];
  for (const el of document.querySelectorAll(TARGETS)) { const r = visible(el); if (!r) continue;
    const label = (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('title') || '').replace(/\s+/g, ' ').trim();
    const imgAlt = [...el.querySelectorAll('img[alt],svg title')].map(i => i.getAttribute('alt') || i.textContent).join(' ').trim();
    const lb = el.getAttribute('aria-labelledby');
    const named = !!(label || imgAlt || (lb && document.getElementById(lb)) || (el.id && document.querySelector(`label[for="${el.id}"]`)) || el.closest('label'));
    const p = el.parentElement, inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && p &&
      (p.innerText || '').trim().length > (el.innerText || '').trim().length + 10;
    targets.push({t: (label || imgAlt).slice(0, 30), tag: el.tagName.toLowerCase(), named, inline,
      x: r.left, y: r.top + scrollY, w: r.width, h: r.height}); }
  const imgs = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt') && visible(i)).map(i => (i.getAttribute('src') || '').slice(-40));
  const sw = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
  const wide = [...document.body.querySelectorAll('*')].map(e => [e, e.getBoundingClientRect()])
    .filter(([e, r]) => r.right > vw + 1 && r.width > 0).slice(0, 5).map(([e, r]) => e.tagName.toLowerCase() + ':' + Math.round(r.right));
  const anim = document.getAnimations ? document.getAnimations().filter(a => a.playState === 'running') : [];
  return {vw, vh, texts, targets, imgs, overflow: Math.max(0, sw - vw), wide,
    anim: anim.length, animInf: anim.filter(a => a.effect && a.effect.getTiming().iterations === Infinity).length};
}"""


# ---------- colour ----------
def lin(c: float) -> float:
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(rgb, cvd: str = "none") -> float:
    r, g, b = (lin(v) for v in rgb[:3])
    if cvd in CVD:
        m = CVD[cvd]
        r, g, b = (min(1, max(0, m[i][0] * r + m[i][1] * g + m[i][2] * b)) for i in range(3))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def blend(top, bottom):
    a = top[3]
    return [top[i] * a + bottom[i] * (1 - a) for i in range(3)] + [1]


def ratio(fg, bg, cvd="none") -> float:
    l1, l2 = sorted((lum(fg, cvd), lum(bg, cvd)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def text_ratio(t: dict, cvd: str = "none") -> float | None:
    if t["img"] or not t["color"]:
        return None
    bg = [255, 255, 255, 1]
    for layer in reversed(t["bg"] or []):
        bg = blend(layer, bg)
    worst = None
    for stop in [None] + (t.get("grad") or []):  # a gradient behind text: check the base and every stop
        b = blend(stop, bg) if stop else bg
        fg = blend(t["color"][:3] + [t["color"][3] * t["op"]], b)
        r = ratio(fg, b, cvd)
        worst = r if worst is None else min(worst, r)
    return worst


def large(t: dict) -> bool:
    return t["size"] >= 24 or (t["size"] >= 18.66 and t["weight"] >= 700)


# ---------- personas ----------
def load_personas(paths: list[Path], seed: str, roles_ui: dict, role_lang: dict | None = None) -> list[dict]:
    out = []
    for path in paths:
        d = json.loads(path.read_text(encoding="utf-8"))
        items = d if isinstance(d, list) else [x for k in ("deep", "visitors", "personas") for x in d.get(k, [])]
        for p in items:
            ctx = p.get("context", {})
            role = p.get("role") or p.get("who") or "unknown"
            mobile = ctx.get("device") == "mobile" if ctx else bool(p.get("mobile", True))
            share = ctx.get("read_share", p.get("readFrac", 0.3))
            ui = (p.get("extra") or {}).get("ui") or p.get("ui")
            if not ui:
                rng = random.Random(f"{seed}:ui:{p['id']}")
                ui = make_ui(rng, mobile, share, roles_ui.get(role), p.get("traits"))
            out.append({"id": p["id"], "role": role, "mobile": mobile, "goal": p.get("goal"),
                        "lang": ctx.get("lang") or p.get("lang") or (role_lang or {}).get(role), "ui": ui, "src": path.name})
    return out


def condition(p: dict, fixed: int | None) -> tuple[int, bool]:
    if fixed:
        return fixed, p["ui"]["reduced_motion"]
    w = WIDTH["mobile" if p["mobile"] else "desktop"]
    return int(w / p["ui"]["text_zoom"]), p["ui"]["reduced_motion"]


# ---------- rendering ----------
def render(screens: list[dict], conds: set, cfg: dict) -> dict:
    from playwright.sync_api import sync_playwright
    res = {}
    def load_css(p):
        if not p:
            return ""
        p = Path(p)
        return re.sub(r"url\(['\"]?(?!data:|file:|https?:)([^'\")]+)['\"]?\)",
                      lambda m: f"url('{(p.parent / m.group(1)).resolve().as_uri()}')", p.read_text(encoding="utf-8"))
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for sc in screens:
            url = sc["url"]
            for w, rm in sorted(conds[sc["name"]]):
                h = HEIGHT["mobile" if w < 800 else "desktop"]
                ctx = br.new_context(viewport={"width": w, "height": h}, locale=sc.get("locale", "ja-JP"),
                                     reduced_motion="reduce" if rm else "no-preference")
                if cfg.get("block_external", True):
                    ctx.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
                if sc.get("storage"):
                    ctx.add_init_script("Object.entries(" + json.dumps(sc["storage"]) +
                                        ").forEach(([k,v])=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}})")
                page = ctx.new_page()
                page.goto(url)
                css = load_css(sc.get("inject_css", cfg.get("inject_css")))
                if css:
                    page.add_style_tag(content=css)
                page.evaluate("document.fonts ? document.fonts.ready.then(()=>1) : 1")
                page.wait_for_timeout(sc.get("wait_ms", 400))
                res[(sc["name"], w, rm)] = page.evaluate(COLLECT, TARGETS)
                ctx.close()
        br.close()
    return res


# ---------- checks ----------
def analyse(m: dict, fixed: bool) -> dict:
    vh = m["vh"]
    con = {"none": [], "protan": [], "deutan": []}
    for t in m["texts"]:
        need = 3.0 if large(t) else 4.5
        for c in con:
            r = text_ratio(t, c)
            if r is not None and r < need:
                con[c].append((round(r, 2), need, t["t"], t["size"]))
    unknown_bg = sum(1 for t in m["texts"] if t["img"])
    tg = [t for t in m["targets"]]
    small24, small44 = [], []
    for t in tg:
        if t["inline"]:
            continue
        if min(t["w"], t["h"]) < 24:
            cx, cy = t["x"] + t["w"] / 2, t["y"] + t["h"] / 2
            spaced = all(math.hypot(cx - (o["x"] + o["w"] / 2), cy - (o["y"] + o["h"] / 2)) >= 24 for o in tg if o is not t)
            if not spaced:
                small24.append((t["t"] or t["tag"], round(t["w"]), round(t["h"])))
        if min(t["w"], t["h"]) < 44:
            small44.append((t["t"] or t["tag"], round(t["w"]), round(t["h"])))
    sizes = [t["size"] for t in m["texts"]]
    first = " ".join(t["t"] for t in m["texts"] if t["y"] < vh) + " " + \
            " ".join(t["t"] for t in m["targets"] if t["y"] < vh)
    hard = [(t["t"] or t["tag"]) for t in tg if t["y"] + t["h"] / 2 < 0.25 * vh and t["x"] + t["w"] / 2 < 0.5 * m["vw"]]
    return {
        "contrast": con, "unknown_bg": unknown_bg, "small24": small24, "small44": small44,
        "min_size": min(sizes) if sizes else None, "lt12": [(t["t"], t["size"]) for t in m["texts"] if t["size"] < 12],
        "lt16": sum(1 for s in sizes if s < 16), "n_text": len(sizes),
        "overflow": None if fixed else m["overflow"], "wide": m["wide"], "first": first.lower(), "hard": hard,
        "anim": m["anim"], "animInf": m["animInf"], "unnamed": [t["tag"] for t in tg if not t["named"]], "noalt": m["imgs"],
    }


def persona_issues(p: dict, a: dict, goals: dict) -> list[str]:
    u, out = p["ui"], []
    if a["contrast"]["none"]:
        out.append("contrast")
    if u["cvd"] != "none" and len(a["contrast"][u["cvd"]]) > len(a["contrast"]["none"]):
        out.append("contrast_cvd")
    if a["small24"]:
        out.append("target24")
    if u["one_hand"] and a["small44"]:
        out.append("target44_onehand")
    if u["one_hand"] and a["hard"]:
        out.append("thumb_reach")
    if a["lt12"]:
        out.append("text_lt12")
    if u["presbyopia"] and a["lt16"]:
        out.append("text_lt16_presby")
    if a["overflow"]:
        out.append("reflow")
    if u["reduced_motion"] and a["anim"]:
        out.append("motion")
    g = goals.get(p["goal"]) if p["goal"] else None
    if g and not any(w.lower() in a["first"] for w in g.get("scent", [])):
        out.append("goal_not_first_screen")
    return out


BLOCKING = {"contrast", "contrast_cvd", "target24", "reflow", "goal_not_first_screen", "motion"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("personas", type=Path, nargs="+")
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path, default=Path("UI.md"))
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    base = Path(a.config).resolve().parent
    for o in [cfg, *cfg["screens"]]:
        if o.get("inject_css"):
            o["inject_css"] = str((base / o["inject_css"]).resolve())
    goals = cfg.get("goals", {})
    if cfg.get("journey"):
        goals = {**{k: v for k, v in json.loads((base / cfg["journey"]).read_text(encoding="utf-8"))["goals"].items() if v}, **goals}
    people = load_personas(a.personas, cfg.get("seed", "persona-validation"), cfg.get("roles_ui", {}), cfg.get("role_lang"))
    screens = cfg["screens"]
    for sc in screens:
        if not sc["url"].startswith(("file:", "http")):
            sc["url"] = (base / sc["url"]).resolve().as_uri() + sc.get("hash", "")
    conds = defaultdict(set)
    for sc in screens:
        for p in people:
            if sc.get("lang") and p["lang"] and p["lang"] != sc["lang"]:
                continue
            conds[sc["name"]].add(condition(p, sc.get("fixed")))
    raw = render(screens, conds, cfg)
    an = {k: analyse(v, bool(next(s for s in screens if s["name"] == k[0]).get("fixed"))) for k, v in raw.items()}

    L = ["# UI check by persona", "",
         f"Personas: {len(people)} ({', '.join(sorted({p['src'] for p in people}))}). "
         "Thresholds and sources: references/ui.md. Mechanical checks only; they find problems, they do not prove a design is good.", ""]
    if cfg.get("notes"):
        L += [f"- {n}" for n in cfg["notes"]] + [""]
    L += ["## Screens (base condition)", "",
          "| Screen | Contrast fails (min) | +protan | +deutan | Targets <24 | <44 | Smallest text | Text <12 | Text <16 | Reflow | Motion (RM) | Unnamed | No alt |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    out_json = {}
    for sc in screens:
        keys = sorted(k for k in an if k[0] == sc["name"])
        if not keys:
            continue
        b = an[max(keys, key=lambda k: (k[1] == (sc.get("fixed") or 390), not k[2], k[1]))]
        mn = min((c[0] for c in b["contrast"]["none"]), default=None)
        refl = "n/a (fixed board)" if sc.get("fixed") else ", ".join(f"{k[1]}px:{an[k]['overflow']}" for k in keys if an[k]["overflow"]) or "ok"
        rm = [an[k]["anim"] for k in keys if k[2]]
        L.append(f"| {sc['name']} | {len(b['contrast']['none'])}{f' ({mn})' if mn else ''} | "
                 f"{len(b['contrast']['protan']) - len(b['contrast']['none']):+d} | {len(b['contrast']['deutan']) - len(b['contrast']['none']):+d} | "
                 f"{len(b['small24'])} | {len(b['small44'])} | {b['min_size']}px | {len(b['lt12'])} | {b['lt16']}/{b['n_text']} | {refl} | "
                 f"{max(rm) if rm else '–'} | {len(b['unnamed'])} | {len(b['noalt'])} |")
        out_json[sc["name"]] = {f"{k[1]}{'_rm' if k[2] else ''}": an[k] for k in keys}

    L += ["", "## Share of personas affected", "",
          "Each persona is checked on the screens of its language under its own width, zoom, colour vision and motion setting.", ""]
    hdr = ["contrast", "contrast_cvd", "target24", "target44_onehand", "thumb_reach", "text_lt12", "text_lt16_presby",
           "reflow", "motion", "goal_not_first_screen"]
    L += ["| Screen | n | " + " | ".join(hdr) + " | any blocking |", "|---|" + "---|" * (len(hdr) + 2)]
    by_role = defaultdict(Counter)
    for sc in screens:
        cnt, n, blk = Counter(), 0, 0
        for p in people:
            if sc.get("lang") and p["lang"] and p["lang"] != sc["lang"]:
                continue
            w, rm = condition(p, sc.get("fixed"))
            iss = persona_issues(p, an[(sc["name"], w, rm)], goals if sc.get("goal_check", True) else {})
            n += 1
            cnt.update(iss)
            if BLOCKING & set(iss):
                blk += 1
                by_role[p["role"]][sc["name"]] += 1
            by_role[p["role"]]["_n_" + sc["name"]] += 1
        if n:
            L.append(f"| {sc['name']} | {n} | " + " | ".join(f"{100 * cnt[h] / n:.0f}%" for h in hdr) + f" | **{100 * blk / n:.0f}%** |")
    L += ["", "## Blocking issues by role", "", "| Role | " + " | ".join(s["name"] for s in screens) + " |",
          "|---|" + "---|" * len(screens)]
    for role in sorted(by_role):
        c = by_role[role]
        L.append(f"| {role} | " + " | ".join(
            f"{100 * c[s['name']] / c['_n_' + s['name']]:.0f}%" if c["_n_" + s["name"]] else "–" for s in screens) + " |")
    L += ["", "## Details", ""]
    for sc in screens:
        keys = sorted(k for k in an if k[0] == sc["name"])
        if not keys:
            continue
        b = an[keys[0]] if not sc.get("fixed") else an[keys[0]]
        b = an[max(keys, key=lambda k: (k[1] == (sc.get("fixed") or 390), not k[2], k[1]))]
        L.append(f"### {sc['name']}")
        L.append("")
        for title, rows in (("Lowest contrast", sorted(b["contrast"]["none"])[:8]),
                            ("Only under deutan simulation", [c for c in sorted(b["contrast"]["deutan"])
                                                              if (c[2], c[3]) not in {(x[2], x[3]) for x in b["contrast"]["none"]}][:5]),
                            ("Targets under 24 px without spacing", b["small24"][:8]),
                            ("Text under 12 px", b["lt12"][:8]),
                            ("Hard thumb zone (top-left), first screen", b["hard"][:6]),
                            ("Unnamed controls", b["unnamed"][:6])):
            if rows:
                L.append(f"- {title}: " + "; ".join(" ".join(str(x) for x in (r if isinstance(r, (list, tuple)) else [r])) for r in rows))
        miss = [g for g, v in goals.items() if not any(w.lower() in b["first"] for w in v.get("scent", []))]
        if sc.get("goal_check", True) and goals:
            L.append(f"- Goals with no word on the first screen: {', '.join(miss) or 'none'}")
        if b["unknown_bg"]:
            L.append(f"- Text over images (contrast not measured): {b['unknown_bg']}")
        L.append("")
    a.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    a.out.with_suffix(".json").write_text(json.dumps(out_json, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    print(f"{len(people)} personas, {len(raw)} renders -> {a.out}")


if __name__ == "__main__":
    main()
