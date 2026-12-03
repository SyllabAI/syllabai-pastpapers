#!/usr/bin/env python3
"""task46_36_kb_fetch.py — Task-46 Wave K-b source-gap acquisition probe
(addendum-28 machinery): drive Chromium against the WAF-protected mirrors
to locate the official/third-party artifacts of record:
  - 2023-06/4CP0-2B qp.pdf (Paper 2B QP, June 2023)
  - 2023-06/4CP0-2C qp.pdf (Paper 2C QP, June 2023)
  - 2025-06/4WM2H-01 MS replacement candidate (q19 text-layer gap)
Zero repo mutation: everything lands in waveJ_stage/kb_sources/.
"""
import os
import sys
import time

STAGE = "/home/z/my-project/waveJ_stage/kb_sources"
os.makedirs(STAGE, exist_ok=True)

from playwright.sync_api import sync_playwright  # noqa: E402

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


def dump_links(page, url, out, keywords):
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(4000)
    links = page.eval_on_selector_all(
        "a", "els => els.map(e => ({href: e.href, text: (e.innerText || '').trim()}))")
    with open(out, "w") as f:
        for l in links:
            f.write(f"{l['text'][:80]}\t{l['href']}\n")
    hits = [l for l in links
            if any(k.lower() in (l["text"] or "").lower() or
                   k.lower() in (l["href"] or "").lower() for k in keywords)]
    print(f"{url}: {len(links)} links, {len(hits)} hits")
    for l in hits[:40]:
        print(f"  [{(l['text'] or '')[:60]}] {l['href'][:150]}")
    return hits


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        ctx = browser.new_context(user_agent=UA, viewport={"width": 1366, "height": 900})
        page = ctx.new_page()
        # PMT IGCSE CS Paper 2 page (the corpus's recorded MS source archive)
        try:
            dump_links(page,
                       "https://www.physicsandmathstutor.com/past-papers/gcse-computer-science/edexcel-igcse-paper-2/",
                       f"{STAGE}/pmt_paper2_links.tsv",
                       ["2023", "2B", "2C", "4CP0"])
        except Exception as e:  # noqa: BLE001
            print(f"PMT page failed: {e}")
        browser.close()


if __name__ == "__main__":
    main()
