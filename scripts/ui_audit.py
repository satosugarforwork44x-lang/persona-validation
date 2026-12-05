#!/usr/bin/env python3
"""Check screens under each persona's UI conditions (references/ui.md).

Renders every screen once per condition (viewport after font scaling, reduced motion, forced
colours, colour scheme) with Playwright, measures contrast (also under protan/deutan simulation),
target size, text size, reflow, first-screen goal words, thumb reach, motion, missing names,
controls that vanish in forced colours, keyboard focus, external hosts and page weight, then
maps the findings onto personas by device class and role. Works on any persona file: missing
UI fields are filled per id (references/ui.md, devices.md).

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
from make_personas import HANDHELD, make_ui  # noqa: E402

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
  const pinned = (el, r) => { for (let e = el; e; e = e.parentElement) { const p = getComputedStyle(e).position;
      if (p === 'fixed' || p === 'sticky') return r.top > vh / 2 ? {fx: 'b', fb: vh - r.top} : {fx: 't', fb: 0}; }
    return {fx: null, fb: 0}; };
  const texts = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
    if (!own) continue; const r = visible(el); if (!r) continue;
    const s = getComputedStyle(el), b = back(el);
    texts.push({t: own.slice(0, 40), color: rgba(s.color), bg: b.layers || null, img: !!b.img, op: b.opacity, grad: b.grad || null, approx: !!b.approx,
      size: parseFloat(s.fontSize), weight: parseInt(s.fontWeight) || 400, x: r.left, y: r.top + scrollY, w: r.width, h: r.height, ...pinned(el, r)});
  }
  const targets = [];
  for (const el of document.querySelectorAll(TARGETS)) { const r = visible(el); if (!r) continue;
    const label = (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('title') || '').replace(/\s+/g, ' ').trim();
    const imgAlt = [...el.querySelectorAll('img[alt],svg title')].map(i => i.getAttribute('alt') || i.textContent).join(' ').trim();
    const lb = el.getAttribute('aria-labelledby');
    const named = !!(label || imgAlt || (lb && document.getElementById(lb)) || (el.id && document.querySelector(`label[for="${el.id}"]`)) || el.closest('label'));
    const p = el.parentElement, inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && p &&
      (p.innerText || '').trim().length > (el.innerText || '').trim().length + 10;
    const ts = getComputedStyle(el), bw = ['Top','Right','Bottom','Left'].reduce((a, k) => a + (parseFloat(ts['border' + k + 'Width']) || 0), 0);
    const tb = rgba(ts.backgroundColor);
    targets.push({t: (label || imgAlt).slice(0, 30), tag: el.tagName.toLowerCase(), named, inline,
      border: bw, filled: !!(tb && tb[3] > 0), underlined: /underline/.test(ts.textDecorationLine || ''),
      x: r.left, y: r.top + scrollY, w: r.width, h: r.height, ...pinned(el, r)}); }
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
NET = {"wifi": (30e6, 0.02), "4g": (9e6, 0.17), "slow": (0.4e6, 0.4)}  # bit/s, round trip s: assumptions (devices.md)
SLOW_S = 10  # Nielsen 1993: about 10 s is the limit for keeping attention on a task


def load_personas(paths: list[Path], seed: str, roles_ui: dict, role_lang: dict | None = None) -> tuple[list[dict], list]:
    out, profiles = [], []
    for path in paths:
        d = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(d, dict) and d.get("profile"):
            profiles.append(d["profile"])
        items = d if isinstance(d, list) else [x for k in ("deep", "visitors", "personas") for x in d.get(k, [])]
        for p in items:
            ctx = p.get("context", {})
            role = p.get("role") or p.get("who") or "unknown"
            mobile = ctx.get("device") == "mobile" if ctx else bool(p.get("mobile", True))
            share = ctx.get("read_share", p.get("readFrac", 0.3))
            have = (p.get("extra") or {}).get("ui") or p.get("ui") or {}
            rng = random.Random(f"{seed}:ui:{p['id']}")
            ui = {**make_ui(rng, mobile, share, roles_ui.get(role), p.get("traits")), **have}
            if "viewport" not in have and "text_zoom" in have:
                ui["font_scale"] = have["text_zoom"]
            out.append({"id": p["id"], "role": role, "mobile": mobile, "goal": p.get("goal"),
                        "lang": ctx.get("lang") or p.get("lang") or (role_lang or {}).get(role), "ui": ui, "src": path.name})
    return out, profiles


def applies(sc: dict, p: dict) -> bool:
    if sc.get("lang") and p["lang"] and p["lang"] != sc["lang"]:
        return False
    if sc.get("fixed"):  # a fixed-width board stands for the device classes it was drawn for
        return p["ui"]["device_class"] in sc.get("applies_to", ["phone_small", "phone", "phone_large", "foldable_cover"])
    return True


RENDER_H = 900  # pages are rendered at one height; each persona's own height is applied when reading the first screen


def condition(p: dict, sc: dict) -> tuple:
    """Render key (width, reduced motion, forced colours, dark): one render per width with no flags.
    Each flag is rendered once per screen at the base width (special_keys); height is applied later."""
    u = p["ui"]
    w = sc["fixed"] if sc.get("fixed") else int(u["viewport"][0] / u.get("font_scale", 1.0))
    if not sc.get("fixed"):  # bucket to keep renders few: exact below 600 px, rounded down above
        w = w if w < 600 else w - w % 50
    return w, False, False, False


def special_keys(sc: dict) -> list[tuple]:
    w = sc.get("fixed") or 390
    return [(w, True, False, False), (w, False, True, False), (w, False, False, True)]


def screen_h(p: dict) -> int:
    return int(p["ui"]["viewport"][1] / p["ui"].get("font_scale", 1.0))


# ---------- rendering ----------
def render(screens: list[dict], conds: dict, cfg: dict, jobs: int = 1) -> tuple[dict, dict]:
    """Render in parallel processes, one group of screens each (each process has its own browser)."""
    if jobs > 1 and len(screens) > 1:
        from concurrent.futures import ProcessPoolExecutor
        groups = [screens[i::jobs] for i in range(min(jobs, len(screens)))]
        res, extra = {}, {}
        with ProcessPoolExecutor(len(groups)) as ex:
            for r, e in ex.map(_render, groups, [conds] * len(groups), [cfg] * len(groups)):
                res.update(r)
                extra.update(e)
        return res, extra
    return _render(screens, conds, cfg)


def _render(screens: list[dict], conds: dict, cfg: dict) -> tuple[dict, dict]:
    from playwright.sync_api import sync_playwright
    res, extra = {}, {}

    def load_css(p):
        if not p:
            return ""
        p = Path(p)
        return re.sub(r"url\(['\"]?(?!data:|file:|https?:)([^'\")]+)['\"]?\)",
                      lambda m: f"url('{(p.parent / m.group(1)).resolve().as_uri()}')", p.read_text(encoding="utf-8"))

    def open_page(br, sc, w, rm=False, fc=False, dark=False, log=None, h=RENDER_H):
        ctx = br.new_context(viewport={"width": w, "height": h}, locale=sc.get("locale", "ja-JP"),
                             reduced_motion="reduce" if rm else "no-preference",
                             forced_colors="active" if fc else "none", color_scheme="dark" if dark else "light")

        def route(r):
            u = r.request.url
            if log is not None:
                log.append(u)
            if u.startswith("http") and cfg.get("block_external", True):
                r.abort()
            else:
                r.continue_()
        ctx.route("**/*", route)
        if sc.get("storage"):
            ctx.add_init_script("Object.entries(" + json.dumps(sc["storage"]) +
                                ").forEach(([k,v])=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}})")
        page = ctx.new_page()
        page.goto(sc["url"])
        css = load_css(sc.get("inject_css", cfg.get("inject_css")))
        if css:
            page.add_style_tag(content=css)
        page.evaluate("document.fonts ? document.fonts.ready.then(()=>1) : 1")
        page.wait_for_timeout(sc.get("wait_ms", 400))
        return ctx, page

    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for sc in screens:
            for c in sorted(conds[sc["name"]]):
                ctx, page = open_page(br, sc, *c)
                res[(sc["name"], *c)] = page.evaluate(COLLECT, TARGETS)
                ctx.close()
            # once per screen: requests, weight, keyboard focus (laptop size)
            log: list[str] = []
            ctx, page = open_page(br, sc, sc.get("fixed") or 1366, log=log, h=638)
            injected = set(re.findall(r"url\('([^']+)'\)", load_css(sc.get("inject_css", cfg.get("inject_css")))))
            log = [u for u in log if u not in injected]  # measuring scaffolding is not part of the page
            local = 0
            for u in set(log):
                if u.startswith("file:"):
                    pth = Path(re.sub(r"[#?].*$", "", u[7:]))
                    local += pth.stat().st_size if pth.exists() else 0
            hosts = sorted({re.sub(r"^https?://([^/]+).*$", r"\1", u) for u in log if u.startswith("http")})
            focus = []
            for i in range(cfg.get("tab_steps", 20)):
                page.keyboard.press("Tab")
                focus.append(page.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
                  e.setAttribute('data-ua-f', '1'); const s = getComputedStyle(e);
                  return {t: (e.getAttribute('aria-label') || e.innerText || e.tagName).trim().slice(0, 30),
                          o: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0, b: s.boxShadow !== 'none',
                          bg: s.backgroundColor, bc: s.borderColor, td: s.textDecorationLine}; }"""))
            seen = [f for f in focus if f]
            extra[sc["name"]] = {"bytes": local, "requests": len(set(log)), "hosts": hosts,
                                 "focus_seen": len(seen), "focus_invisible": [f["t"] for f in seen if not (f["o"] or f["b"])]}
            ctx.close()
        br.close()
    return res, extra


