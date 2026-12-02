#!/usr/bin/env python3
"""waveJ_runmax_forensics.py — Task-46 Wave J: run-max class forensics.

For each run-max-class dir: dump the QP footer-derived expected structure,
the DP marker runs the chain produces, and the leftover pool — the exact
inputs to the `run max N != expected M` TrimError — plus MS-side equivalent
when the MS carries the run gate. Read-only: zero mutation, no renders.
"""
import json
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
sys.path.insert(0, f"{REPO}/scripts")
import pp_2121_trim_lib as lib  # noqa: E402
import yaml  # noqa: E402


def runs_brief(runs):
    out = []
    for r in runs:
        qs = [lib._q_of(c) for c in r]
        out.append({"pages": sorted({c[0] for c in r}),
                    "q": qs, "max": max(qs) if qs else None})
    return out


def dump_qp(path):
    d = lib.fitz.open(path)
    pv = {p: lib.page_view(d[p]) for p in range(len(d))}
    per_page = {p: lib.qp_markers(pv[p]) for p in range(len(d))}
    n_cand = {p: len(v) for p, v in per_page.items() if v}
    expected = lib.qp_footer_structure(d)
    runs = []
    pool_err = None
    try:
        runs = lib._dp_runs(per_page, lib.qp_dp_chain, "QP",
                            expected_runs=expected)
    except lib.TrimError as e:
        pool_err = str(e)
    # candidate anatomy: where do the candidates sit relative to the frame?
    anat = {}
    for p, cands in per_page.items():
        if not cands:
            continue
        for c in cands[:40]:
            anat.setdefault(p, []).append(
                {"q": c[0], "y0": round(c[1], 1), "y1": round(c[2], 1),
                 "x0": round(c[3], 1), "x1": round(c[4], 1),
                 "font": c[5] if len(c) > 5 else None})
    # footer anatomy
    foot = {}
    for p in range(len(d)):
        f = lib.qp_footers(pv[p])
        if f:
            foot[p] = {q: round(y, 1) for q, (y, _m) in f.items()}
    d.close()
    return {"pages": len(pv), "n_candidates": n_cand, "expected_runs": expected,
            "dp_runs": runs_brief(runs), "dp_error": pool_err,
            "candidates": anat, "footers": foot}


def dump_ms(path, expected_runs):
    """Replicate render_ms's marker/run flow up to (not including) the run
    gate refusal — dump DP runs + leftover pool for the MS side."""
    from collections import Counter as _C
    d = lib.fitz.open(path)
    n_pages = len(d)
    anchors = []
    for p in range(n_pages):
        pv = lib.page_view(d[p])
        w = lib.words_of(pv)
        qw = [x for x in w if x[4].strip() == "Question" and 20 <= x[0] < 260]
        if qw:
            anchors.append(min(qw, key=lambda x: x[0])[0])
        else:
            b = lib.ms_borders(pv)
            if b:
                anchors.append(min(x[2] for x in b))
    fallback_anchor = None
    if anchors:
        fallback_anchor = _C(round(a) for a in anchors).most_common(1)[0][0]
    per_page = {p: lib.ms_markers(lib.page_view(d[p]),
                                  fallback_anchor=fallback_anchor)
                for p in range(n_pages)}
    n_cand_raw = {p: len(v) for p, v in per_page.items() if v}
    capped = dict(per_page)
    cap_note = None
    if expected_runs is not None:
        cap = max(expected_runs)
        capped = {p: [c for c in v if c[0] <= cap]
                  for p, v in per_page.items()}
        dropped = sum(len(per_page[p]) - len(capped[p]) for p in per_page)
        cap_note = {"cap": cap, "dropped_above_cap": dropped}
    runs, pool_err = [], None
    try:
        runs = lib._dp_runs(capped, lib.ms_dp_chain, "MS",
                            expected_runs=expected_runs)
    except lib.TrimError as e:
        pool_err = str(e)
    pool = {p: [lib._q_of(c) for c in v] for p, v in capped.items()
            if v}
    anat = {}
    for p, cands in per_page.items():
        for c in cands[:30]:
            anat.setdefault(p, []).append(
                {"q": c[0], "y0": round(c[1], 1), "x0": round(c[3], 1)
                 if len(c) > 3 else None})
    d.close()
    return {"pages": n_pages, "fallback_anchor": fallback_anchor,
            "n_candidates_raw": n_cand_raw, "cap": cap_note,
            "dp_runs": runs_brief(runs), "dp_error": pool_err,
            "pool_after": pool, "candidates": anat}


def main():
    queue = json.load(open("/home/z/my-project/waveJ_stage/queue73_resolved.json"))
    cls = sys.argv[1] if len(sys.argv) > 1 else "run-max"
    recs = [r for r in queue if r["cls"] == cls]
    out = {}
    for r in recs:
        sides = [t for t in ("qp", "ms") if f"{t}.pdf" in r["files"]]
        rec = {"sides": sides}
        if "qp" in sides:
            try:
                rec["qp"] = dump_qp(f"{REPO}/{r['full']}/qp.pdf")
            except Exception as e:  # noqa: BLE001
                rec["qp"] = {"error": f"{type(e).__name__}: {e}"}
        if "ms" in sides:
            try:
                # expected MS structure per render_session: QP footer structure
                # when numbered, else the QP's own validated DP run maxima
                exp = None
                if "qp" in sides:
                    qd = lib.fitz.open(f"{REPO}/{r['full']}/qp.pdf")
                    exp = lib.qp_footer_structure(qd)
                    qd.close()
                    if exp is None:
                        qruns = rec["qp"].get("dp_runs") or []
                        exp = [x["max"] for x in qruns if x.get("max")]
            except Exception as e:  # noqa: BLE001
                exp = None
            try:
                rec["ms"] = dump_ms(f"{REPO}/{r['full']}/ms.pdf", exp)
                rec["ms_expected"] = exp
            except Exception as e:  # noqa: BLE001
                rec["ms"] = {"error": f"{type(e).__name__}: {e}"}
        out[r["dir"]] = rec
        qp = rec.get("qp") or {}
        ms = rec.get("ms") or {}
        print(f"dumped {r['dir']} "
              f"qp_exp={qp.get('expected_runs')} qp_runs={qp.get('dp_runs')} "
              f"qp_err={str(qp.get('dp_error'))[:60]} | "
              f"ms_exp={rec.get('ms_expected')} "
              f"ms_runs={ms.get('dp_runs')} ms_err={str(ms.get('dp_error'))[:60]} "
              f"cap={ms.get('cap')}",
              flush=True)
    tag = cls.replace("/", "_")
    json.dump(out, open(f"/home/z/my-project/waveJ_stage/forensics_{tag}.json",
                        "w"), indent=1)


if __name__ == "__main__":
    main()
