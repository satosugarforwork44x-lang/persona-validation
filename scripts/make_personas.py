#!/usr/bin/env python3
"""Generate source-grounded personas (deep users and visitors) from a spec.

Usage:
    python3 make_personas.py spec.json -o personas.json [--edge edge.json]

Standard library only. Every random draw is seeded from the persona id, so adding
personas never reshuffles the others (see references/pitfalls.md).
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

BIG5 = ("O", "C", "E", "A", "N")
HONESTY_DEFAULT = {  # coverage mix, not prevalence (references/honesty.md)
    "honest": 0.60, "social_desirable": 0.10, "self_deceived": 0.10,
    "self_blame": 0.07, "inconsistent_liar": 0.07, "consistent_liar": 0.06,
}
UNDETECTABLE = {"consistent_liar", "self_deceived"}
# Directions from sources, sizes are assumptions (references/online.md, personality.md).
ONLINE = {
    "ideal_self": {"N": 0.6, "E": -0.4},          # Gahlot & Imran 2025 (direction)
    "multiple_selves": {"N": 0.6},                 # Gahlot & Imran 2025 (direction)
    "belonging_need": {"A": 0.5, "N": 0.5},        # Seidman 2013 (direction)
    "self_presentation": {"N": 0.5, "C": -0.5},    # Seidman 2013 (direction)
    "communicates": {"E": 0.8},                    # Seidman 2013 (direction)
}
EFFECTS_DEFAULT = {"patience": {"C": 0.10, "N": -0.10}, "read_share": {"O": 0.10}}  # assumption


def pick(rng: random.Random, weights: dict[str, float]) -> str:
    keys = list(weights)
    return rng.choices(keys, weights=[weights[k] for k in keys])[0]


def clip(x: float, lim: float = 2.5) -> float:
    return max(-lim, min(lim, x))


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def get_path(obj: dict, path: str) -> Any:
    for part in path.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return None
        obj = obj[part]
    return obj


def holds(cond: dict, persona: dict) -> bool:
    """A condition like {"field": "traits.E", "op": ">", "value": 0.5}."""
    v = get_path(persona, cond["field"])
    if v is None:
        return False
    op, ref = cond.get("op", "=="), cond["value"]
    ops = {"==": lambda: v == ref, "!=": lambda: v != ref, ">": lambda: v > ref, "<": lambda: v < ref,
           ">=": lambda: v >= ref, "<=": lambda: v <= ref, "in": lambda: v in ref}
    return ops[op]()


@dataclass
class Persona:
    id: str
    kind: str
    role: str
    title: str
    sources: list[str]
    traits: dict[str, float]
    honesty: str
    detectable: bool
    generation: str | None
    context: dict[str, Any]
    online: dict[str, float] = field(default_factory=dict)
    extra: dict[str, float] = field(default_factory=dict)
    goal: str | None = None
    expect: dict[str, list[str]] = field(default_factory=lambda: {"must": [], "must_not": []})


def make_traits(rng: random.Random, offsets: dict[str, float]) -> dict[str, float]:
    return {k: round(clip(rng.gauss(offsets.get(k, 0.0), 1.0)), 2) for k in BIG5}


def make_online(rng: random.Random, t: dict[str, float]) -> dict[str, float]:
    out = {}
    for name, w in ONLINE.items():
        z = sum(w[k] * t[k] for k in w) + rng.gauss(0, 0.7)
        out[name] = round(sigmoid(z), 2)
    out["lurker"] = round(1 - out["communicates"], 2)
    return out


def scale(base: float, effects: dict[str, float], t: dict[str, float]) -> float:
    return base * max(0.3, 1 + sum(w * t.get(k, 0.0) for k, w in effects.items()))


def make_context(rng: random.Random, ctx: dict, t: dict, effects: dict, reading: dict) -> dict:
    lang = pick(rng, ctx.get("lang", {"en": 1.0}))
    r = reading.get(lang, reading.get("default", {"unit": "words", "min": 150, "mode": 238, "max": 400}))
    lo, hi = ctx.get("patience_s", [60, 600])
    patience = rng.lognormvariate(math.log(math.sqrt(lo * hi)), 0.45)
    share_lo, share_hi = ctx.get("read_share", [0.2, 0.45])
    return {
        "device": "mobile" if rng.random() < ctx.get("mobile", 0.7) else "desktop",
        "lang": lang,
        "translate": rng.random() < ctx.get("translate", 0.0),
        "patience_s": round(scale(patience, effects.get("patience", {}), t)),
        "read_share": round(min(0.95, scale(rng.uniform(share_lo, share_hi), effects.get("read_share", {}), t)), 2),
        "speed": round(rng.triangular(r["min"], r["max"], r["mode"])),
        "speed_unit": r["unit"],
        "entry": pick(rng, ctx.get("entry", {"home": 1.0})),
        "stake": ctx.get("stake", "general"),
    }


# Device catalogue: CSS px of the screen, portrait (references/devices.md). Weights inside a class are assumptions.
DEVICES = {
    "phone_small": [((320, 568), 0.2), ((360, 740), 0.8)],
    "phone": [((375, 667), 0.3), ((390, 844), 0.4), ((393, 852), 0.3)],
    "phone_large": [((412, 915), 0.6), ((430, 932), 0.4)],
    "foldable_cover": [((360, 800), 1.0)],
    "tablet": [((744, 1133), 0.25), ((820, 1180), 0.4), ((800, 1280), 0.25), ((1024, 1366), 0.1)],
    "laptop": [((1280, 720), 0.25), ((1366, 768), 0.25), ((1440, 900), 0.2), ((1536, 864), 0.3)],
    "desktop": [((1920, 1080), 0.8), ((2560, 1440), 0.2)],
}
HANDHELD = {"phone_small", "phone", "phone_large", "foldable_cover", "tablet"}
BARS = {"handheld": 120, "in_app": 50, "computer": 130}  # assumption: px taken by browser and OS bars

UI_DEFAULT = {  # shares; sources and assumptions in references/ui.md and devices.md
    "cvd": 0.026,            # JP mixed sexes (men ~5%, women ~0.2%); set 0.045 for Northern Europe
    "deutan_share": 0.75,    # assumption: deutan more common than protan
    "one_hand": 0.49,        # Hoober 2013, phone users only
    "presbyopia": 0.25,      # assumption; raise for older roles
    "text_zoom": 0.05,       # legacy alias of font_scale 2.0
    "font_scale": {"1.0": 0.85, "1.3": 0.1, "2.0": 0.05},  # assumption; x3 for the larger steps when presbyopia
    "reduced_motion": 0.05,  # assumption
    "distracted": 0.4,       # assumption, phone users only
    "stress": [0.1, 0.5],    # assumption; set per role
    "literacy": {"low": 0.15, "mid": 0.55, "high": 0.3},
    # assumptions unless the profile or analytics say otherwise
    "handheld_classes": {"phone_small": 0.15, "phone": 0.45, "phone_large": 0.25, "foldable_cover": 0.02, "tablet": 0.13},
    "computer_classes": {"laptop": 0.6, "desktop": 0.4},
    "landscape": 0.08,       # handheld held sideways
    "dark": 0.3, "forced_colors": 0.01,
    "keyboard_only": 0.02, "screen_reader": 0.01,
    "in_app": 0.0,           # set per role: share arriving from social media apps
    "browser_handheld": {"safari": 0.55, "chrome": 0.35, "samsung": 0.07, "firefox": 0.03},
    "browser_computer": {"chrome": 0.65, "edge": 0.2, "safari": 0.1, "firefox": 0.05},
    "network": {"wifi": 0.55, "4g": 0.4, "slow": 0.05},
    "managed": 0.05,         # share on company, school or library devices
    "shared_device": 0.05, "observed": 0.0,
}


def make_ui(rng: random.Random, mobile: bool, read_share: float, role_ui: dict | None = None,
            t: dict | None = None) -> dict:
    """UI conditions for one persona. Usable on any persona file (see ui_audit.py)."""
    u = {**UI_DEFAULT, **(role_ui or {})}
    t = t or {}
    presby = rng.random() < u["presbyopia"]
    cvd = "none"
    if rng.random() < u["cvd"]:
        cvd = "deutan" if rng.random() < u["deutan_share"] else "protan"
    lo, hi = u["stress"]
    cls = pick(rng, u["handheld_classes"] if mobile else u["computer_classes"])
    sizes = DEVICES[cls]
    w, h = pick(rng, {f"{a}x{b}": p for (a, b), p in sizes}).split("x")
    w, h = int(w), int(h)
    hand = cls in HANDHELD
    landscape = hand and rng.random() < u["landscape"]
    if landscape:
        w, h = h, w
    in_app = hand and rng.random() < u["in_app"]
    h -= BARS["handheld" if hand else "computer"] + (BARS["in_app"] if in_app else 0)
    fs = {k: v * (3 if presby and k != "1.0" else 1) for k, v in u["font_scale"].items()}
    scale = float(pick(rng, fs))
    if rng.random() < u["text_zoom"] * (3 if presby else 1) and scale < 2.0:
        scale = 2.0
    managed = rng.random() < u["managed"]
    inp = "touch" if hand else "mouse"
    if rng.random() < u["screen_reader"]:
        inp = "screen_reader"
    elif not hand and rng.random() < u["keyboard_only"]:
        inp = "keyboard"
    return {
        "device_class": cls, "viewport": [w, max(240, h)], "orientation": "landscape" if landscape else "portrait",
        "input": inp, "browser": "in_app" if in_app else ("old" if managed and rng.random() < 0.3 else
                                                           pick(rng, u["browser_handheld" if hand else "browser_computer"])),
        "network": pick(rng, u["network"]),
        "font_scale": scale, "text_zoom": scale,
        "color_scheme": "dark" if rng.random() < u["dark"] else "light",
        "forced_colors": rng.random() < u["forced_colors"],
        "cvd": cvd,
        "one_hand": cls.startswith("phone") and not landscape and rng.random() < u["one_hand"],
        "presbyopia": presby,
        "reduced_motion": rng.random() < u["reduced_motion"],
        "distracted": hand and rng.random() < u["distracted"],
        "stress": round(min(1.0, max(0.0, rng.uniform(lo, hi) + 0.1 * t.get("N", 0.0))), 2),
        "literacy": pick(rng, u["literacy"]),
        "reading": "scan" if read_share < 0.35 else "read",
        "managed": {"on": managed, "blocked_external": managed, "no_storage": managed and rng.random() < 0.3,
                    "category_filtered": managed and rng.random() < 0.3},
        "shared_device": rng.random() < u["shared_device"],
        "observed": rng.random() < u["observed"],
    }


def check_profile(spec: dict) -> list[str]:
    """Step 0 (references/profile.md): refuse roles the product is not for; return warnings."""
    prof = spec.get("profile")
    if not prof:
        return ["no profile: write Step 0 (references/profile.md) before trusting results"]
    warn = []
    not_for = set(prof.get("not_for", []))
    allowed = set(prof.get("for", [])) | {r.get("role") for r in prof.get("arrives_by_mistake", [])}
    for kind in ("deep", "visitors"):
        for r in (spec.get(kind) or {}).get("roles", []):
            if r["role"] in not_for:
                raise SystemExit(f"role '{r['role']}' is listed in profile.not_for; remove it or change the profile")
            if allowed and r["role"] not in allowed:
                warn.append(f"role '{r['role']}' is neither in profile.for nor arrives_by_mistake")
            if prof.get("minors") is False and r.get("minor"):
                warn.append(f"role '{r['role']}' is a minor but profile.minors is false")
    need = []
    if prof.get("sensitive"):
        need.append("shared-device and observed personas (profile.sensitive)")
    if prof.get("interacts"):
        need.append("misuse personas (profile.interacts; references/misuse.md)")
    if prof.get("minors") not in (None, False):
        need.append("minor and guardian personas")
    if need:
        warn.append("write by hand: " + "; ".join(need))
    return warn


def profile_ui(spec: dict) -> dict:
    """Turn profile.devices / managed / sensitive into UI defaults."""
    prof, out = spec.get("profile") or {}, {}
    dev = prof.get("devices")
    if dev:
        hand = {k: v for k, v in dev.items() if k in HANDHELD or k == "phone"}
        comp = {k: v for k, v in dev.items() if k in ("laptop", "desktop")}
        if "phone" in hand and not any(k.startswith("phone_") for k in dev):
            p = hand.pop("phone")
            hand.update({"phone_small": 0.15 * p, "phone": 0.6 * p, "phone_large": 0.25 * p})  # split: assumption
        if hand:
            out["handheld_classes"] = hand
        if comp:
            out["computer_classes"] = comp
    if "managed" in prof:
        out["managed"] = prof["managed"]
    if prof.get("sensitive"):
        out["shared_device"], out["observed"] = 0.1, 0.05  # assumption
    return out


def handheld_share(spec: dict) -> float | None:
    dev = (spec.get("profile") or {}).get("devices")
    if not dev:
        return None
    tot = sum(dev.values())
    return sum(v for k, v in dev.items() if k in HANDHELD or k == "phone") / tot if tot else None


def build(spec: dict) -> dict:
    seed = str(spec.get("seed", "persona-validation"))
    honesty_mix = spec.get("honesty_mix", HONESTY_DEFAULT)
    gens = spec.get("generations")
    effects = spec.get("effects", EFFECTS_DEFAULT)
    reading = spec.get("reading", {})
    layers = set(spec.get("layers", ["online"]))
    warnings = check_profile(spec)
    pui = profile_ui(spec)
    hs = handheld_share(spec)
    out: dict[str, list] = {"deep": [], "visitors": []}
    for kind, prefix in (("deep", "D"), ("visitors", "V")):
        block = spec.get(kind)
        if not block:
            continue
        roles = block["roles"]
        total = sum(r["weight"] for r in roles)
        n = 0
        for role in roles:
            count = round(block["count"] * role["weight"] / total)
            for i in range(count):
                pid = f"{prefix}{n:04d}"
                n += 1
                rng = random.Random(f"{seed}:{kind}:{role['role']}:{i}")
                t = make_traits(rng, role.get("offsets", {}))
                hon = pick(rng, honesty_mix) if kind == "deep" else "honest"
                p = Persona(
                    id=pid, kind=kind, role=role["role"], title=role.get("title", role["role"]),
                    sources=role.get("sources", []), traits=t, honesty=hon,
                    detectable=hon not in UNDETECTABLE,
                    generation=pick(rng, gens) if gens else None,
                    context=make_context(rng, ({"mobile": hs} if hs is not None else {}) | role.get("context", {}),
                                         t, effects, reading),
                )
                if "online" in layers:
                    p.online = make_online(rng, t)
                if "risk" in layers:
                    p.extra["sensation_seeking"] = round(clip(rng.gauss(0.3 * t["E"], 1.0)), 2)
                if "dark" in layers:  # skewed: most people low (assumption)
                    p.extra["dark_triad"] = round(clip(rng.gammavariate(1.5, 0.6) - 0.9), 2)
                if "vitality" in layers:
                    p.extra["vitality"] = round(clip(rng.gauss(-0.3 * t["N"], 1.0)), 2)
                if "ui" in layers:
                    p.extra["ui"] = make_ui(rng, p.context["device"] == "mobile", p.context["read_share"],
                                            {**pui, **(role.get("ui") or {})}, t)
                if kind == "visitors":
                    p.goal = pick(rng, role.get("goals", {"browse": 1.0}))
                d = asdict(p)
                for rule in role.get("expect", []):
                    if all(holds(c, d) for c in rule.get("when", [])):
                        for k in ("must", "must_not"):
                            d["expect"][k] += rule.get(k, [])
                out[kind].append(d)
    out["assumptions"] = {
        "honesty_mix": honesty_mix, "effects": effects, "online_weights": ONLINE, "ui_default": UI_DEFAULT, "devices": {k: [list(x[0]) for x in v] for k, v in DEVICES.items()},
        "note": "Directions come from sources; sizes and mixes are assumptions (references/).",
    }
    out["profile"] = spec.get("profile")
    out["warnings"] = warnings
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec", type=Path)
    ap.add_argument("-o", "--out", type=Path, default=Path("personas.json"))
    ap.add_argument("--edge", type=Path, help="hand-written edge personas to append (JSON list)")
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text(encoding="utf-8"))
    res = build(spec)
    if a.edge:
        res["deep"] += json.loads(a.edge.read_text(encoding="utf-8"))
    res["sources"] = spec.get("sources", {})
    a.out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"deep {len(res['deep'])}  visitors {len(res['visitors'])}  -> {a.out}")
    for w in res["warnings"]:
        print("warning:", w)


if __name__ == "__main__":
    main()
