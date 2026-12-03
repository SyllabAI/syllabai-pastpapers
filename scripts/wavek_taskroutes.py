#!/usr/bin/env python3
"""wavek_taskroutes.py — Task-46 Wave K: structural evidence for the
new-route classes (K2 4IT1 task-structured QP x10, K3 2011-06/4HB0-02
inline body numbering, K4 2012-06/4HB0-01/02 Regular-weight labels,
K5 2023-01/4ET1-01/01R section-restart booklet). Read-only; dumps into
waveJ_stage/k_forensics/. Zero repo mutation.
"""
import json
import re
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
sys.path.insert(0, f"{REPO}/scripts")
import pp_2121_trim_lib as lib  # noqa: E402

STAGE = "/home/z/my-project/waveJ_stage/k_forensics"
Q = {r["dir"]: r for r in json.load(open("/home/z/my-project/waveJ_stage/queue_k.json"))}

RE_TASK = re.compile(r"^Task$", re.IGNORECASE)
RE_TASK_CODE = re.compile(r"^([A-D])(\d{1,2})([a-z]?)$", re.IGNORECASE)
RE_SECTION = re.compile(r"^(SECTION)$", re.IGNORECASE)


def task_scan(path):
    """Task-header / section / inline-marks scan for a task-structured QP."""
    d = lib.fitz.open(path)
    n_pages = len(d)
    tasks, sections, marks_words = [], [], 0
    bold_sizes = {}
    for p in range(len(d)):
        pv = lib.page_view(d[p])
        ws = lib.words_of(pv)
        for i, w in enumerate(ws):
            t = w[4].strip()
            cx, cy = (w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0
            sp = None
            for s in lib.spans_of(pv):
                b = s["bbox"]
                if (b[0] - 0.5 <= cx <= b[2] + 0.5
                        and b[1] - 0.5 <= cy <= b[3] + 0.5):
                    sp = s
                    break
            font = sp["font"] if sp else "?"
            size = round(sp["size"], 2) if sp else 0
            if RE_TASK.match(t) and "Bold" in font:
                # the task code prints as the NEXT word on the same baseline
                nxt = next((x for x in ws[i + 1:]
                            if abs(x[1] - w[1]) < 2.0 and x[0] >= w[0]), None)
                code = ""
                if nxt is not None and RE_TASK_CODE.match(nxt[4].strip()):
                    code = nxt[4].strip()
                tasks.append({"page": p, "task": code, "y0": round(w[1], 1),
                              "x0": round(w[0], 1), "font": font,
                              "size": size})
            elif RE_SECTION.match(t) and "Bold" in font:
                sections.append({"page": p, "t": "SECTION",
                                 "y0": round(w[1], 1)})
            elif re.fullmatch(r"\(\d{1,2}\)", t):
                marks_words += 1
    d.close()
    return {"pages": n_pages,
            "tasks": tasks, "sections": sections,
            "inline_marks_words": marks_words}


def body_digits(path, x_lo=25, x_hi=140):
    """Digit words in the body column (non-gutter geometry) with fonts."""
    d = lib.fitz.open(path)
    out = []
    for p in range(len(d)):
        pv = lib.page_view(d[p])
        try:
            fr, _fw = lib.qp_frame_rect(pv)
        except lib.TrimError:
            fr = None
        for w in lib.words_of(pv):
            t = w[4].strip()
            if not re.fullmatch(r"\*?\d{1,2}[.:]?", t):
                continue
            if not (x_lo <= w[0] <= x_hi):
                continue
            cx, cy = (w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0
            sp = None
            for s in lib.spans_of(pv):
                b = s["bbox"]
                if (b[0] - 0.5 <= cx <= b[2] + 0.5
                        and b[1] - 0.5 <= cy <= b[3] + 0.5):
                    sp = s
                    break
            out.append({"page": p, "t": t, "x0": round(w[0], 1),
                        "y0": round(w[1], 1),
                        "frame_x0": round(fr.x0, 1) if fr else None,
                        "font": sp["font"] if sp else None,
                        "size": round(sp["size"], 2) if sp else None})
    d.close()
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"

    if which in ("all", "k2"):
        print("== K2 4IT1-02 task structure (10 sessions) ==")
        res = {}
        for r in json.load(open("/home/z/my-project/waveJ_stage/queue_k.json")):
            if r["kcls"] != "K2":
                continue
            scan = task_scan(f"{REPO}/{r['full']}/qp.pdf")
            seq = [t["task"] for t in scan["tasks"]]
            res[r["dir"]] = scan
            print(f"  {r['dir']}: tasks={seq}")
            print(f"    sections={[s['t'] for s in scan['sections']]}"
                  f" inline_marks_words={scan['inline_marks_words']}")
        json.dump(res, open(f"{STAGE}/k2_task_scan.json", "w"), indent=1)
        print("  dumped k2_task_scan.json")

    if which in ("all", "k3"):
        print("== K3 2011-06/4HB0-02 qp body digits ==")
        bd = body_digits(f"{REPO}/{Q['2011-06/4HB0-02']['full']}/qp.pdf")
        json.dump(bd, open(f"{STAGE}/k3_body_digits.json", "w"), indent=1)
        seq = [int(b["t"].rstrip(".:").lstrip("*")) for b in bd]
        print(f"  body-digit words: {len(bd)}, sequence: {seq[:20]}")
        fonts = {}
        for b in bd:
            fonts[(b["font"], b["size"])] = fonts.get((b["font"], b["size"]), 0) + 1
        print(f"  font/size: {fonts}")

    if which in ("all", "k4"):
        print("== K4 2012-06/4HB0-01/02 qp body digits ==")
        for dd in ("2012-06/4HB0-01", "2012-06/4HB0-02"):
            bd = body_digits(f"{REPO}/{Q[dd]['full']}/qp.pdf")
            json.dump(bd, open(f"{STAGE}/k4_{dd.replace('/', '_')}.json", "w"),
                      indent=1)
            seq = [int(b["t"].rstrip(".:").lstrip("*")) for b in bd]
            print(f"  {dd}: {len(bd)} words, sequence {seq[:20]}")
            fonts = {}
            for b in bd:
                fonts[(b["font"], b["size"])] = \
                    fonts.get((b["font"], b["size"]), 0) + 1
            print(f"    font/size: {fonts}")

    if which in ("all", "k5"):
        print("== K5 2023-01/4ET1-01 qp gutter + zone-outer digits ==")
        from waveJ_anatomy import qp_anatomy
        an = qp_anatomy(f"{REPO}/{Q['2023-01/4ET1-01']['full']}/qp.pdf",
                        pages=list(range(0, 8)))
        json.dump(an, open(f"{STAGE}/k5_et1_qp.json", "w"), indent=1,
                  default=str)
        for p, v in an["per_page"].items():
            dw = v["digit_words"]
            if dw or v["c_task44"]:
                print(f"  p{p} frame={v['frame']}")
                for d in dw:
                    print("   ", d)