# ---------- checks ----------
def analyse(m: dict, fixed: bool, forced: bool, vh: int | None = None) -> dict:
    vh = vh or m["vh"]
    con = {"none": [], "protan": [], "deutan": []}
    for t in m["texts"]:
        need = 3.0 if large(t) else 4.5
        for c in con:
            r = text_ratio(t, c)
            if r is not None and r < need:
                con[c].append((round(r, 2), need, t["t"], t["size"]))
    tg = m["targets"]
    small24, small44 = [], []
    for t in tg:
        if t["inline"]:
            continue
        if min(t["w"], t["h"]) < 24:
            cx, cy = t["x"] + t["w"] / 2, t["y"] + t["h"] / 2
            if not all(math.hypot(cx - (o["x"] + o["w"] / 2), cy - (o["y"] + o["h"] / 2)) >= 24 for o in tg if o is not t):
                small24.append((t["t"] or t["tag"], round(t["w"]), round(t["h"])))
        if min(t["w"], t["h"]) < 44:
            small44.append((t["t"] or t["tag"], round(t["w"]), round(t["h"])))
    sizes = [t["size"] for t in m["texts"]]

    def top(t):  # position on this persona's screen; bars pinned to the bottom follow the screen's bottom edge
        return vh - t.get("fb", 0) if t.get("fx") == "b" else (0 if t.get("fx") == "t" and t["y"] < 0 else t["y"])
    first = " ".join(t["t"] for t in m["texts"] if 0 <= top(t) < vh) + " " + " ".join(t["t"] for t in tg if 0 <= top(t) < vh)
    hard = [(t["t"] or t["tag"]) for t in tg if 0 <= top(t) + t["h"] / 2 < 0.25 * vh and t["x"] + t["w"] / 2 < 0.5 * m["vw"]]
    # In forced colours, backgrounds are replaced: a button drawn only by its fill turns into plain text.
    vanish = [t["t"] or t["tag"] for t in tg if forced and t["tag"] in ("button", "summary") and t["border"] == 0 and not t["underlined"]]
    return {
        "contrast": con, "unknown_bg": sum(1 for t in m["texts"] if t["img"]), "small24": small24, "small44": small44,
        "min_size": min(sizes) if sizes else None, "lt12": [(t["t"], t["size"]) for t in m["texts"] if t["size"] < 12],
        "lt16": sum(1 for x in sizes if x < 16), "n_text": len(sizes),
        "overflow": None if fixed else m["overflow"], "wide": m["wide"], "first": first.lower(), "hard": hard,
        "anim": m["anim"], "unnamed": [t["tag"] for t in tg if not t["named"]], "noalt": m["imgs"],
        "vanish": vanish, "vw": m["vw"], "vh": vh,
    }


