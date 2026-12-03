#!/usr/bin/env python3
"""wavek_forensics.py — Task-46 Wave K: word-level forensics for the 31
residue dirs (addendum-34 taxonomy of record). Read-only: dumps per-dir JSON
evidence into waveJ_stage/k_forensics/, prints concise per-class summaries.
Zero repo mutation.
"""
import json
import re
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
sys.path.insert(0, f"{REPO}/scripts")
import pp_2121_trim_lib as lib  # noqa: E402
from waveJ_anatomy import qp_anatomy, ms_anatomy  # noqa: E402

STAGE = "/home/z/my-project/waveJ_stage/k_forensics"
Q = {r["dir"]: r for r in json.load(open("/home/z/my-project/waveJ_stage/queue_k.json"))}

import os  # noqa: E402
os.makedirs(STAGE, exist_ok=True)


def side_path(dir_, side):
    return f"{REPO}/{Q[dir_]['full']}/{side}.pdf"


def dump(name, obj):
    with open(f"{STAGE}/{name}.json", "w") as f:
        json.dump(obj, f, indent=1, default=str)
    print(f"  dumped {name}.json", flush=True)


def footer_lines(path, pages=None):
    """Raw footer-line texts (page, y0, text) for FOOTER_RE diagnosis (K6)."""
    d = lib.fitz.open(path)
    out = []
    for p in range(len(d)):
        if pages is not None and p not in pages:
            continue
        pv = lib.page_view(d[p])
        d2 = pv.get_text("dict")
        for blk in d2["blocks"]:
            if blk["type"] != 0:
                continue
            for ln in blk["lines"]:
                txt = "".join(s["text"] for s in ln["spans"])
                if "Total" in txt or "total" in txt:
                    out.append({"page": p, "y0": round(ln["bbox"][1], 1),
                                "text": txt.strip()[:120]})
    d.close()
    return out


def right_col_rows(path, pages=None):
    """Right-column (x>600) row content per border row (K7 diagnosis)."""
    d = lib.fitz.open(path)
    out = {}
    for p in range(len(d)):
        if pages is not None and p not in pages:
            continue
        pv = lib.page_view(d[p])
        b = lib.ms_borders(pv)
        if not b:
            continue
        ys = [x[0] for x in b]
        rows = {}
        for w in lib.words_of(pv):
            if w[0] <= 600:
                continue
            i = -1
            for j, yy in enumerate(ys):
                if yy <= w[1]:
                    i = j
                else:
                    break
            if i >= 0:
                rows.setdefault(i, []).append((round(w[0], 1), w[4].strip()))
        out[p] = {"n_borders": len(b),
                  "rows": {i: sorted(v) for i, v in sorted(rows.items())
                           if i >= len(b) - 3}}
    d.close()
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"

    if which in ("all", "k6"):
        # K6: 2015-06/4HB0-02 QP footer lines vs FOOTER_RE
        print("== K6 2015-06/4HB0-02 qp footers ==")
        p = side_path("2015-06/4HB0-02", "qp")
        fl = footer_lines(p)
        m = [x for x in fl if not lib.FOOTER_RE.search(x["text"])]
        print(f"  footer-ish lines: {len(fl)}, FOOTER_RE-miss: {len(m)}")
        for x in m:
            print("   MISS", x)
        dump("k6_footer_lines", {"lines": fl, "miss": m})
        import re as _re
        WID = _re.compile(
            r"\(?\s*Total (?:for )?Question (\d+)\s*(?:is|=)\s*(\d+) [Mm]arks?\)")
        print("  widened-(?:for )? catches:",
              [x["text"] for x in m if WID.search(x["text"])])

    if which in ("all", "k7"):
        # K7: 2017-06/4HB0-01 MS right-column 'Total' rows
        print("== K7 2017-06/4HB0-01 ms right-col rows ==")
        rc = right_col_rows(side_path("2017-06/4HB0-01", "ms"))
        hits = {}
        for p, v in rc.items():
            for i, words in v["rows"].items():
                joined = " ".join(t for _x, t in words).lower()
                if "total" in joined:
                    hits[f"p{p}r{i}"] = words
        for k, v in hits.items():
            print("  ", k, v[:6])
        dump("k7_right_col", {"pages": rc, "total_rows": hits})

    if which in ("all", "k8"):
        # K8: 2025-06/4WPH1-1P QP gutter digits + Bold state (pages 1-4)
        print("== K8 2025-06/4WPH1-1P qp anatomy p1-4 ==")
        an = qp_anatomy(side_path("2025-06/4WPH1-1P", "qp"), pages=[0, 1, 2, 3])
        for p, v in an["per_page"].items():
            dw = [d for d in v["digit_words"]]
            print(f"  p{p}: frame={v['frame']}")
            for d in dw:
                print("   ", d)
        dump("k8_wph1_qp", an)

    if which in ("all", "k9"):
        # K9: 2025-06/4EA1-01R MS — q5 label line forensics (whole doc scan)
        print("== K9 2025-06/4EA1-01R ms anatomy ==")
        an = ms_anatomy(side_path("2025-06/4EA1-01R", "ms"))
        n_dw = sum(len(v["digit_words"]) for v in an["per_page"].values())
        print(f"  pages {an['pages']}, digit-words-in-window {n_dw}")
        dump("k9_ea1_ms", an)

    if which in ("all", "k10"):
        # K10: 2025-06/4WM2H-01 MS — verify '19' label absence in text layer
        print("== K10 2025-06/4WM2H-01 ms '19' audit ==")
        d = lib.fitz.open(side_path("2025-06/4WM2H-01", "ms"))
        hits = []
        for p in range(len(d)):
            for w in lib.words_of(lib.page_view(d[p])):
                t = w[4].strip()
                if t == "19":
                    hits.append({"page": p, "x0": round(w[0], 1),
                                 "y0": round(w[1], 1)})
            txt = d[p].get_text("text")
            if re.search(r"(?m)^\s*19\b", txt):
                hits.append({"page": p, "note": "raw-text line-start 19"})
        d.close()
        print(f"  standalone-'19' hits: {hits}")
        dump("k10_wm2h_19", {"hits": hits})
