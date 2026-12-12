#!/usr/bin/env python3
"""task46_45_wo_forensics.py — Wave O probe, step 3: deep forensics for
the two classes the route matrix could NOT close zero-lib, ONE dir per
process (isolation: _OCR_TEXT is keyed by page.xref).

Usage: task46_45_wo_forensics.py <class>
Classes:
  dprun2 — wbi15 2026-06 WBI15-01A: booklet-zone candidate census (which
           duplicates enter the widened zone / frameless fallback window),
           frame presence per page, greedy run decomposition trace, and
           the MS-side marker/DP state under expected [8,8].
  ocrq1  — wbi14 2026-06 WBI14-01: OCR q1 word census on the first
           content pages across psm {6,4,11,12,3} x dpi {400,600} (the
           local per-page OCR replica of ocr_doc_text), QP_MARKER_RE
           fullmatch analysis, the `1)` word geometry + ink fraction,
           and frame presence (vector vs raster-synthesized).
"""
import io
import csv
import json
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, "/home/z/my-project/wave_o_stage/lib")
import fitz  # noqa: E402
import pp_2121_trim_lib as L  # noqa: E402

STAGE = "/home/z/my-project/wave_o_stage"

WBI15A_QP = f"{STAGE}/pdfs/biology_wbi15_past-papers_2026-06_WBI15-01A_qp.pdf"
WBI15A_MS = f"{STAGE}/pdfs/biology_wbi15_past-papers_2026-06_WBI15-01A_ms.pdf"
WBI14_QP = f"{STAGE}/pdfs/biology_wbi14_past-papers_2026-06_WBI14-01_qp.pdf"


def ocr_page(page, dpi=400, psm="6"):
    """Single-page replica of L.ocr_doc_text's per-page logic (no global
    state; words + lines in PDF-pt coords with ink fractions)."""
    z = dpi / 72.0
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    import numpy as np
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height,
                                                             pix.width)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(pix.tobytes("png"))
        tmp = f.name
    try:
        r = subprocess.run(["tesseract", tmp, "stdout", "--psm", psm,
                            "tsv"], capture_output=True, text=True,
                           timeout=180)
    finally:
        os.unlink(tmp)
    words = []
    for row in csv.reader(io.StringIO(r.stdout), delimiter="\t"):
        if len(row) >= 12 and row[0] == "5" and row[11].strip():
            x0, y0 = int(row[6]) / z, int(row[7]) / z
            x1, y1 = x0 + int(row[8]) / z, y0 + int(row[9]) / z
            c0, r0 = max(0, int(x0 * z)), max(0, int(y0 * z))
            c1 = min(arr.shape[1], int(math.ceil(x1 * z)))
            r1 = min(arr.shape[0], int(math.ceil(y1 * z)))
            sub = arr[r0:r1, c0:c1]
            ink = float((sub < 128).mean()) if sub.size else 0.0
            words.append([round(x0, 1), round(y0, 1), round(x1, 1),
                          round(y1, 1), row[11], round(ink, 2)])
    return words


