#!/usr/bin/env python3
"""task46_43_wn_forensics.py — Wave N probe, step 3: per-dir forensics for
the 8 still-refusing dirs. Read-only; dumps raw page text, marker
candidates, DP chains, footer events and the expected-run structure for
each refusal class, into wave_n_stage/forensics.json + a printed digest.
"""
import json
import sys

sys.path.insert(0, "/home/z/my-project/wave_n_stage/lib")
import fitz  # noqa: E402
import pp_2121_trim_lib as L  # noqa: E402

STAGE = "/home/z/my-project/wave_n_stage"
IAL = "past-papers/pearson-edexcel/international-a-level"
REFUSALS = [
    ("biology/wbi14/past-papers/2026-06/WBI14-01", "ocr_raster"),
    ("biology/wbi16/past-papers/2019-06/WBI16-01", "frozen_text"),
    ("physics/wph14/past-papers/2019-06/WPH14-01", "frozen_text"),
    ("physics/wph15/past-papers/2019-06/WPH15-01", "frozen_text"),
    ("biology/wbi15/past-papers/2026-06/WBI15-01A", "frozen_text"),
    ("physics/wph15/past-papers/2021-01/WPH15-01", "frozen_text"),
    ("physics/wph12/past-papers/2022-01/WPH12-01", "frozen_text"),
    ("physics/wph16/past-papers/2019-06/WPH16-01", "ocr_raster"),
]


def slug(d):
    return d.replace("/", "_")


def page_profile(page):
    txt = page.get_text("text")
    imgs = page.get_images(full=True)
    nvec = len(page.get_drawings())
    return {"n_chars": len(txt.strip()), "n_images": len(imgs),
            "n_vector": nvec, "text_head": txt.strip()[:260]}


def qp_dump(path, scan_mode=False):
    d = fitz.open(path)
    out = {"n_pages": len(d), "pages": {}}
    for i in range(min(3, len(d))):
        out["pages"][i + 1] = page_profile(d[i])
    # marker candidates per page (first 6 pages + last 2)
    marks = {}
    for i in range(len(d)):
        pv = L.page_view(d[i])
        cands = L.qp_markers(pv, scan_mode=scan_mode, mode="task44")
        if cands:
            marks[i + 1] = [f"{c.get('n')}:({round(c['bbox'][0])},"
                            f"{round(c['bbox'][1])})" if isinstance(c, dict)
                            else str(c) for c in cands]
    out["qp_marker_cands_by_page"] = marks
    try:
        fe = {}
        for i in range(len(d)):
            pv = L.page_view(d[i])
            ev = L.qp_footer_events(pv)
            if ev:
                fe[i + 1] = ev
        out["qp_footer_events"] = fe
        out["qp_footer_structure"] = L.qp_footer_structure(d)
    except Exception as e:  # noqa: BLE001
        out["qp_footer_events_err"] = f"{type(e).__name__}: {e}"
    try:
        out["qp_dp_chain"] = L.qp_dp_chain(
            [c for pgs in out["qp_marker_cands_by_page"].values()
             for c in pgs]) if out["qp_marker_cands_by_page"] else None
    except Exception as e:  # noqa: BLE001
        out["qp_dp_chain_err"] = f"{type(e).__name__}: {e}"
    d.close()
    return out


def ms_dump(path):
    d = fitz.open(path)
    out = {"n_pages": len(d), "pages": {}}
    marks = {}
    for i in range(len(d)):
        pv = L.page_view(d[i])
        cands = L.ms_markers(pv)
        if cands:
            marks[i + 1] = [str(c.get("label")) if isinstance(c, dict)
                            else str(c) for c in cands]
    out["ms_marker_labels_by_page"] = marks
    d.close()
    return out


def main():
    rep = {}
    for d, route in REFUSALS:
        s = slug(d)
        entry = {"route": route}
        entry["qp"] = qp_dump(f"{STAGE}/pdfs/{s}_qp.pdf",
                              scan_mode=(route == "ocr_raster"))
        if d in ("physics/wph12/past-papers/2022-01/WPH12-01",):
            entry["ms"] = ms_dump(f"{STAGE}/pdfs/{s}_ms.pdf")
        rep[d] = entry
        print(f"=== {d} [{route}]")
        for p, prof in entry["qp"]["pages"].items():
            print(f"  p{p}: chars={prof['n_chars']} imgs={prof['n_images']}"
                  f" vec={prof['n_vector']} :: {prof['text_head'][:110]!r}")
        print(f"  marker pages: {sorted(entry['qp']['qp_marker_cands_by_page'])}")
        print(f"  footer structure: {str(entry['qp'].get('qp_footer_structure'))[:220]}")
        if "ms" in entry:
            print(f"  ms label pages: {sorted(entry['ms']['ms_marker_labels_by_page'])}")
            print(f"  ms labels p1-3: {[entry['ms']['ms_marker_labels_by_page'].get(i) for i in (1,2,3)]}")
    json.dump(rep, open(f"{STAGE}/forensics.json", "w"), indent=1,
              default=str)
    print("-> forensics.json")


if __name__ == "__main__":
    main()
