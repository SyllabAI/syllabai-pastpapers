#!/usr/bin/env python3
"""waveJ_anatomy.py — Task-46 Wave J: word-level anatomy for residue dirs.

For a given dir + side, dump per page: frame/anchor state, marker candidates
per mode, and the raw digit words near the label/gutter column with font/size
— the evidence needed to root-cause detection gaps. Read-only.
"""
import json
import re
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
sys.path.insert(0, f"{REPO}/scripts")
import pp_2121_trim_lib as lib  # noqa: E402

RE_DIGIT = re.compile(r"^\*?\d{1,2}[.:]?$")


def qp_anatomy(path, pages=None):
    d = lib.fitz.open(path)
    out = {"pages": len(d), "per_page": {}}
    rng = pages if pages is not None else range(len(d))
    for p in rng:
        pv = lib.page_view(d[p])
        try:
            fr = lib.qp_frame_rect(pv)[0]
        except lib.TrimError:
            fr = None
        c44 = lib.qp_markers(pv, mode="task44")
        c24 = lib.qp_markers(pv, mode="legacy24")
        c13 = lib.qp_markers(pv, mode="size13")
        ws = lib.words_of(pv)
        fx0 = fr.x0 if fr is not None else None
        x_lo = (fx0 - 30) if fx0 is not None else 20
        x_hi = (fx0 + 60) if fx0 is not None else 120
        raw = []
        for w in ws:
            x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4].strip()
            if not (x_lo <= x0 <= x_hi and RE_DIGIT.match(t)):
                continue
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            sp = [s for s in lib.spans_of(pv)
                  if s["bbox"][0] - 0.5 <= cx <= s["bbox"][2] + 0.5
                  and s["bbox"][1] - 0.5 <= cy <= s["bbox"][3] + 0.5]
            raw.append({"t": t, "x0": round(x0, 1), "y0": round(y0, 1),
                        "x1": round(x1, 1),
                        "font": sp[0]["font"] if sp else None,
                        "size": round(sp[0]["size"], 2) if sp else None})
        out["per_page"][p] = {
            "frame": [round(v, 1) for v in fr] if fr else None,
            "c_task44": [(c[0], round(c[1], 1), round(c[4], 1)) for c in c44],
            "c_legacy24": [(c[0], round(c[1], 1), round(c[4], 1)) for c in c24],
            "c_size13": [(c[0], round(c[1], 1), round(c[4], 1)) for c in c13],
            "digit_words": raw,
        }
    d.close()
    return out


def ms_anatomy(path, pages=None):
    d = lib.fitz.open(path)
    out = {"pages": len(d), "per_page": {}}
    rng = pages if pages is not None else range(len(d))
    from collections import Counter as _C
    anchors = []
    for p in range(len(d)):
        pv = lib.page_view(d[p])
        w = lib.words_of(pv)
        qw = [x for x in w if x[4].strip() == "Question" and 20 <= x[0] < 260]
        if qw:
            anchors.append(min(qw, key=lambda x: x[0])[0])
        else:
            b = lib.ms_borders(pv)
            if b:
                anchors.append(min(x[2] for x in b))
    fallback = _C(round(a) for a in anchors).most_common(1)[0][0] if anchors else None
    out["fallback_anchor"] = fallback
    for p in rng:
        pv = lib.page_view(d[p])
        b = lib.ms_borders(pv)
        w = lib.words_of(pv)
        qw = [x for x in w if x[4].strip() == "Question" and 20 <= x[0] < 260]
        anchor = min(qw, key=lambda x: x[0])[0] if qw else \
            (min(x[2] for x in b) if b else fallback)
        c44 = lib.ms_markers(pv, fallback_anchor=fallback)
        c24 = lib.ms_markers(pv, fallback_anchor=fallback, mode="legacy24")
        lo, hi = anchor - 14.0, anchor + 45.0
        raw = []
        for x in w:
            x0, y0, x1, y1, t = x[0], x[1], x[2], x[3], x[4].strip()
            if not (anchor - 30 <= x0 <= anchor + 55 and x1 <= anchor + 130):
                continue
            if not re.match(r"^\*?\d{1,2}([.:]|\(.*\))?", t):
                continue
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            sp = [s for s in lib.spans_of(pv)
                  if s["bbox"][0] - 0.5 <= cx <= s["bbox"][2] + 0.5
                  and s["bbox"][1] - 0.5 <= cy <= s["bbox"][3] + 0.5]
            lm = lib._leftmost_on_line(w, x)
            raw.append({"t": t[:20], "x0": round(x0, 1), "y0": round(y0, 1),
                        "x1": round(x1, 1), "leftmost": lm,
                        "font": sp[0]["font"] if sp else None,
                        "size": round(sp[0]["size"], 2) if sp else None})
        out["per_page"][p] = {
            "anchor": round(anchor, 1) if anchor else None,
            "n_borders": len(b),
            "header": bool(qw),
            "c_task44": [(c[0], round(c[1], 1)) for c in c44],
            "c_legacy24": [(c[0], round(c[1], 1)) for c in c24],
            "digit_words": raw,
        }
    d.close()
    return out


def main():
    dir_, side = sys.argv[1], sys.argv[2]
    pages = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    q = {r["dir"]: r for r in json.load(
        open("/home/z/my-project/waveJ_stage/queue73_resolved.json"))}
    rec = q[dir_]
    path = f"{REPO}/{rec['full']}/{side}.pdf"
    anat = (qp_anatomy if side == "qp" else ms_anatomy)(path, pages)
    print(json.dumps(anat, indent=1, default=str))


if __name__ == "__main__":
    main()