def load_s(ex: dict, net: str) -> float:
    bw, rtt = NET.get(net, NET["4g"])
    return rtt * (2 + ex["requests"] / 6) + ex["bytes"] * 8 / bw


def persona_issues(p: dict, a: dict, ex: dict, goals: dict) -> list[str]:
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
    if u["forced_colors"] and a["vanish"]:
        out.append("forced_colors")
    if u["input"] == "keyboard" and ex["focus_invisible"]:
        out.append("focus_invisible")
    if u.get("managed", {}).get("blocked_external") and ex["hosts"]:
        out.append("external_blocked")
    if load_s(ex, u.get("network", "4g")) > SLOW_S:
        out.append("slow_load")
    g = goals.get(p["goal"]) if p["goal"] else None
    if g and not any(w.lower() in a["first"] for w in g.get("scent", [])):
        out.append("goal_not_first_screen")
    return out


HDR = ["contrast", "contrast_cvd", "target24", "target44_onehand", "thumb_reach", "text_lt12", "text_lt16_presby",
       "reflow", "motion", "forced_colors", "focus_invisible", "external_blocked", "slow_load", "goal_not_first_screen"]
BLOCKING = {"contrast", "contrast_cvd", "target24", "reflow", "goal_not_first_screen", "motion", "forced_colors",
            "focus_invisible", "external_blocked", "slow_load"}
