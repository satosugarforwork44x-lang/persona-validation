#!/usr/bin/env python3
"""Measure pages of a running product with Playwright, for journey_sim.py.

Usage:
    python3 measure_pages.py --base "file:///path/index.html#/" --routes "" help quiz \
        --locale ja-JP --locale en-US -o pages.json

For each locale, width and route it records: visible text length (characters and words),
text blocks, links to other routes (with vertical position) and the text on the first screen
("scent"). Requires: pip install playwright && playwright install chromium
"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

MEASURE = r"""([sel, blockSel, base, routes]) => {
  const v = document.querySelector(sel) || document.body, H = innerHeight;
  const txt = e => (e.innerText || e.textContent || '').trim();
  const firstScreen = [...v.querySelectorAll('h1,h2,h3,p,a,button,li,small,span')]
    .filter(e => { const r = e.getBoundingClientRect(); return r.top < H && r.bottom > 0; }).map(txt).join(' ');
  const toRoute = href => { try { const u = new URL(href, location.href).href; for (const r of routes) if (u === base + r || u === base + r + '/') return r; } catch (e) {} return null; };
  const links = [...document.querySelectorAll('a[href]')].map(a => ({ h: toRoute(a.getAttribute('href')), y: a.getBoundingClientRect().top + scrollY, t: txt(a) })).filter(l => l.h !== null);
  const blocks = [...v.querySelectorAll(blockSel)].map(e => ({ c: txt(e).replace(/\s+/g, '').length, w: txt(e).split(/\s+/).filter(Boolean).length }));
  const all = txt(v);
  return { chars: all.replace(/\s+/g, '').length, words: all.split(/\s+/).filter(Boolean).length, scent: firstScreen, links, blocks, H };
}"""


async def measure(base: str, routes: list[str], locales: list[str], widths: list[int],
                  selector: str, block_selector: str, storage: dict | None) -> dict:
    from playwright.async_api import async_playwright
    out: dict = {"base": base, "routes": routes, "pages": {}}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for loc in locales:
            for w in widths:
                # Explicit locale: headless Chromium is en-US otherwise (references/pitfalls.md).
                page = await browser.new_page(locale=loc, viewport={"width": w, "height": 844 if w < 700 else 900})
                await page.goto(base + routes[0])
                if storage is not None:
                    # Values are written exactly as given; JSON-encode them in the file if the product JSON.parses.
                    await page.evaluate("s => { localStorage.clear(); for (const [k, v] of Object.entries(s)) localStorage.setItem(k, v); }", storage)
                for r in routes:
                    await page.goto(base + r)
                    await page.reload()
                    await page.wait_for_timeout(80)
                    out["pages"][f"{loc}|{w}|{r}"] = await page.evaluate(MEASURE, [selector, block_selector, base, routes])
                await page.close()
        await browser.close()
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="URL prefix routes are appended to (e.g. https://site/ or file:///…/index.html#/)")
    ap.add_argument("--routes", nargs="+", required=True, help='routes; the first is home ("" allowed)')
    ap.add_argument("--locale", action="append", default=None, help="repeatable; default en-US")
    ap.add_argument("--width", action="append", type=int, default=None, help="repeatable; default 390 and 1280")
    ap.add_argument("--selector", default="body", help="main content container")
    ap.add_argument("--blocks", default="section, article, li, p", help="selector for text blocks")
    ap.add_argument("--storage", type=Path, help="JSON object of localStorage values to set before measuring")
    ap.add_argument("-o", "--out", type=Path, default=Path("pages.json"))
    a = ap.parse_args()
    storage = json.loads(a.storage.read_text()) if a.storage else None
    res = asyncio.run(measure(a.base, a.routes, a.locale or ["en-US"], a.width or [390, 1280], a.selector, a.blocks, storage))
    a.out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(res['pages'])} page measurements -> {a.out}")


if __name__ == "__main__":
    main()
