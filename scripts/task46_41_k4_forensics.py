#!/usr/bin/env python3
"""task46_41_k4_forensics.py — Wave M (K4) forensics tool of record.

Reproduces the addendum-41 evidence on the two 2012-06/4HB0 QPs (stage
paths outside the repo, the recycle-reusable Wave-L convention):

  1. raw text layer vs 400dpi OCR (the lib's ocr_doc_text) — per-page
     bare-digit tables in the label band x0<170 + cover heads (the
     CID-garbling demonstration: RAW '9'x4 @x85.7 on p8 are truly
     '1'-'4' @x106.7-107.3; RAW '5' @42.4 p15 is truly '7' @43.0)
  2. the TRUE label column: OCR words x0<60 -> 1..12 / 1..6 at x 42.4-43.7
     (frame.x0+7.5..+8.8), ink 0.42-0.64 (>= OCR_BOLD_INK -> OCR-Bold),
     OCR size 10.9-11.4 (inside 10.5-12.6) — every default task44 gate
     admits, zero new instrumentation
  3. numbered footer marks per question (FOOTER_RE over OCR lines) —
     the G10 reconciliation side vs the MS 'Total N marks' text layer

Usage: task46_41_k4_forensics.py [--stage DIR]
Writes forensics.json + a stdout report. PDFs are read from the stage
copy (pdfs/4HB0-0{1,2}_{qp,ms}.pdf) — no repo materialization needed.
"""
import json
import os
import sys

STAGE = "/home/z/my-project/wave_m_k4"
if "--stage" in sys.argv:
    STAGE = sys.argv[sys.argv.index("--stage") + 1]
sys.path.insert(0, STAGE)

OUT = f"{STAGE}/probe/forensics.json"
DIRS = ["4HB0-01", "4HB0-02"]


def main():
    import fitz
    import pp_2121_trim_lib as L
    import re

    rep = {}
    for code in DIRS:
        qp = fitz.open(f"{STAGE}/pdfs/{code}_qp.pdf")
        fr0 = None
        for pno in range(len(qp)):
            try:
                fr0 = L.qp_frame_rect(L.page_view(qp[pno]))[0]
                break
            except L.TrimError:
                continue
        om = L.ocr_doc_text(qp)
        entry = {"n_pages": len(qp),
                 "frame_first_content_page":
                     [round(v, 1) for v in fr0] if fr0 else None,
                 "ocr_labels": {}, "raw_band_p8": None, "ocr_band_p8": None,
                 "qp_footer_marks": {}}
        for pno in range(len(qp)):
            ws = [w for w in om.get(pno, {}).get("words", []) if w[0] < 60]
            if ws:
                entry["ocr_labels"][pno + 1] = [
                    [round(w[0], 1), round(w[1], 1), w[4], round(w[5], 2)]
                    for w in ws]
        # the garbling demonstration page (p8 of 4HB0-01)
        pv = L.page_view(qp[7])
        raw = [(round(w[0], 1), round(w[1], 1), w[4])
               for w in L.words_of(pv)
               if w[4].strip().rstrip(".:").isdigit() and w[0] < 170]
        oc = [(round(w[0], 1), round(w[1], 1), w[4])
              for w in om[7]["words"]
              if w[4].strip().rstrip(".:").isdigit() and w[0] < 170]
        entry["raw_band_p8"] = raw
        entry["ocr_band_p8"] = oc
        # numbered footer marks under OCR
        L.attach_ocr_text(qp, om)
        for p in range(len(qp)):
            for (y0, q, m) in L.qp_footer_events(L.page_view(qp[p])):
                if q is not None:
                    entry["qp_footer_marks"][str(q)] = m
        L.detach_ocr_text(qp)
        qp.close()
        # MS totals from the clean text layer
        ms = fitz.open(f"{STAGE}/pdfs/{code}_ms.pdf")
        txt = "\n".join(ms[i].get_text("text") for i in range(len(ms)))
        ms.close()
        entry["ms_total_marks"] = [int(t) for t in
                                   re.findall(r"Total (\d+) marks", txt)]
        rep[code] = entry

    for code, e in rep.items():
        print(f"=== {code}: {e['n_pages']} pages, frame {e["frame_first_content_page"]}")
        for p, ws in sorted(e["ocr_labels"].items(), key=lambda kv: int(kv[0])):
            print(f"  OCR gutter p{p}: {ws}")
        print(f"  p8 RAW digits: {e['raw_band_p8']}")
        print(f"  p8 OCR digits: {e['ocr_band_p8']}")
        qp_marks = {int(k): v for k, v in e["qp_footer_marks"].items()}
        print(f"  QP footer marks: {qp_marks} sum={sum(qp_marks.values())}")
        print(f"  MS totals:       {e['ms_total_marks']} "
              f"sum={sum(e['ms_total_marks'])}")
        exact = ([v for _, v in sorted(qp_marks.items())]
                 == e["ms_total_marks"])
        print(f"  G10 per-question EXACT: {exact}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rep, open(OUT, "w"), indent=1)
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