CLASSES = ["phone_small", "phone", "phone_large", "foldable_cover", "tablet", "laptop", "desktop"]


def pct(a: int, n: int) -> str:
    return f"{100 * a / n:.0f}%" if n else "–"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("personas", type=Path, nargs="+")
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path, default=Path("UI.md"))
    ap.add_argument("--jobs", type=int, default=4, help="parallel browser processes")
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    base = Path(a.config).resolve().parent
    for o in [cfg, *cfg["screens"]]:
        if o.get("inject_css"):
            o["inject_css"] = str((base / o["inject_css"]).resolve())
    goals = cfg.get("goals", {})
    if cfg.get("journey"):
        goals = {**{k: v for k, v in json.loads((base / cfg["journey"]).read_text(encoding="utf-8"))["goals"].items() if v}, **goals}
    people, profiles = load_personas(a.personas, cfg.get("seed", "persona-validation"), cfg.get("roles_ui", {}), cfg.get("role_lang"))
    screens = cfg["screens"]
    for sc in screens:
        if not sc["url"].startswith(("file:", "http")):
            sc["url"] = (base / sc["url"]).resolve().as_uri() + sc.get("hash", "")
    conds = defaultdict(set)
    for sc in screens:
        for p in people:
            if applies(sc, p):
                conds[sc["name"]].add(condition(p, sc))
        if conds[sc["name"]]:
            conds[sc["name"]].update(special_keys(sc))
    print(f"{sum(len(v) for v in conds.values())} renders planned", flush=True)
    raw, extra = render(screens, dict(conds), cfg, a.jobs)
    fixed_of = {s["name"]: bool(s.get("fixed")) for s in screens}
    an = {k: analyse(v, fixed_of[k[0]], k[3]) for k, v in raw.items()}
    first_cache: dict = {}

    def first_of(k, h):
        if (k, h) not in first_cache:
            a2 = analyse(raw[k], fixed_of[k[0]], k[3], h)
            first_cache[(k, h)] = (a2["first"], a2["hard"])
        return first_cache[(k, h)]

    L = ["# UI check by persona", "",
         f"Personas: {len(people)} ({', '.join(sorted({p['src'] for p in people}))}). Thresholds and sources: references/ui.md, "
         "devices.md. Mechanical checks only; they find problems, they do not prove a design is good. Rendered with Chromium only.", ""]
    for prof in profiles:
        L.append(f"Profile: {prof.get('type', '?')} — {prof.get('purpose', '')} (not for: {', '.join(prof.get('not_for', [])) or 'none'})")
    if cfg.get("notes"):
        L += [f"- {n}" for n in cfg["notes"]]
    mix = Counter(p["ui"]["device_class"] for p in people)
    L += ["", "## Who was checked", "", "| Device class | Personas | Landscape | Font scale >1 | Dark | Forced colours | In-app browser | Managed device | Keyboard / screen reader |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c in CLASSES:
        g = [p["ui"] for p in people if p["ui"]["device_class"] == c]
        if g:
            L.append(f"| {c} | {len(g)} | {sum(u['orientation'] == 'landscape' for u in g)} | {sum(u['font_scale'] > 1 for u in g)} | "
                     f"{sum(u['color_scheme'] == 'dark' for u in g)} | {sum(u['forced_colors'] for u in g)} | {sum(u['browser'] == 'in_app' for u in g)} | "
                     f"{sum(u['managed']['on'] for u in g)} | {sum(u['input'] in ('keyboard', 'screen_reader') for u in g)} |")
    L += ["", "## Screens", "",
          "Base condition: the phone width closest to 390 px, no flags; first screen 724 px high. Reflow lists every width that scrolls sideways. Reduced motion, forced colours and dark mode are rendered once per screen at the base width and applied to the personas who use them.", "",
          "| Screen | Contrast fails (min) | +protan | +deutan | Targets <24 | <44 | Smallest text | Text <12 | Reflow | Forced colours: controls that vanish | Focus not visible | External hosts | Weight | Load on slow / 4G |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    out_json = {}
    for sc in screens:
        keys = sorted(k for k in an if k[0] == sc["name"])
        if not keys:
            continue
        plain = [k for k in keys if not any(k[2:])] or keys
        b = an[min(plain, key=lambda k: abs(k[1] - (sc.get("fixed") or 390)))]
        ex = extra[sc["name"]]
        mn = min((c[0] for c in b["contrast"]["none"]), default=None)
        refl = "n/a (fixed board)" if sc.get("fixed") else ", ".join(sorted({f"{k[1]}px" for k in keys if an[k]["overflow"]}, key=lambda x: int(x[:-2]))) or "ok"
        van = max((len(an[k]["vanish"]) for k in keys if k[3]), default=None)
        L.append(f"| {sc['name']} | {len(b['contrast']['none'])}{f' ({mn})' if mn else ''} | "
                 f"{len(b['contrast']['protan']) - len(b['contrast']['none']):+d} | {len(b['contrast']['deutan']) - len(b['contrast']['none']):+d} | "
                 f"{len(b['small24'])} | {len(b['small44'])} | {b['min_size']}px | {len(b['lt12'])} | {refl} | "
                 f"{'–' if van is None else van} | {len(ex['focus_invisible'])}/{ex['focus_seen']} | {len(ex['hosts'])} | "
                 f"{ex['bytes'] / 1e6:.2f} MB | {load_s(ex, 'slow'):.0f} s / {load_s(ex, '4g'):.1f} s |")
        out_json[sc["name"]] = {"extra": ex, **{"x".join(str(int(v)) for v in k[1:]): an[k] for k in keys}}

    results = defaultdict(list)  # screen -> [(persona, issues)]
    for sc in screens:
        for p in people:
            if applies(sc, p):
                k = (sc["name"], *condition(p, sc))
                fst, hard = first_of(k, screen_h(p))
                rmk, fck, dk = ((sc["name"], *x) for x in special_keys(sc))
                view = {**an[k], "first": fst, "hard": hard, "anim": an[rmk]["anim"], "vanish": an[fck]["vanish"]}
                if p["ui"]["color_scheme"] == "dark":
                    view["contrast"] = an[dk]["contrast"]
                results[sc["name"]].append((p, persona_issues(p, view, extra[sc["name"]],
                                                              goals if sc.get("goal_check", True) else {})))

    L += ["", "## Blocking issues by device class", "",
          "Share of personas on each screen with at least one blocking issue (" + ", ".join(sorted(BLOCKING)) + ").", "",
          "| Screen | " + " | ".join(c for c in CLASSES if mix[c]) + " |", "|---|" + "---|" * sum(1 for c in CLASSES if mix[c])]
    for sc in screens:
        r = results[sc["name"]]
        if r:
            L.append(f"| {sc['name']} | " + " | ".join(
                pct(sum(1 for p, i in r if p['ui']['device_class'] == c and BLOCKING & set(i)), sum(1 for p, _ in r if p['ui']['device_class'] == c))
                for c in CLASSES if mix[c]) + " |")
    L += ["", "## Share of personas affected, by issue", "",
          "| Screen | n | " + " | ".join(HDR) + " | any blocking |", "|---|" + "---|" * (len(HDR) + 2)]
    for sc in screens:
        r = results[sc["name"]]
        if r:
            cnt = Counter(x for _, i in r for x in i)
            L.append(f"| {sc['name']} | {len(r)} | " + " | ".join(pct(cnt[h], len(r)) for h in HDR) +
                     f" | **{pct(sum(1 for _, i in r if BLOCKING & set(i)), len(r))}** |")
    roles = sorted({p["role"] for p in people})
    L += ["", "## Blocking issues by role", "", "| Role | " + " | ".join(s["name"] for s in screens) + " |", "|---|" + "---|" * len(screens)]
    for role in roles:
        L.append(f"| {role} | " + " | ".join(
            pct(sum(1 for p, i in results[s['name']] if p['role'] == role and BLOCKING & set(i)),
                sum(1 for p, _ in results[s['name']] if p['role'] == role)) for s in screens) + " |")
    L += ["", "## Details", ""]
    for sc in screens:
        keys = sorted(k for k in an if k[0] == sc["name"])
        if not keys:
            continue
        plain = [k for k in keys if not any(k[2:])] or keys
        bk = min(plain, key=lambda k: abs(k[1] - (sc.get("fixed") or 390)))
        b = {**an[bk]}
        b["first"], b["hard"] = first_of(bk, 724)  # a common phone: 844 px screen minus bars
        ex = extra[sc["name"]]
        L += [f"### {sc['name']}", ""]
        for title, rows in (("Lowest contrast", sorted(b["contrast"]["none"])[:8]),
                            ("Only under deutan simulation", [c for c in sorted(b["contrast"]["deutan"])
                                                              if (c[2], c[3]) not in {(x[2], x[3]) for x in b["contrast"]["none"]}][:5]),
                            ("Targets under 24 px without spacing", b["small24"][:8]),
                            ("Text under 12 px", b["lt12"][:8]),
                            ("Hard thumb zone (top-left), first screen", b["hard"][:6]),
                            ("Unnamed controls", b["unnamed"][:6]),
                            ("Look like plain text in forced colours (no border)", sorted({x for k in keys if k[3] for x in an[k]["vanish"]})[:6]),
                            ("Focus not visible", ex["focus_invisible"][:6]),
                            ("External hosts", ex["hosts"][:6]),
                            ("Widths that scroll sideways (elements)", [f"{k[1]}px: {', '.join(an[k]['wide'][:3])}" for k in keys if an[k]["overflow"]][:4])):
            if rows:
                L.append(f"- {title}: " + "; ".join(" ".join(str(x) for x in (r if isinstance(r, (list, tuple)) else [r])) for r in rows))
        if sc.get("goal_check", True) and goals:
            miss = [g for g, v in goals.items() if not any(w.lower() in b["first"] for w in v.get("scent", []))]
            L.append(f"- Goals with no word on the first screen ({b['vw']}×724): {', '.join(miss) or 'none'}")
            if not sc.get("fixed"):
                land = [k for k in plain if 600 <= k[1] <= 1000]
                if land:
                    k = min(land, key=lambda k: abs(k[1] - 844))
                    fst, _ = first_of(k, 270)
                    miss2 = [g for g, v in goals.items() if not any(w.lower() in fst for w in v.get("scent", []))]
                    L.append(f"- Same on a phone held sideways ({k[1]}×270): {', '.join(miss2) or 'none'}")
        if b["unknown_bg"]:
            L.append(f"- Text over images (contrast not measured): {b['unknown_bg']}")
        L.append("")
    L += ["## Not checked here", "",
          "- Safari and Firefox rendering; real OS text scaling (approximated by a narrower viewport); screen-reader output.",
          "- Category web filters, storage cleared on exit, shared devices and observers: write them as expectations (devices.md).", ""]
    a.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    a.out.with_suffix(".json").write_text(json.dumps(out_json, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    a.out.with_name(a.out.stem + ".personas.json").write_text(json.dumps(
        {sc: [{"id": p["id"], "role": p["role"], "device_class": p["ui"]["device_class"], "issues": i} for p, i in r]
         for sc, r in results.items()}, ensure_ascii=False), encoding="utf-8")
    print(f"{len(people)} personas, {len(raw)} renders -> {a.out}")


if __name__ == "__main__":
    main()
