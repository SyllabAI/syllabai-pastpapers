#!/usr/bin/env python3
"""task46_43_wn_forensics2.py — Wave N probe, step 4: second forensics pass.

A) MS-side identity check for the two old-spec-misfile dirs (wbi16/wph14
   2019-06) + whole-PDF old-spec corroboration.
B) OCR cover corroboration for the three scanned-QP dirs (wbi14 2026-06,
   wph15/wph16 2019-06): tesseract the QP cover, read the printed
   reference + paper title.
C) OCR-attached marker/footer dumps for wbi14 2026-06 + wph16 2019-06
   (the two ocr_raster refusals).
D) Full-page candidate dumps for the three text-layer marker refusals
   (wbi15 2026-06 WBI15-01A, wph15 2021-01, wph12 2022-01 MS).
"""
import json
import sys

sys.path.insert(0, "/home/z/my-project/wave_n_stage/lib")
import fitz  # noqa: E402
import pp_2121_trim_lib as L  # noqa: E402

STAGE = "/home/z/my-project/wave_n_stage"


def slug(d):
    return d.replace("/", "_")


def head(txt, n=200):
    return " ".join(txt.split())[:n]


def main():
    rep = {}
    # A) misfile dirs: MS cover text + QP deeper identity
    for d, code in (("biology/wbi16/past-papers/2019-06/WBI16-01", "WBI16-01"),
                    ("physics/wph14/past-papers/2019-06/WPH14-01",
                     "WPH14-01")):
        s = slug(d)
        e = {}
        mdoc = fitz.open(f"{STAGE}/pdfs/{s}_ms.pdf")
        e["ms_pages"] = len(mdoc)
        e["ms_cover"] = head(mdoc[0].get_text("text"))
        mdoc.close()
        qdoc = fitz.open(f"{STAGE}/pdfs/{s}_qp.pdf")
        e["qp_pages"] = len(qdoc)
        e["qp_p1_full_head"] = head(qdoc[0].get_text("text"), 420)
        # subject/title line
        t1 = qdoc[0].get_text("text")
        for kw in ("Biology", "Physics", "Chemistry", "Unit", "Paper"):
            i = t1.find(kw)
            if i >= 0:
                e[f"qp_p1_{kw}"] = head(t1[max(0, i - 40):i + 90], 130)
                break
        qdoc.close()
        rep[f"misfile:{code}"] = e
        print(f"=== misfile {code}: qp_pages={e['qp_pages']} ms_pages={e['ms_pages']}")
        print(f"    ms_cover: {e['ms_cover'][:170]!r}")
        print(f"    qp_p1: {e['qp_p1_full_head'][:230]!r}")

    # B+C) scanned dirs: OCR cover + OCR-attached marker/footer dump
    for d, code in (("biology/wbi14/past-papers/2026-06/WBI14-01",
                     "WBI14-01"),
                    ("physics/wph15/past-papers/2019-06/WPH15-01",
                     "WPH15-01"),
                    ("physics/wph16/past-papers/2019-06/WPH16-01",
                     "WPH16-01")):
        s = slug(d)
        e = {}
        doc = fitz.open(f"{STAGE}/pdfs/{s}_qp.pdf")
        ocr = L.ocr_doc_text(doc)
        e["ocr_pages"] = {p + 1: head(" | ".join(t for _, t in
                          ocr[p]["lines"]), 300)
                          for p in sorted(ocr)[:2]}
        L.attach_ocr_text(doc, ocr)
        marks, footers = {}, {}
        for i in range(len(doc)):
            pv = L.page_view(doc[i])
            c = L.qp_markers(pv, scan_mode=True, mode="task44")
            if c:
                marks[i + 1] = [f"{x['n']}@x{round(x['bbox'][0])}"
                                if isinstance(x, dict) else str(x) for x in c]
            ev = L.qp_footer_events(pv)
            if ev:
                footers[i + 1] = ev
        e["marker_cands"] = marks
        e["footer_events"] = {k: str(v)[:120] for k, v in footers.items()}
        try:
            e["footer_structure"] = str(L.qp_footer_structure(doc))
        except Exception as ex:  # noqa: BLE001
            e["footer_structure"] = f"ERR {type(ex).__name__}: {ex}"
        doc.close()
        rep[f"scanned:{code}"] = e
        print(f"=== scanned {code}")
        for p, t in e["ocr_pages"].items():
            print(f"    OCR p{p}: {t[:190]!r}")
        print(f"    marker pages: {sorted(marks)}")
        flat = {p: v[:6] for p, v in sorted(marks.items())}
        print(f"    cands: {json.dumps(flat)[:500]}")
        print(f"    footer_structure: {e['footer_structure'][:160]}")

    # D) full candidate dumps for the text-layer marker refusals
    for d, code, side in (("biology/wbi15/past-papers/2026-06/WBI15-01A",
                           "WBI15-01A", "qp"),
                          ("physics/wph15/past-papers/2021-01/WPH15-01",
                           "WPH15-01", "qp"),
                          ("physics/wph12/past-papers/2022-01/WPH12-01",
                           "WPH12-01", "ms")):
        s = slug(d)
        e = {}
        doc = fitz.open(f"{STAGE}/pdfs/{s}_{side}.pdf")
        per = {}
        for i in range(len(doc)):
            pv = L.page_view(doc[i])
            if side == "qp":
                c = L.qp_markers(pv, scan_mode=False, mode="task44")
                labels = [f"{x['n']}@x{round(x['bbox'][0])},y{round(x['bbox'][1])}"
                          if isinstance(x, dict) else str(x) for x in c]
            else:
                c = L.ms_markers(pv)
                labels = [f"{x['label']}@x{round(x['bbox'][0])},y{round(x['bbox'][1])}"
                          if isinstance(x, dict) else str(x) for x in c]
            if labels:
                per[i + 1] = labels
        e["cands_by_page"] = per
        doc.close()
        rep[f"markerclass:{side}:{code}"] = e
        print(f"=== markerclass {side} {code}")
        for p in sorted(per):
            print(f"    p{p}: {per[p]}")
    json.dump(rep, open(f"{STAGE}/forensics2.json", "w"), indent=1,
              default=str)
    print("-> forensics2.json")


if __name__ == "__main__":
    main()
