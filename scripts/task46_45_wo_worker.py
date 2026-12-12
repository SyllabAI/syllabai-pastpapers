#!/usr/bin/env python3
"""task46_45_wo_worker.py — Wave O route worker: one dir x one route
render (fresh interpreter). Zero repo mutation; stage trees under
wave_o_stage/renders/.

Usage: task46_45_wo_worker.py <dirkey> <route_name>
Prints a single JSON line with the result summary.
dirkey = <subject>/<family>/<series>/<paper> relative to international-a-level

Routes (Wave O probe of record, base b7c152eb / addendum-44 tip):
  frozen_text    — the frozen standard route (the addendum-43 re-gate
                   route; refusal reproduction of record)
  boldwaive      — frozen + qp_marker_mode='boldwaive' (the ratified
                   Wave-K Regular-gutter-digit mode; wph15-2021-01
                   candidate closure with zero lib change)
  booklet        — frozen + qp_marker_mode='booklet' (the ratified Wave-K
                   section-restart mode; wbi15-2026-01A candidate closure
                   with zero lib change)
  ms_legacy24    — frozen + ms_marker_mode='legacy24' (existing mode
                   evidence: does the low-side widening close wph12-2022-01?)
  ms_headerrow   — frozen + ms_marker_mode='headerrow' (existing mode
                   evidence for wph12-2022-01)
  ocr_raster     — the scanned-QP route (addendum-43 matrix route of
                   record; wbi14-2026-06 refusal reproduction)
"""
import json
import os
import sys
import time

STAGE = "/home/z/my-project/wave_o_stage"

ROUTES = {
    "frozen_text": dict(ref_check="text", body_extent_mode="widest-family",
                        qp_text_source="pdf", qp_scan="off",
                        qp_marker_mode="task44"),
    "boldwaive": dict(ref_check="text", body_extent_mode="widest-family",
                      qp_text_source="pdf", qp_scan="off",
                      qp_marker_mode="boldwaive"),
    "booklet": dict(ref_check="text", body_extent_mode="widest-family",
                    qp_text_source="pdf", qp_scan="off",
                    qp_marker_mode="booklet"),
    "ms_legacy24": dict(ref_check="text", body_extent_mode="widest-family",
                        qp_text_source="pdf", qp_scan="off",
                        qp_marker_mode="task44", ms_marker_mode="legacy24"),
    "ms_headerrow": dict(ref_check="text", body_extent_mode="widest-family",
                         qp_text_source="pdf", qp_scan="off",
                         qp_marker_mode="task44", ms_marker_mode="headerrow"),
    "ocr_raster": dict(ref_check="ratified", body_extent_mode="widest-family",
                       qp_text_source="ocr", qp_scan="raster",
                       qp_marker_mode="task44"),
}


def count_pngs(out):
    n = 0
    img = os.path.join(out, "images")
    if not os.path.isdir(img):
        return 0
    for t in ("qp", "ms"):
        sub = os.path.join(img, t)
        if os.path.isdir(sub):
            n += len([f for f in os.listdir(sub) if f.endswith(".png")])
    return n


def work(dirkey, route_name, lib_dir=None):
    lib_dir = lib_dir or os.environ.get(
        "WO_LIB_DIR") or f"{STAGE}/lib"
    sys.path.insert(0, lib_dir)
    import pp_2121_trim_lib as L
    assert os.path.abspath(L.__file__).startswith(
        os.path.abspath(lib_dir)), f"imported stale lib copy: {L.__file__}"
    import yaml
    IAL = "past-papers/pearson-edexcel/international-a-level"
    slug = dirkey.replace(f"{IAL}/", "").replace("/", "_")
    code = dirkey.rsplit("/", 1)[1]
    kw = dict(ROUTES[route_name])
    out = f"{STAGE}/renders/{route_name}_{dirkey.replace('/', '_')}"
    t0 = time.time()
    try:
        manifest = yaml.safe_load(
            open(f"{STAGE}/pdfs/{slug}_manifest.yaml"))
        rows = L.render_session(
            qp_path=f"{STAGE}/pdfs/{slug}_qp.pdf",
            ms_path=f"{STAGE}/pdfs/{slug}_ms.pdf",
            manifest=manifest,
            session=dirkey.split("/")[-2],
            paper_code=code,
            repo_dir=("past-papers/pearson-edexcel/international-a-level/"
                      + dirkey),
            head_sha="PROBE", out_dir=out, sides=("qp", "ms"), **kw)
        kinds, marks = {}, {}
        for r in rows:
            rk = r["render"]["render_kind"]
            kinds[rk] = kinds.get(rk, 0) + 1
            for qe in r["render"]["questions"]:
                if qe.get("marks") is not None:
                    marks.setdefault(str(qe["q"]), qe["marks"])
        chains = {}
        for tag in ("qp", "ms"):
            qs = sorted({qe["q"] for r in rows if r["kind"] == tag
                         for qe in r["render"]["questions"] if not qe["cont"]})
            chains[tag] = {"min": qs[0] if qs else None,
                           "max": qs[-1] if qs else None, "n": len(qs)}
        return {"ok": True, "secs": round(time.time() - t0, 1),
                "n_rows": len(rows), "pngs": count_pngs(out),
                "kinds": kinds, "chains": chains,
                "marks_sum": sum(marks.values()),
                "marks_per_q": {k: marks[k] for k in sorted(marks)},
                "n_marked_q": len(marks),
                "out_dir": out}
    except L.TrimError as e:
        return {"ok": False, "secs": round(time.time() - t0, 1),
                "error_type": "TrimError", "error": str(e)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "secs": round(time.time() - t0, 1),
                "error_type": type(e).__name__, "error": f"{e}"}


if __name__ == "__main__":
    print(json.dumps(work(sys.argv[1], sys.argv[2],
                          sys.argv[3] if len(sys.argv) > 3 else None)))
