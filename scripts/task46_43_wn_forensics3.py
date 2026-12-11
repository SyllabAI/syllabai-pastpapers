#!/usr/bin/env python3
"""task46_43_wn_forensics3.py — Wave N probe, step 5: per-dir deep
forensics, ONE dir per process (isolation: _OCR_TEXT is keyed by
page.xref, so any OCR-attach in-process would contaminate later docs).

Usage: task46_43_wn_forensics3.py <class> <dirkey>
Classes: q3miss (wph15 2021-01), ms910 (wph12 2022-01),
         ocrq1 (wbi14 2026-06 | wph16 2019-06), dprun (wbi15 2026-01A)
"""
import json
import sys

sys.path.insert(0, "/home/z/my-project/wave_n_stage/lib")
import fitz  # noqa: E402
import pp_2121_trim_lib as L  # noqa: E402

STAGE = "/home/z/my-project/wave_n_stage"


def slug(d):
    return d.replace("/", "_")


def qp_words_around(page, x_lo, x_hi, y_lo=0, y_hi=1e9):
    ws = [w for w in page.get_text("words")
          if x_lo <= w[0] <= x_hi and y_lo <= w[1] <= y_hi]
    return [(round(w[0], 1), round(w[1], 1), w[4]) for w in ws[:40]]


def main():
    cls, d = sys.argv[1], sys.argv[2]
    s = slug(d)
    out = {"class": cls, "dir": d}

    if cls == "q3miss":
        doc = fitz.open(f"{STAGE}/pdfs/{s}_qp.pdf")
        p3 = doc[2]
        out["p3_left_col_words"] = qp_words_around(p3, 140, 260, 0, 200)
        out["p3_all_line1_words"] = [
            (round(w[0], 1), round(w[1], 1), w[4]) for w in p3.get_text("words")
            if w[1] < 120][:30]
        # the actual spans with fonts near the q3 position
        spans = L.spans_of(p3)
        out["p3_spans_top"] = [(sp["text"], round(sp["bbox"][0], 1),
                                round(sp["bbox"][1], 1), sp["font"],
                                round(sp["size"], 1)) for sp in spans
                               if sp["bbox"][1] < 130][:24]
        doc.close()

    elif cls == "ms910":
        doc = fitz.open(f"{STAGE}/pdfs/{s}_ms.pdf")
        out["ms_pages"] = len(doc)
        for pno in (3, 4):  # 0-based pages 4,5
            page = doc[pno]
            out[f"p{pno+1}_size"] = [round(page.rect.width),
                                     round(page.rect.height)]
            ws = page.get_text("words")
            left = sorted([w for w in ws if w[0] < 130],
                          key=lambda w: (w[1], w[0]))
            out[f"p{pno+1}_left_col"] = [(round(w[0], 1), round(w[1], 1),
                                          w[4]) for w in left[:40]]
            marks = L.ms_markers(L.page_view(page))
            out[f"p{pno+1}_markers"] = [
                (m.get("label"), round(m["bbox"][0], 1),
                 round(m["bbox"][1], 1)) if isinstance(m, dict) else str(m)
                for m in marks]
        doc.close()

    elif cls == "ocrq1":
        doc = fitz.open(f"{STAGE}/pdfs/{s}_qp.pdf")
        ocr = L.ocr_doc_text(doc)
        # q1 lives on the first content pages: dump OCR lines + bold words
        for pno in range(1, 6):
            if pno not in ocr:
                continue
            t = ocr[pno]
            out[f"p{pno+1}_lines_head"] = [t2 for _, t2 in t["lines"]][:8]
            bold = [(round(w[0], 1), round(w[1], 1), w[4], round(w[5], 2))
                    for w in t["words"] if w[5] > 0.55 and w[0] < 120]
            out[f"p{pno+1}_bold_left"] = bold[:15]
        L.attach_ocr_text(doc, ocr)
        fe = {}
        for i in range(len(doc)):
            ev = L.qp_footer_events(L.page_view(doc[i]))
            if ev:
                fe[i + 1] = ev
        out["footer_events"] = {k: str(v)[:130] for k, v in fe.items()}
        try:
            out["footer_structure"] = str(L.qp_footer_structure(doc))
        except Exception as e:  # noqa: BLE001
            out["footer_structure"] = f"ERR {e}"
        doc.close()

    elif cls == "dprun":
        doc = fitz.open(f"{STAGE}/pdfs/{s}_qp.pdf")
        per = {}
        for i in range(len(doc)):
            c = L.qp_markers(L.page_view(doc[i]), scan_mode=False,
                             mode="task44")
            if c:
                per[i + 1] = c
        out["cand_pages"] = {k: len(v) for k, v in per.items()}
        try:
            chain = L.qp_dp_chain([c for v in per.values() for c in v])
            out["dp_chain_result"] = str(chain)[:400]
        except Exception as e:  # noqa: BLE001
            out["dp_chain_result"] = f"ERR {type(e).__name__}: {e}"
        # try a run decomposition manually on the deduped per-page first
        # gutter candidates (tuple form (n, x0, x1, y0, y1, font), x0 < 70)
        gutter = {k: [c for c in v if c[1] < 70] for k, v in
                  per.items()}
        out["gutter_pages"] = {k: [c[0] for c in v] for k, v in
                               gutter.items() if v}
        try:
            chain2 = L.qp_dp_chain([c for v in gutter.values() for c in v])
            out["dp_chain_gutter_only"] = str(chain2)[:400]
        except Exception as e:  # noqa: BLE001
            out["dp_chain_gutter_only"] = f"ERR {type(e).__name__}: {e}"
        doc.close()

    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(f"{STAGE}/forensics3_{cls}_{s}.json", "w"),
              indent=1, default=str)


if __name__ == "__main__":
    main()