def main():
    cls = sys.argv[1]
    out = {"class": cls}

    if cls == "dprun2":
        doc = fitz.open(WBI15A_QP)
        per44, perbk, frames = {}, {}, {}
        for i in range(len(doc)):
            pv = L.page_view(doc[i])
            try:
                fr, _fw = L.qp_frame_rect(pv)
                frames[i + 1] = round(fr.x0, 1)
            except L.TrimError:
                frames[i + 1] = None
            c44 = L.qp_markers(pv, scan_mode=False, mode="task44")
            cb = L.qp_markers(pv, scan_mode=False, mode="booklet")
            if c44:
                per44[i + 1] = [(c[0], round(c[3], 1), c[5]) for c in c44]
            if cb:
                perbk[i + 1] = [(c[0], round(c[3], 1), c[5]) for c in cb]
        out["pages"] = len(doc)
        out["frame_x0_by_page"] = frames
        out["task44_cand_pages"] = per44
        out["booklet_cand_pages"] = perbk
        # greedy booklet decomposition trace on the booklet-zone candidates
        _doc = []
        for _p in sorted(perbk):
            for _t in perbk[_p]:
                pass
        # re-derive with full tuples for the trace
        full = {}
        for i in range(len(doc)):
            pv = L.page_view(doc[i])
            cb = L.qp_markers(pv, scan_mode=False, mode="booklet")
            if cb:
                full[i + 1] = cb
        _doc = []
        for _p in sorted(full):
            for _c in sorted(full[_p], key=lambda z: z[1]):
                _doc.append((_p, _c[1], _c[2], _c[0], _c[3], _c[4]))
        _runs_c, _cur = [], []
        for _c in _doc:
            if _cur and _c[3] == 1:
                _runs_c.append(_cur)
                _cur = []
            _cur.append(_c)
        if _cur:
            _runs_c.append(_cur)
        out["greedy_runs_qs"] = [[c[3] for c in r] for r in _runs_c]
        out["greedy_runs_meta"] = [
            [{"p": c[0], "q": c[3], "y": round(c[1], 1), "x0": round(c[4], 1),
              "font": c[5]} for c in r] for r in _runs_c]
        doc.close()
        # MS side
        dm = fitz.open(WBI15A_MS)
        mper, mfull = {}, {}
        for i in range(len(dm)):
            pv = L.page_view(dm[i])
            mm = L.ms_markers(pv, mode="task44")
            if mm:
                mper[i + 1] = [(m[0], round(m[2], 1)) for m in mm]
                mfull[i + 1] = list(mm)
        out["ms_task44_markers"] = mper
        try:
            runs = L._dp_runs(mfull, L.ms_dp_chain, "MS", expected_runs=[8, 8])
            out["ms_dp_runs"] = [[max(c[2] for c in r) for r in runs]]
            out["ms_dp_runs_detail"] = [
                [{"p": c[0], "q": c[2], "y": c[1]} for c in r] for r in runs]
        except L.TrimError as e:
            out["ms_dp_error"] = str(e)
        dm.close()

    elif cls == "ocrq1":
        doc = fitz.open(WBI14_QP)
        out["pages"] = len(doc)
        # frame presence on the first content pages
        fr_state = {}
        for i in (1, 2, 3):
            pv = L.page_view(doc[i])
            try:
                fr, _fw = L.qp_frame_rect(pv)
                fr_state[f"p{i+1}"] = f"vector x0={round(fr.x0,1)}"
            except L.TrimError:
                try:
                    sfr, _w = L.scan_frame_rect(pv)
                    fr_state[f"p{i+1}"] = (
                        f"raster x0={round(sfr.x0,1)}" if sfr else "raster None")
                except L.TrimError:
                    fr_state[f"p{i+1}"] = "none"
        out["frame_state"] = fr_state
        # OCR word census on the first content pages across psm x dpi
        census = {}
        for psm in ("6", "4", "11", "12", "3"):
            for dpi in (400, 600):
                key = f"psm{psm}@{dpi}"
                census[key] = {}
                for pno in (1, 2):
                    ws = ocr_page(doc[pno], dpi=dpi, psm=psm)
                    left = [w for w in ws if w[0] < 100]
                    census[key][f"p{pno+1}"] = left[:14]
        out["ocr_census"] = census
        # the psm6 @400 `1)` word: exact geometry + ink (route of record)
        ws6 = ocr_page(doc[1], dpi=400, psm="6")
        cand = [w for w in ws6 if w[0] < 100 and
                any(ch.isdigit() for ch in w[4])]
        out["psm6_digit_words_p2"] = cand
        import re
        out["marker_re_fullmatch"] = {
            w[4]: bool(L.QP_MARKER_RE.fullmatch(w[4].strip()))
            for w in cand}
        doc.close()

    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(f"{STAGE}/forensics_{cls}.json", "w"),
              indent=1, default=str)


if __name__ == "__main__":
    main()
