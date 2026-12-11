#!/usr/bin/env python3
"""task46_43_wn_worker.py — Wave N re-gate worker: one dir x one route
render (fresh interpreter). Zero repo mutation; stage trees under
wave_n_stage/renders/.

Usage: task46_43_wn_worker.py <dirkey> <route_name>
Prints a single JSON line with the result summary.
dirkey = <subject>/<family>/<series>/<paper> relative to international-a-level
"""
import json
import os
import sys
import time

STAGE = "/home/z/my-project/wave_n_stage"

ROUTES = {
    # the frozen standard route (the 2026-10-31 redo route, lane11 probe
    # lineage) — re-gate of record at the HEAD lib
    "frozen_text": dict(ref_check="text", body_extent_mode="widest-family",
                        qp_text_source="pdf", qp_scan="off",
                        qp_marker_mode="task44"),
    # the scanned-QP closure route (Task-46 scan route: raster frame
    # synthesis + tesseract text, ratified covers — WMA12-01 precedent)
    "ocr_raster": dict(ref_check="ratified", body_extent_mode="widest-family",
                       qp_text_source="ocr", qp_scan="raster",
                       qp_marker_mode="task44"),
    # OCR text source without raster frame synthesis (broken-CMap-style
    # fallback if a scanned dir turns out to carry vector frames)
    "ocr_vector": dict(ref_check="ratified", body_extent_mode="widest-family",
                       qp_text_source="ocr", qp_scan="off",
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


def work(dirkey, route_name):
    sys.path.insert(0, f"{STAGE}/lib")
    import pp_2121_trim_lib as L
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
            rk = r.get("render_kind")
            kinds[rk] = kinds.get(rk, 0) + 1
            for qe in r.get("questions", []):
                if qe.get("marks") is not None:
                    marks.setdefault(str(qe["q"]), qe["marks"])
        return {"ok": True, "secs": round(time.time() - t0, 1),
                "n_rows": len(rows), "pngs": count_pngs(out),
                "kinds": kinds,
                "marks_sum": sum(marks.values()),
                "n_marked_q": len(marks),
                "out_dir": out}
    except L.TrimError as e:
        return {"ok": False, "secs": round(time.time() - t0, 1),
                "error_type": "TrimError", "error": str(e)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "secs": round(time.time() - t0, 1),
                "error_type": type(e).__name__, "error": f"{e}"}


if __name__ == "__main__":
    print(json.dumps(work(sys.argv[1], sys.argv[2])))
