#!/usr/bin/env python3
"""task46_41_k4_worker.py — one dir x one route render (fresh interpreter).
Usage: task46_41_k4_worker.py <dirkey> <route_name>
Prints a single JSON line with the result summary.
"""
import json
import os
import sys
import time

ROOT = "/home/z/my-project/wave_m_k4"
sys.path.insert(0, ROOT)

PDFS = {
    "2012-06/4HB0-01": f"{ROOT}/pdfs/4HB0-01",
    "2012-06/4HB0-02": f"{ROOT}/pdfs/4HB0-02",
}
ROUTES = {
    "frozen_text": dict(ref_check="ratified", qp_text_source="pdf",
                        body_extent_mode="modal"),
    "ocr_default": dict(ref_check="ratified", qp_text_source="ocr",
                        body_extent_mode="modal"),
    "ocr_widest": dict(ref_check="ratified", qp_text_source="ocr",
                       body_extent_mode="widest"),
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
    import pp_2121_trim_lib as L
    import yaml
    d = PDFS[dirkey]
    manifest = yaml.safe_load(open(f"{d}_manifest.yaml"))
    kw = dict(ROUTES[route_name])
    out = f"{ROOT}/probe/renders/{route_name}_{dirkey.replace('/', '_')}"
    t0 = time.time()
    try:
        rows = L.render_session(
            qp_path=f"{d}_qp.pdf", ms_path=f"{d}_ms.pdf",
            manifest=manifest,
            session="2012-06", paper_code=dirkey.split("/")[1],
            repo_dir=("past-papers/pearson-edexcel/international-gcse/"
                      "human-biology/4hb0/past-papers/2012-06/"
                      + dirkey.split("/")[1]),
            head_sha="PROBE", out_dir=out, sides=("qp", "ms"), **kw)
        kinds = {}
        for r in rows:
            kinds[r.get("render_kind")] = kinds.get(r.get("render_kind"),
                                                    0) + 1
        return {"ok": True, "secs": round(time.time() - t0, 1),
                "n_rows": len(rows), "pngs": count_pngs(out),
                "kinds": kinds}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "secs": round(time.time() - t0, 1),
                "error": f"{type(e).__name__}: {e}"}


if __name__ == "__main__":
    print(json.dumps(work(sys.argv[1], sys.argv[2])))
