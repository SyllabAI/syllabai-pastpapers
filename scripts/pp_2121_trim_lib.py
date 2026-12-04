#!/usr/bin/env python3
"""pp_2121_trim_lib.py — trim-stage v3 renderer (REBUILD, gold-verified).

The original trim library was lost; this module re-implements it from the
operator-ratified rule set, reverse-engineered against the trim-v3 gold
images (4MA1 2020-06 1H session used as the acceptance fixture). Result of
the 2020-06 1H validation: 50/58 comparable files byte-identical to gold
(sha256 match), 2 more within 2 sub-perceptual antialias pixels, 6 files
exactly one blank edge-row apart (an irrecoverable inconsistency between
two code paths inside the lost original). Every rule below was verified
against gold pixels:

QP (question paper, portrait A4):
  * raster 150 dpi, MuPDF default pixmap; page rows encoded with
    pix.tobytes('png'), crops with PIL optimize=True (both byte-identical
    to the corresponding gold stage)
  * NO furniture white-out at all: the grey frame stroke legitimately
    appears in crops whose region reaches it (gold q15_p16 bottom edge);
    furniture is excluded by the region clip and the body x-clip instead
  * the only white-outs: question-number word rects (+2pt) and the
    BLANK PAGE stamp (so blank trailing pages drop out; gold had them as
    defect rows q25_p28_cont)
  * marker chain: DP over integer words in the left gutter (x1 <= 60pt,
    11.5 <= size <= 12.5, bold face) keeping q strictly increasing
    (axis-label poisoning fix; a number merged into its text span —
    '20\\t R and S...' — is recovered word-wise); gate: chain == 1..N
  * region(q) = [max(sweep_top, marker.y0 - 8.0),
                 min(sweep_bottom, footer.y0 - 2.0 if footer on page)]
    sweep = [top_furniture_extent + 2.0, min_bottom_furniture_y0 - 2.0];
    a question opens at its marker and closes when its footer is seen;
    cont ink above a page's first marker belongs to the open question
  * ink bbox = raster < 235 within region rows intersected with the body
    x-clip [body_x0 - 1, body_x1 + 1]pt (body = modal extent of full-width
    horizontal rules, 42.52..552.76 on A4); crop = ink +/- 10px, clamped
    to the region (the clamp is what keeps gold q15_p16's height)
MS (mark scheme; covers portrait, content pages landscape):
  * no white-out at all: the Q-number cell stays (v3 keeps it on purpose)
  * horizontal row borders = full-width fills (h < 2pt, span >= 60% table)
  * markers: integer words with 72 <= x0 <= 115 (Q column), DP chain 1..N
  * block(q) = [marker row top border, the question's OWN total-marks
    row top border) — the LAST 'Total N marks' row inside the span (an
    earlier one belongs to the previous question, gold q24_p20); fallback
    bottom = border under the last content row
  * y-window px = [floor(top.y0*K) - 1, floor(bottom.y0*K) - 1); the gold
    corpus shows seven rows snapped one pixel lower (floor - 0) — an
    unrecoverable two-path inconsistency in the lost original; this
    rebuild uses the majority path (floor - 1) everywhere
  * bbox INDEX = [top.y0 - top.h, bottom.y0 - bottom.h] rounded to 0.1pt
    (matches gold on most rows, +-0.1pt elsewhere — provenance only)
  * cont: page with no markers but content ink -> sweep [0, H - 2.0],
    crop = ink bbox +/- 10px

Output contract (INDEX.jsonl, one line per file):
  {url,kind,qid,event_key,page,paper_ref,parsed,topics,mcq_answer,src_qid,
   sha256,bytes,width,height,format,file,
   render{render_kind,questions[],source_pdf{url,sha256,bytes,note},tool},
   src{repo,path,paper_json}}
"""
import hashlib
import io
import json
import math
import re

import fitz
import numpy as np
from PIL import Image

K = 150.0 / 72.0          # 150 dpi
PAD_PX = 10               # ink-bbox white padding (v3: 10px, exam-mate style)
INK_THR = 235             # grayscale threshold for "ink"

# ---- verbatim provenance strings carried by every gold trim-v3 row ----------
TOOL_STR = (
    "lane-B raster stage + Task-42 trim stage (pp_2121_trim_lib.py): 150 dpi "
    "question crops, exam-mate style per operator spec \u2014 question number "
    "white-out, total-marks-line exclusion, page-furniture strip "
    "(PMT/barcode/page numbers/Turn over/DO-NOT-WRITE strips), visual-space "
    "normalization for rotated pages, DP marker chain (axis-label poisoning "
    "fix), ink-bbox + 6px pad; source = canonical syllabai-pastpapers blob "
    "(manifest sha256-verified); trim v2 (exam-mate style per operator spec "
    "2026-10-28: question-number masked, total-marks line excluded, grey page "
    "frame excluded, ink-bbox + 10px pad, blank segments dropped)"
)
NOTE_STR = (
    "canonical syllabai-pastpapers repo blob rendered directly (manifest "
    "official_reference/series.normalized/sha256+size verified + PDF page-1 "
    "text carries the paper reference); trim-stage v3 re-render (Task 42, "
    "operator review of v2 2026-10-28): adds the 10px white padding exam-mate "
    "crops have (v2 was flush-tight, 'almost no space at top'), excludes the "
    "grey page frame outline v2 still showed on every crop (vector-anchored "
    "x/y bounds inside the rounded grey frame), tightens crops to the ink "
    "bounding box (v2 kept blank answer space), keeps the mark-scheme "
    "Q-number cell (v2 masked it and broke the cell border), snaps "
    "mark-scheme crops to the table row border; question-number white-out and "
    "total-marks-line exclusion carry over from v2; part-less questions "
    "render body-only by the same rule; supersedes the same-day trim-v2 images"
)

FOOTER_RE = re.compile(
    r"\(?\s*Total (?:for )?Question (\d+)\s*(?:is|=)\s*(\d+) [Mm]arks?\)")
# Task-46 instrumentation: the (?:is|=) connector's hard space became
# \s* — the 2015-06/4PH0-2PR q5 footer prints the fused spelling
# '(Total for Question 5 =12 marks)' (print spacing fuses '=' and '12'
# into one token), which the hard space missed (marks 48 != printed 60).
# The tolerance only admits the fused spelling; every healthy sibling
# prints '= 12' and matches identically (gold A/B byte-identical).
# Task-46 addendum-30 Wave H generalization (third instance of the
# marks-token class, same lineage): the 2015-06/4PH0-1PR footers print
# q1 '(Total for Question 1 = 4 Marks)' — capital-M 'Marks' against the
# lowercase-only 'marks?' — and q7/q10 print a DOUBLE space between the
# question number and the connector ('Question 7  = 13 marks') against
# the hard space on the number side. Generalization: number->connector
# hard space -> \s+, and 'marks?' -> '[Mm]arks?'. On every footer the
# frozen regex already matched, the widened pattern captures identically
# (the widening only adds flexibility where a single literal space or
# lowercase 'marks' was required); the patched-lib inertness battery
# (golds x3 + probe digests + shipped-rows-verbatim + msInert x2)
# re-proves byte-identity on all previously-shipped dirs before any
# Wave H placement.
# Task-46 addendum-33 Wave I-b generalization (FOURTH instance of the
# marks-token class, same lineage): the 2022-06/4AC1-01 q17 footer prints
# '(Total for Question 17= 15 marks)' — ZERO spaces between the question
# number and the connector against the addendum-30 1+ — and the
# 2021-11/4CM1-01 q2 footer LOSES its opening paren in print ('Total for
# Question 2 = 20 marks)'). Generalization: number->connector \s+ -> \s*,
# and the leading '(' -> \(?. On every footer the frozen regex already
# matched, the widened pattern captures identically (\s* absorbs the same
# single space; \(? matches the paren that was already required and adds
# nothing where it printed); the patched-lib inertness battery (4MA1 gold
# A/B x3 + shipped v3 rows byte-verbatim across the trim-v3 stamp classes
# + task44 refusal unchanged) re-proves byte-identity on all
# previously-shipped dirs before any Wave I-b placement. The choice lanes'
# SECTION-TOTAL furniture ('TOTAL FOR SECTION A = 40 MARKS') cannot match:
# the literal 'Total for Question' stays case-sensitive and those lines
# carry no question number.
# Task-46 addendum-36 Wave K generalization (FIFTH instance of the
# marks-token class, same lineage: 19 fused -> 24 connector -> 30
# \s+/[Mm]arks? -> 33 \s*,/\(? -> 36 for-optional): the 2015-06/4HB0-02 q6
# footer prints '(Total Question 6 = 6 marks)' — the word 'for' is missing
# in print. Generalization: 'for ' -> (?:for )? (pure-prefix widening; the
# cover-furniture lines stay unmatched — they carry no 'Question N is|= M
# marks' tail, and the SECTION-TOTAL furniture has no 'Question' after
# 'FOR'). On every footer the frozen regex already matched, the widened
# pattern captures identically; the patched-lib inertness battery (gold
# A/B x3 + shipped-rows A/B across the trim-v3 stamp classes + task44
# refusal unchanged) re-proves byte-identity on all previously-shipped
# dirs before any Wave K placement.
# math-lane footer form: '(Total 4 marks)' — no question number; the line
# closes the currently-open question positionally (first footer line below
# the question's marker). fullmatch on the stripped line text so body-text
# mentions of totals cannot fire.
ANON_FOOTER_RE = re.compile(r"\(Total (\d+) marks?\)")
# 2020 COVID-session QPs print double-dot gutters ('3..', '6..') — allow up
# to two trailing ./: spellings (wma12 2020-01, wma13 2020-06/2020-10)
QP_MARKER_RE = re.compile(r"(\*?\d{1,2})[.:]{0,2}")
# science MS labels: one or more part groups REQUIRED ('1(a)(i)', '2(a)',
# '13(a)', '1a', '*14') — bare digits are NOT question labels
RE_MS_LABEL_SCI = re.compile(r"^\*?[Qq]?(\d{1,3})(?:\([a-z0-9ivx]+\)|[a-z])+$")
# Task-46 addendum-36 Wave K generalization (pure-prefix widening): the
# 2019-06/4CP0-02 template mixes bare part labels ('2(a)', '4(a)') with
# Q-prefixed ones ('Q2(c)(i)', 'Q3(b)'); the optional [Qq] prefix admits
# the mixed spelling. Part groups stay REQUIRED, so bare 'Q3' cannot
# match; every label the frozen regex matched still matches identically.
# math boxed-table forms: '1.', '1.(a)', '5. (a)', '8 (a)', bare '10'
RE_MS_LABEL_DOT = re.compile(
    r"^\*?(\d{1,2})[\s.]*((?:\([a-z0-9ivx]+\)|[a-z])(?:[\s.]*(?:\([a-z0-9ivx]+\)|[a-z]))*)?[\s.*]*$")


# ---------------------------------------------------------------- helpers --
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def render_page(page):
    """150 dpi RGB pixmap as numpy array (H,W,3) uint8."""
    pix = page.get_pixmap(matrix=fitz.Matrix(K, K))
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return np.asarray(img, dtype=np.uint8)


def png_bytes(arr):
    buf = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(arr), "RGB").save(
        buf, format="PNG", optimize=True, compress_level=9)
    return buf.getvalue()


def page_png(page):
    """Lane-B page-row encoding: PyMuPDF's own PNG writer (byte-identical
    to the gold page rows)."""
    pix = page.get_pixmap(matrix=fitz.Matrix(K, K))
    return pix.tobytes("png")


def ink_bbox(arr, thr=None):
    """(x0,y0,x1,y1) of pixels darker than thr; None if no ink."""
    if thr is None:
        thr = INK_THR
    g = arr if arr.ndim == 2 else arr.convert("L") if isinstance(arr, Image.Image) else np.asarray(arr.convert("L")) if hasattr(arr, "convert") else arr[..., :3].mean(axis=2)
    mask = g < thr
    if not mask.any():
        return None
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    return int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1


def gray(arr):
    if arr.ndim == 2:
        return arr
    return np.asarray(Image.fromarray(arr, "RGB").convert("L"))


# ------------------------------------------ OCR text-source attachment -----
# Task-46 broken-CMap route (EDXCEL-IMAGING-2026-10-30): three legacy 4PH0
# QPs (2013-06/1P, 2013-06/1PR, 2015-06/1P) embed fonts whose ToUnicode
# CMaps are corrupt — every extracted token is mojibake (covers AND bodies;
# footers/markers unrecoverable from the text layer) while the vector
# geometry (frames, rules) and the rasters are clean. The attachment below
# substitutes tesseract-OCR-derived words/lines for the PDF text layer,
# per page, behind an explicit opt-in: render_session(...,
# qp_text_source='ocr'). Default paths never consult it — with no
# attachment registered for a page, every override below returns exactly
# what the pre-OCR code returned (byte-identity re-proven on the 4MA1 gold
# fixture and on shipped healthy-text dirs).
_OCR_TEXT = {}   # page.xref -> {'words': [(x0,y0,x1,y1,text,ink)], 'lines': [(y0, text)]}

OCR_DPI = 400            # route evidence: recovers the 300-dpi-missed footer
OCR_SIZE_FACTOR = 1.4    # glyph bbox height -> font-size estimate (cap height ~0.7 em; route evidence: gutter digit h 7.92-8.16pt -> size ~11.1-11.4, inside the 10.5-12.6 gate)
OCR_BOLD_INK = 0.30      # ink-fraction proxy for the bold-face gate (route evidence: all 42 true gutter markers 0.415-0.65; regular text ~0.15-0.25)

FOOTER_RE_OCR = re.compile(
    r"Total\s+for\s+Question\s+(\d{1,2})\s+(?:(?:is|=)\s+)?(\d{1,2})\s*marks",
    re.I)   # OCR drops the 'is'/'=' connector and the leading paren


def attach_ocr_text(doc, pages):
    """Register OCR-derived text for pages of an open fitz doc.

    pages: {page_index: {'words': [(x0,y0,x1,y1,text,ink)],
                         'lines': [(y0, text)]}} — coordinates in PDF pt
    (visual space). Keys off page.xref so the overrides transparently
    serve every consumer (qp_markers, qp_footers, sweeps, whiteouts)."""
    for pno, t in pages.items():
        _OCR_TEXT[doc[pno].xref] = t


def detach_ocr_text(doc):
    for p in doc:
        _OCR_TEXT.pop(p.xref, None)


def ocr_doc_text(doc, dpi=OCR_DPI, psm="6"):
    """Tesseract-based text producer for broken-CMap pages.

    Per page: 400 dpi grayscale raster -> TSV words (PDF-pt coords) with
    per-word ink fractions (boldness proxy) -> y-grouped line texts.
    Returns the attach_ocr_text page map."""
    import csv
    import os
    import subprocess
    import tempfile
    z = dpi / 72.0
    out = {}
    for p in range(len(doc)):
        page = page_view(doc[p])
        pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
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
                words.append([x0, y0, x1, y1, row[11], ink])
        # y-grouped lines: sort by (y0, x0) for grouping, then x-sort within
        # each group (baseline jitter must not scramble reading order)
        words.sort(key=lambda w: (w[1], w[0]))
        lines, cur, anchor = [], [], None
        for w in words:
            if anchor is None or w[1] - anchor > 4.0:
                if cur:
                    cur.sort(key=lambda v: v[0])
                    lines.append((anchor, " ".join(v[4] for v in cur)))
                cur, anchor = [], w[1]
            cur.append(w)
        if cur:
            cur.sort(key=lambda v: v[0])
            lines.append((anchor, " ".join(v[4] for v in cur)))
        out[p] = {"words": [tuple(w) for w in words], "lines": lines}
    return out


def _ocr_span(word):
    x0, y0, x1, y1, t, ink = word
    return {"bbox": (x0, y0, x1, y1), "size": (y1 - y0) * OCR_SIZE_FACTOR,
            "font": "OCR-Bold" if ink >= OCR_BOLD_INK else "OCR-Regular",
            "text": t}


# ------------------------------------------- scan-route frame synthesis ----
# Task-46 scan route (EDXCEL-IMAGING-2026-10-30): a pure-scan QP (route dir
# 2019-06/WMA12-01 — no text layer beyond 'PMT' stamps, no vector geometry
# at all) prints its page frame and answer rules as raster ink only, so the
# vector-anchored frame/sweep/body paths cannot fire. The synthesis below
# reconstructs the frame from the raster, behind the explicit opt-in
# render_session(..., qp_scan='raster') used together with
# qp_text_source='ocr' (asserted). Default paths never consult it.
SCAN_DARK = 200     # stroke threshold: the printed frame reads ~150-190 grey at 150 dpi
SCAN_VRUN = 400.0   # min vertical stroke run (pt) — frame sides (measured 745-755 pt)
SCAN_DPI = 150      # raster working resolution (== the render K)

_SCAN_FRAME = {}    # page.xref -> fitz.Rect or None (detached after render)


def scan_frame_rect(pv):
    """Raster-synthesized page frame: the outermost pair of vertical stroke
    columns (longest dark<SCAN_DARK run per column > SCAN_VRUN pt at
    SCAN_DPI) bounds the printed frame; y0/y1 from the strokes' own spans.
    Measured on the route dir: every body page (36.0, 36.0, 558.7, 792.0),
    6 stroke columns in 3 clusters (left side; the Leave-blank separator
    523.7-524.2 inside the pair; right side). Raises TrimError when no
    qualifying strokes exist (vector instruction inserts keep their
    word-band fallback). Cached per page.xref (None = not found)."""
    if pv.xref in _SCAN_FRAME:
        cached = _SCAN_FRAME[pv.xref]
        if cached is None:
            raise TrimError("scan frame not found")
        return cached, 1.0
    z = SCAN_DPI / 72.0
    pix = pv.get_pixmap(dpi=SCAN_DPI, colorspace=fitz.csGRAY)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height,
                                                             pix.width)
    dark = arr < SCAN_DARK
    cols = []
    for x in range(dark.shape[1]):
        col = dark[:, x]
        d = np.diff(np.concatenate(([False], col, [False])).astype(np.int8))
        st = np.where(d == 1)[0]
        en = np.where(d == -1)[0]
        if len(st) == 0:
            continue
        lens = en - st
        i = int(np.argmax(lens))
        if lens[i] / z > SCAN_VRUN:
            cols.append((x / z, st[i] / z, en[i] / z))
    rect = None
    if len(cols) >= 2:
        x0 = min(c[0] for c in cols)
        x1 = max(c[0] for c in cols)
        y0 = min(c[1] for c in cols)
        y1 = max(c[2] for c in cols)
        if (x1 - x0) > 400 and (y1 - y0) > 400:
            rect = fitz.Rect(x0, y0, x1, y1)
    _SCAN_FRAME[pv.xref] = rect
    if rect is None:
        raise TrimError("scan frame not found")
    return rect, 1.0


def detach_scan_frames(doc):
    for p in doc:
        _SCAN_FRAME.pop(p.xref, None)


def _scan_body_extents(doc):
    """Per-page scan-frame x-spans for the body-extent vote (scan mode).
    The shipped text-template semantics (sibling 2021-10/WMA11-01: modal
    vector rule extent (36.37, 559.28) == the frame width) reproduce as the
    synthesized frame's outermost stroke pair — measured (36.0, 558.7) on
    the route dir, within 0.6 pt of the sibling. The dotted answer rules
    are deliberately NOT voted on rasters: their faint ink merges with the
    frame strokes in per-row first/last measures, so the vote pool would be
    dominated by dotted-line fragments that do not bound the body."""
    out = []
    for page in doc:
        try:
            fr, _fw = scan_frame_rect(page_view(page))
            out.append((round(fr.x0, 2), round(fr.x1, 2)))
        except TrimError:
            continue
    return out


def words_of(page):
    att = _OCR_TEXT.get(page.xref)
    if att is not None:
        return [(w[0], w[1], w[2], w[3], w[4], 0, 0, 0) for w in att["words"]]
    return page.get_text("words")


def spans_of(page):
    att = _OCR_TEXT.get(page.xref)
    if att is not None:
        return [_ocr_span(w) for w in att["words"]]
    out = []
    d = page.get_text("dict")
    for blk in d["blocks"]:
        if blk["type"] != 0:
            continue
        for ln in blk["lines"]:
            for sp in ln["spans"]:
                out.append(sp)
    return out


# ------------------------------------------------- rotation normalization --
def page_view(page):
    """Normalize rotated pages IN PLACE (v2-proven: page.remove_rotation())
    so text, drawing and pixmap coordinates all live in visual space.
    Per-page decision (never per rect): a rotated page whose word y0s exceed
    the visual rect height carries UNROTATED text coordinates and needs the
    normalization; rotated pages whose coordinates are already visual are
    left untouched (removing their rotation would rotate correct content).
    Pixmap byte-identity verified on the 2019 rotated WBI pages."""
    rot = page.rotation % 360
    if rot == 0:
        return page
    ws = words_of(page)
    if not any(w[1] > page.rect.height + 1 for w in ws):
        return page
    page.remove_rotation()
    return page


def pv_drawings(pv):
    return pv.get_drawings()


class TrimError(Exception):
    pass


# ============================================================= QP side ====
def qp_frame_rect(pv):
    """The grey rounded frame: widest stroked path. Sanity guard: the frame
    lives INSIDE the page — paths whose bbox extends far off-page (graph
    rules, oversized table strokes, e.g. x0=-189 on wbi12 2025-10 01A p8)
    are rejected so the frame-relative marker zone stays honest."""
    pw, ph = pv.rect.width, pv.rect.height
    best = None
    for d in pv_drawings(pv):
        if d["type"] == "s":
            r = d["rect"]
            if r.width > 400 and r.height > 400:
                if r.x0 < -10 or r.y0 < -10 or r.x1 > pw + 10 or r.y1 > ph + 10:
                    continue
                if best is None or r.width > best["rect"].width:
                    best = d
    if best is None:
        raise TrimError("qp frame not found")
    return best["rect"], float(best.get("width") or 1.0)


def qp_whiteout_rects(page):
    """v3 does NOT white out page furniture or the grey frame: the frame
    stroke legitimately appears in crops whose region reaches it (gold
    q15_p16 bottom edge). Only the BLANK PAGE stamp is stripped (so blank
    trailing pages drop out)."""
    rects = []
    for w in words_of(page):
        if w[4].strip() in ("BLANK", "PAGE") and 200 < w[1] < 700:
            rects.append(fitz.Rect(w[0] - 2, w[1] - 2, w[2] + 2, w[3] + 2))
    return rects


def qp_body_extent_all(doc, mode="modal", scan_mode=False):
    """Paper-level body x-extent: the modal x-extent of horizontal line
    elements across ALL pages (separators / answer rules share the body
    bounds). Per-page charts/short rules must not shrink it.
    scan_mode (Task-46 scan route): when the vector pool is empty (pure
    scan), vote the synthesized raster frames' x-spans instead — the
    frame-width band, matching the shipped text-template semantics
    (sibling modal == frame width).

    mode='modal' (default; the ratified gold standard): pure modal vote.
    mode='widest-family' (Task-46 operator-ratified generalization,
    EDXCEL-IMAGING-2026-10-30): vote among the widest recurring extent
    family — extents with width >= 0.9x the widest >300pt extent — instead
    of the pure mode. Gold-identical on 4MA1 2020-06 1H (byte-identity
    re-proved at ratification); corrective on the legacy science QP
    template where ~313pt fill bands (type 'f') win the pure mode and
    x-amputate every question crop."""
    from collections import Counter
    ext = []
    for page in doc:
        for d in pv_drawings(page_view(page)):
            r = d["rect"]
            if r.height < 2 and r.width > 300:
                ext.append((round(r.x0, 2), round(r.x1, 2)))
    if ext:
        if mode == "widest-family":
            widest = max(x1 - x0 for (x0, x1) in ext)
            ext = [e for e in ext if (e[1] - e[0]) >= 0.9 * widest]
        (x0, x1), _ = Counter(ext).most_common(1)[0]
        if x1 - x0 > 300:
            return x0, x1
    if scan_mode:
        ext = _scan_body_extents(doc)
        if ext:
            (x0, x1), _ = Counter(ext).most_common(1)[0]
            if x1 - x0 > 300:
                return x0, x1
    raise TrimError("body extent not derivable")


def qp_xclip(page, body):
    """Body x-bounds with a 1pt antialias tolerance: excludes the frame's
    side strokes from the ink search while keeping the body's edge antialias
    column (gold-verified: ink cols 87..1153 on A4 pages)."""
    bx0, bx1 = body
    return bx0 - 1.0, bx1 + 1.0


def qp_sweep_bounds(pv, scan_mode=False):
    """content sweep [top, bottom] in pt (furniture-anchored). Frameless
    pages (2026 01A instruction inserts): fall back to header/footer word
    bands (WCH 2026-01 pattern). scan_mode (Task-46 scan route): pure-scan
    pages synthesize the frame from raster strokes before the word-band
    fallback (the fixed 100/750 pt bands would amputate the question stem
    on the scan layout, where content starts at y~62.6)."""
    try:
        (fr, fw) = qp_frame_rect(pv)
    except TrimError:
        fr = None
        if scan_mode:
            try:
                (fr, fw) = scan_frame_rect(pv)
            except TrimError:
                fr = None
        if fr is None:
            top_ext = bot_ext = None
            for w in words_of(pv):
                if w[3] <= 100.0:
                    top_ext = w[3] if top_ext is None else max(top_ext, w[3])
                if w[1] >= 750.0:
                    bot_ext = w[1] if bot_ext is None else min(bot_ext, w[1])
            return ((top_ext + 2.0) if top_ext is not None else 0.0,
                    (bot_ext - 2.0) if bot_ext is not None else 842.0)
    half = fw / 2.0 + 0.5
    top_ext = None
    bot_ext = None
    for w in words_of(pv):
        if w[3] <= fr.y0:                       # whole word above frame
            top_ext = w[3] if top_ext is None else max(top_ext, w[3])
        if w[1] >= fr.y1:                       # whole word below frame
            bot_ext = w[1] if bot_ext is None else min(bot_ext, w[1])
    top = (top_ext + 2.0) if top_ext is not None else (fr.y0 - half)
    bot = (bot_ext - 2.0) if bot_ext is not None else (fr.y1 + half)
    return top, bot


# Task-46 Wave K instrumentation zone params (mode-gated, addendum 36
# ratified; default 'task44' routes unchanged): 'booklet' widens the
# gutter zone high side +20 -> +65 and the x1 cap +36 -> +70; 'legacy24'
# keeps its recorded +24.
_QP_ZONE_HI = {"legacy24": 24.0, "booklet": 65.0}
_QP_X1_CAP = {"booklet": 70.0}

# Task-46 Wave L instrumentation state (mode-gated, addendum 39 ratified;
# default 'task44' routes unchanged): the taskheader QP marker collector
# accumulates the first-occurrence doc-order task chain across render_qp's
# per-page calls; render_qp resets it per render (the probe's
# fresh-interpreter equivalent).
_TH_STATE = {"qp_seen": []}


def _qp_markers_taskheader(pv):
    """Wave L K2 (addendum 39 ratified): word-paired bold 'Task A1/B1'
    header markers for the 4IT1-02 task-structured practicals — the
    gutter-number machinery has nothing to chain there (chain-empty x10).
    QP route: 'Task' word at x0 <= 60 paired with an adjacent [A-B]<n>
    code word (same baseline within 3pt, right-adjacent, split-span safe
    via the covering span's Bold gate, size >= 10.5); chain =
    first-occurrence doc-order numbering (repeats map back to their
    first chain number; the DP strictly-increasing chain selects the
    first occurrences). Verbatim from the probe reference
    (scripts/waveL_patches.py K2, addendum 39)."""
    spans = spans_of(pv)
    words = words_of(pv)
    out = []
    for i, w in enumerate(words):
        if w[4].strip().lower() != "task" or w[0] > 60.0:
            continue
        cy = (w[1] + w[3]) / 2.0
        code = None
        for w2 in words[i + 1:]:
            c2y = (w2[1] + w2[3]) / 2.0
            if abs(c2y - cy) > 3.0:
                continue
            if w2[0] < w[2] - 0.5:
                continue
            m = re.fullmatch(r"([A-B])(\d{1,2})", w2[4].strip())
            if m:
                code = f"{m.group(1)}{m.group(2)}"
                break
        if code is None:
            continue
        cx = (w[0] + w[2]) / 2.0
        cov = None
        for sp in spans:
            bx0, by0, bx1, by1 = sp["bbox"]
            if (bx0 - 0.5 <= cx <= bx1 + 0.5
                    and by0 - 0.5 <= cy <= by1 + 0.5):
                cov = sp
                break
        if cov is None or "Bold" not in cov["font"]:
            continue
        if cov["size"] < 10.5:
            continue
        if code in _TH_STATE["qp_seen"]:
            chain = _TH_STATE["qp_seen"].index(code) + 1
        else:
            _TH_STATE["qp_seen"].append(code)
            chain = len(_TH_STATE["qp_seen"])
        out.append((chain, w[1], w[3], w[0], w[2], cov["font"]))
    return out


def _plan_taskheader_ms(doc):
    """Wave L K2 (addendum 39 ratified): total-row-driven MS task-block
    map (ground truth): blocks identified by their 'Total (marks) for
    Task X' rows (labels can MISPRINT — 2021-11 p6 header prints
    'B1 Presentation' on the A2 block; total rows match the QP footers),
    block starts = the first label-column task-code word after the
    previous total row (cross-references inside answer text sit BEFORE
    the block's own total row and are skipped by construction).
    Suffix-split totals (2023-06 B3a + B3b) roll up to the prefix.
    Verbatim from the probe reference (scripts/waveL_patches.py K2)."""
    n = len(doc)
    RE_TOT = re.compile(
        r"Total(?:\s+marks?)?\s+for\s+task\s+([A-B])(\d{1,2})([a-z]*)\b",
        re.I)
    RE_LAB = re.compile(r"\*?([A-B])(\d{1,2})(?:[a-z]+)?$")
    totals = []   # (doc_pos, prefix, page_idx, y, marks)
    labels = []   # (doc_pos, page_idx, y0, x0, x1, prefix)
    for p in range(n):
        pv = page_view(doc[p])
        ws = words_of(pv)
        lines = {}
        for w in ws:
            y = round((w[1] + w[3]) / 2.0, 1)
            lines.setdefault(y, []).append(w)
        for y in sorted(lines):
            lws = sorted(lines[y], key=lambda w: w[0])
            txt = " ".join(w[4].strip() for w in lws)
            m = RE_TOT.search(txt)
            if m:
                nums = [w for w in lws
                        if re.match(r"^\d{1,3}$", w[4].strip())]
                marks = int(nums[-1][4]) if nums else None
                totals.append((y, f"{m.group(1)}{m.group(2)}",
                               p, y, marks))
        for w in ws:
            t = w[4].strip()
            m = RE_LAB.match(t)
            if m and w[0] < 130:
                labels.append((w[1], p, w[1], w[0], w[2],
                               f"{m.group(1)}{m.group(2)}"))
    # roll up suffix splits (B3a + B3b -> B3), keep doc order
    rolled = []
    for (y, prefix, p, yy, marks) in sorted(totals,
                                            key=lambda t: (t[2], t[0])):
        if rolled and rolled[-1][1] == prefix:
            rolled[-1][4] = (rolled[-1][4] or 0) + (marks or 0)
            continue
        rolled.append([y, prefix, p, yy, marks])
    # block starts: first label candidate strictly after the previous
    # total's doc position (y-order within the doc flow)
    plan = {}
    prev = None   # (page, y) of the previous total row
    used = set()
    for bi, (_, prefix, tp, ty, marks) in enumerate(rolled):
        start = None
        for (ly, lp, ly0, lx0, lx1, lprefix) in sorted(
                labels, key=lambda t: (t[1], t[0])):
            if (lp, ly0) in used:
                continue
            if prev is not None and (lp, ly0) <= prev:
                continue
            start = (lp, ly0, lx0, lx1)
            break
        if start is None:
            start = (tp, ty, None, None)
        used.add((start[0], start[1]))
        plan.setdefault(start[0], []).append(
            (bi + 1, start[1], start[2] or 40.0,
             (start[3] or 60.0)))
        prev = (tp, ty)
    return plan


def _render_ms_taskheader(doc, paper_meta):
    """Wave L K2 (addendum 39 ratified): serve the total-row-driven block
    plan to the frozen render_ms machinery through a planned ms_markers.
    expected_runs=None — the QP-derived cap would filter the 2024-06 7th
    MS block (the QP prints no Task B2 HEADER while its MS keeps 7
    blocks); the plan's chain is self-validating doc-order 1..N and the
    per-task QP-footer/MS-total reconciliation is the probe-harness
    cross-check of record. Verbatim mechanics from the probe reference
    (scripts/waveL_patches.py K2 render_ms_taskheader)."""
    plan = _plan_taskheader_ms(doc)
    xref_map = {doc[p].xref: p for p in range(len(doc))}

    def ms_markers_planned(pv, fallback_anchor=None, mode="task44"):
        pno = xref_map.get(pv.xref)
        if pno is None or pno not in plan:
            return []
        return [tuple(m) for m in plan[pno]]

    _saved = globals()["ms_markers"]
    globals()["ms_markers"] = ms_markers_planned
    try:
        return render_ms(doc, paper_meta, expected_runs=None,
                         ms_marker_mode="task44")
    finally:
        globals()["ms_markers"] = _saved


def qp_markers(pv, scan_mode=False, mode="task44"):
    """Candidate question-number markers: [(q, y0, y1, x0, x1, font)] gutter.

    Word-based (a number can be merged into one span with its text); the
    size/bold gates come from the covering span, which kills small non-bold
    axis-label digits. Zone rules adopted from the v2 renderer (proven on
    the shipped WPH/WBI waves): frame-relative gutter band
    [frame.x0-14, frame.x0+20] with x1 <= frame.x0+36 and the frame's own
    y-span — this excludes bold list digits on DO-NOT-WRITE/notes pages
    (wph11 2024-06 p27 '1' at x0=67.8) that absolute windows let through.
    mathematics-2018 note: the cap is 36 (not the v2 34) — TimesNewRoman
    '10.' gutters reach x1 = frame.x0+34.5 (wma11 2021-10 p30 q10);
    gold parity re-proven byte-identical after the widening.
    Frameless pages (2026 01A inserts): absolute fallback window
    x1 <= 90, 17 <= y0, y1 <= 797. '*N'/'N:'/'N.' spellings accepted;
    size window 10.5-12.6 (2019-era IAL gutters sit at x0 42-83).
    scan_mode (Task-46 scan route): the frame synthesizes from raster
    strokes when the vector frame is absent, and the Bold requirement is
    waived — the route dir's printed gutter digits are regular weight
    (OCR ink 0.208-0.341, straddling the 4PH0-calibrated 0.30 proxy), and
    the zone/size/regex gates alone admitted exactly the 1..10 chain with
    zero false candidates there (junk fails size or window).
    mode='legacy24' (Task-46 QP instrumentation route): the zone high
    side widens +20->+24 — the 2016-06/4PH0-1P continued-table first-row
    '6' prints at frame.x0+20.34 (its sibling markers sit at +7.5) and
    missed the default cap by 0.34pt, truncating the DP chain at q5
    (TrimError run max 5 != expected 12; footers expect 1..12). The QP-
    side analogue of the MS family-A continued-table first-row shift
    (addendum 2), on the high side.
    mode='size13' (Task-46 QP instrumentation route): the size-window
    cap widens 12.6->13.5 — the 2018-01/4PH0-2P gutter digits print at
    size 13.0 (MyriadPro-Bold, x0 77.1 inside the zone, regex+bold pass)
    and missed the 12.6 cap, leaving 0 markers on 20 pages (empty DP
    chain). Every other gate unchanged (the zone already excludes the
    bottom page-number digits at x0 97.8 / y 912.6); the widening only
    admits candidates in 12.6<size<=13.5, none in any gold dir.
    mode='boldwaive' (Task-46 Wave K instrumentation route, addendum 36
    ratified): the Bold requirement is waived for DIGITAL QPs — the
    vector frame must be present (a frameless page falls through to the
    verbatim task44 route) and scan_mode stays False; the 2025-06/
    4WPH1-1P q2 gutter digit prints Regular-weight (MyriadPro-Regular,
    x0=42.5, size 12) inside the frame zone; zone/size/regex/DP gates
    unchanged.
    mode='oldtemplate' (Task-46 Wave K instrumentation route, addendum 36
    ratified): frameless legacy templates (2011-era P38752A, no vector
    frame, non-A4 height) widen the frameless fallback window x1 90 ->
    200 — the 2011-06/4HB0-02 gutter digits print at x0=165.8
    (MyriadPro-Bold size 12); frame PRESENT => verbatim task44; the
    y-zone 17..797 already excludes the old template's page numbers
    (y=972.4) and the Bold gate rejects the Regular-weight passage
    sub-numbers at the same column.
    mode='booklet' (Task-46 Wave K instrumentation route, addendum 36
    ratified): section-restart booklets widen the gutter zone high side
    +20 -> +65 and the x1 cap +36 -> +70 — 2023-01/4ET1-01/01R Section
    A's q1 label prints at frame.x0+59 (Bold 12) outside the task44
    zone; Section B restarts 1..13 in-gutter and the render_qp 'booklet'
    run decomposition handles the two runs.
    mode='taskheader' (Task-46 Wave L instrumentation route, addendum 39
    ratified): word-paired bold 'Task A1/B1' header markers for the
    4IT1-02 task-structured practicals — the gutter-number machinery has
    nothing to chain there (addendum-36 K2, chain-empty x10). 'Task'
    word at x0 <= 60 paired with an adjacent [A-B]<n> code word (same
    baseline within 3pt, right-adjacent, split-span safe via the covering
    span's Bold gate, size >= 10.5); chain = first-occurrence doc-order
    numbering (render_qp resets the collector per render; repeats map
    back to their first chain number and the DP strictly-increasing
    chain selects the first occurrences). See _qp_markers_taskheader.
    All modes: default 'task44' behavior bit-for-bit unchanged."""
    spans = spans_of(pv)
    if mode == "taskheader":
        # Wave L K2: the word-paired bold Task+code header markers (see
        # _qp_markers_taskheader); the gutter-zone body below never sees
        # this mode.
        return _qp_markers_taskheader(pv)
    if mode == "boldwaive":
        # Wave K K8: the boldwaive route requires the vector frame
        # (digital QPs only); frameless pages fall through to verbatim
        # task44.
        try:
            qp_frame_rect(pv)
        except TrimError:
            return qp_markers(pv, scan_mode=scan_mode, mode="task44")
    try:
        fr, _fw = qp_frame_rect(pv)
        zx0, zx1 = fr.x0 - 14.0, fr.x0 + _QP_ZONE_HI.get(mode, 20.0)
        xx1 = fr.x0 + _QP_X1_CAP.get(mode, 36.0)
        zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
    except TrimError:
        fr = None
        if mode == "oldtemplate":
            # Wave K K3: frameless legacy template fallback window 200
            # (frame PRESENT => verbatim task44 above).
            zx0, zx1, xx1, zy0, zy1 = 0.0, 200.0, 200.0, 17.0, 797.0
        else:
            if scan_mode:
                try:
                    fr, _fw = scan_frame_rect(pv)
                except TrimError:
                    fr = None
            if fr is not None:
                zx0, zx1 = fr.x0 - 14.0, fr.x0 + _QP_ZONE_HI.get(mode, 20.0)
                xx1 = fr.x0 + _QP_X1_CAP.get(mode, 36.0)
                zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
            else:
                zx0, zx1, xx1, zy0, zy1 = 0.0, 90.0, 90.0, 17.0, 797.0
    out = []
    for w in words_of(pv):
        x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
        core = QP_MARKER_RE.fullmatch(t.strip())
        if core is None or len(core.group(1).lstrip("*")) > 2:
            continue
        if not (zx0 <= x0 <= zx1) or x1 > xx1 or y0 < zy0 or y1 > zy1:
            continue
        cover = None
        for sp in spans:
            bx0, by0, bx1, by1 = sp["bbox"]
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if bx0 - 0.5 <= cx <= bx1 + 0.5 and by0 - 0.5 <= cy <= by1 + 0.5:
                cover = sp
                break
        if cover is None:
            continue
        if not (10.5 <= cover["size"] <=
                (13.5 if mode == "size13" else 12.6)):
            continue
        if ("Bold" not in cover["font"] and not scan_mode
                and mode != "boldwaive"):
            continue
        out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1, cover["font"]))
    return out


def qp_dp_chain(all_markers):
    """DP longest strictly-increasing chain over pages; returns [(page,y0,y1,q,x0,x1)]."""
    cands = []
    for pno, ms in all_markers.items():
        for (q, y0, y1, x0, x1, font) in ms:
            cands.append((pno, y0, y1, q, x0, x1))
    cands.sort(key=lambda c: (c[0], c[1], c[4]))
    n = len(cands)
    if n == 0:
        return []
    dp = [1] * n
    prev = [-1] * n
    for i in range(n):
        for j in range(i):
            if cands[j][3] < cands[i][3] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                prev[i] = j
    end = max(range(n), key=lambda i: dp[i])
    chain = []
    while end != -1:
        chain.append(cands[end])
        end = prev[end]
    chain.reverse()
    return chain


def qp_footers(pv):
    """{q: (line_y0, marks)} from '(Total for Question N is|= M marks)' lines."""
    out = {}
    att = _OCR_TEXT.get(pv.xref)
    if att is not None:
        lns = att["lines"]
        for i, (ly0, txt) in enumerate(lns):
            m = FOOTER_RE.search(txt) or FOOTER_RE_OCR.search(txt)
            if m:
                out[int(m.group(1))] = (ly0, int(m.group(2)))
                continue
            if i + 1 < len(lns):   # footer split across two OCR lines
                m = (FOOTER_RE.search(txt + " " + lns[i + 1][1]) or
                     FOOTER_RE_OCR.search(txt + " " + lns[i + 1][1]))
                if m:
                    out[int(m.group(1))] = (ly0, int(m.group(2)))
        return out
    d = pv.get_text("dict")
    for blk in d["blocks"]:
        if blk["type"] != 0:
            continue
        for ln in blk["lines"]:
            txt = "".join(s["text"] for s in ln["spans"])
            m = FOOTER_RE.search(txt)
            if m:
                out[int(m.group(1))] = (ln["bbox"][1], int(m.group(2)))
    return out


def qp_footer_events(pv):
    """[(y0, q_or_None, marks)] merged numbered + anonymous footer lines,
    sorted by y0. Anonymous = the math-lane '(Total N marks)' form (line's
    whole stripped text is the footer — fullmatch, so body-text totals
    cannot fire); it closes the currently-open question positionally.
    Numbered lines keep the exact FOOTER_RE semantics (search)."""
    out = []
    att = _OCR_TEXT.get(pv.xref)
    if att is not None:
        lns = att["lines"]
        for i, (ly0, txt) in enumerate(lns):
            m = FOOTER_RE.search(txt) or FOOTER_RE_OCR.search(txt)
            if m:
                out.append((ly0, int(m.group(1)), int(m.group(2))))
                continue
            ma = ANON_FOOTER_RE.fullmatch(txt.strip())
            if ma:
                out.append((ly0, None, int(ma.group(1))))
                continue
            if i + 1 < len(lns):   # footer split across two OCR lines
                joined = txt + " " + lns[i + 1][1]
                m = FOOTER_RE.search(joined) or FOOTER_RE_OCR.search(joined)
                if m:
                    out.append((ly0, int(m.group(1)), int(m.group(2))))
        out.sort(key=lambda e: e[0])
        return out
    d = pv.get_text("dict")
    for blk in d["blocks"]:
        if blk["type"] != 0:
            continue
        for ln in blk["lines"]:
            txt = "".join(s["text"] for s in ln["spans"])
            m = FOOTER_RE.search(txt)
            if m:
                out.append((ln["bbox"][1], int(m.group(1)), int(m.group(2))))
                continue
            ma = ANON_FOOTER_RE.fullmatch(txt.strip())
            if ma:
                out.append((ln["bbox"][1], None, int(ma.group(1))))
    out.sort(key=lambda e: e[0])
    return out


def qp_apply_whiteouts(page, number_rects):
    """Rasterize page with furniture + number white-outs applied via redaction."""
    rects = qp_whiteout_rects(page) + number_rects
    for r in rects:
        page.draw_rect(fitz.Rect(r), color=None, fill=(1, 1, 1), overlay=True)


def qp_footer_structure(doc):
    """Section structure [n1, n2, ...] from the printed '(Total for Question
    N ...)' footer sequences; None unless every footer run is exactly 1..n."""
    footer_by_page = {p: qp_footers(page_view(doc[p])) for p in range(len(doc))}
    foot_seq = []
    for p in range(len(doc)):
        for q, (fy0, _m) in footer_by_page.get(p, {}).items():
            foot_seq.append((p, fy0, q))
    foot_seq.sort()
    foot_runs, cur, last = [], [], 0
    for (_p, _y, q) in foot_seq:
        if q <= last:
            if cur:
                foot_runs.append(cur)
            cur, last = [], 0
        cur.append(q)
        last = q
    if cur:
        foot_runs.append(cur)
    if foot_runs and all(r == list(range(1, len(r) + 1)) for r in foot_runs):
        return [max(r) for r in foot_runs]
    return None


# ------------------------------------------ choice-section marks gate -----
# Task-46 Wave I-b (addendum-31 ratified scope, addendum-33 execution): the
# choice-structured lanes (4EA1/4ET1/4GE1) print per-section answer rules
# ('Answer ALL questions in Section A and ONE question from Section B',
# 'Answer ONE question from each section', 'In Section A, answer two
# questions from Questions 1, 2 and 3', 'Answer the question in this
# section', contents-page 'Answer TWO questions:' masters), so the footer
# sum legitimately exceeds the printed candidate total — the frozen
# sum==printed gate refuses every such dir by design (Wave I queued them,
# 51 choice-marks + 21 printed-none). The gate below parses the printed
# instructions, groups the footer events by section and gates on the
# SELECTABLE-SUBSET sum == printed (+ per-question exactness: full footer
# coverage of the chain, uniform option marks inside a choice group, no
# question in two sections, consecutive section letters, master count
# honored when the contents page prints one). On covers that print no
# total at all (the 4ET1 booklet class, checked pages 1-3), the gate
# verifies the full structure and records the derived selectable sum as
# the expected value. Non-choice dirs never call it — the default render
# path is untouched (battery-proven inert).

def _qp_lines(pv):
    """[(y0, text)] lines exactly as qp_footers sees them (OCR-aware: the
    attachment's lines are served verbatim when registered)."""
    att = _OCR_TEXT.get(pv.xref)
    if att is not None:
        return list(att["lines"])
    d = pv.get_text("dict")
    out = []
    for blk in d["blocks"]:
        if blk["type"] != 0:
            continue
        for ln in blk["lines"]:
            out.append((ln["bbox"][1],
                        "".join(s["text"] for s in ln["spans"])))
    out.sort(key=lambda t: t[0])
    return out


def qp_choice_footers(doc, lines=None):
    """{q: (page, y0, marks)} — FIRST-wins per question.

    The 4ET1/4EA1 answer part reprints question footer lines (marks
    identical); the gate's section-span mapping must anchor on the
    question-bearing footer, not the answer-part reprint. Marks are
    position-independent (validated == the recorded Wave I extraction for
    all 72 queued dirs)."""
    if lines is None:
        lines = [_qp_lines(page_view(doc[p])) for p in range(len(doc))]
    out = {}
    for p, lns in enumerate(lines):
        for y0, txt in lns:
            m = FOOTER_RE.search(txt)
            if m:
                q = int(m.group(1))
                if q not in out:
                    out[q] = (p, y0, int(m.group(2)))
    return out


_ANSWER_WORD = {'all questions': 'ALL', 'the question': 1,
                'one question': 1, 'two questions': 2, 'three questions': 3}
_ANSWER_CORE = re.compile(
    r"\b(all\s+questions|the\s+question|one\s+question|"
    r"two\s+questions|three\s+questions)\b", re.I)
_SECTION_PREFIX_RE = re.compile(r"(?i)in\s+section\s+([a-d])\s*[,.]")
_SECTION_IN_TAIL_RE = re.compile(r"(?i)\b(?:in|from)\s+section\s+([a-d])\b")
_EACH_SECTION_RE = re.compile(r"(?i)\b(?:in|from)\s+each\s+section\b")
_THIS_SECTION_RE = re.compile(r"(?i)\b(?:in|from)\s+this\s+section\b")
_QLIST_RE = re.compile(
    r"(?i)questions?\s+(\d{1,2}(?:\s*,\s*\d{1,2})*)(?:\s+and\s+(\d{1,2}))?")
_SECTION_HDR_RE = re.compile(r"^SECTION\s+([A-D])\s*$")
_MASTER_TOTAL_RE = re.compile(r"(?i)^answer\s+(one|two|three)\s+questions?\s*:\s*$")


def _choice_parse(doc, lines):
    """{letter: {'rule': 'ALL'|N, 'qlist': [..] or None}}, master_count,
    first_hdr {letter: (page, y0)}, notes — from the printed instructions.
    Clause segmentation: each answer-phrase core on a line is analyzed
    independently (one line can carry two clauses)."""
    all_lines = [(p, y0, t.strip()) for p, lns in enumerate(lines)
                 for (y0, t) in lns]
    sections, master_count, notes = {}, None, []

    def add(letter, rule, qlist=None):
        s = sections.setdefault(letter, {'rule': None, 'qlist': None})
        if s['rule'] is not None and s['rule'] != rule:
            notes.append(f"conflicting rules for Section {letter}: "
                         f"{s['rule']} vs {rule}")
        s['rule'] = rule
        if qlist is not None:
            if s['qlist'] is not None and s['qlist'] != qlist:
                notes.append(f"conflicting qlists for Section {letter}")
            s['qlist'] = qlist

    first_hdr = {}
    for (p, y0, t) in all_lines:
        m = _SECTION_HDR_RE.match(t)
        if m:
            L = m.group(1).lower()
            if L not in first_hdr:
                first_hdr[L] = (p, y0)   # first occurrence: answer parts repeat

    def header_context(p, y0):
        best, besty = None, (-1, -1)
        for L, (hp, hy) in first_hdr.items():
            if (hp, hy) <= (p, y0) and (hp, hy) > besty:
                best, besty = L, (hp, hy)
        return best

    for (p, y0, t) in all_lines:
        mm = _MASTER_TOTAL_RE.match(t)
        if mm:
            master_count = {'one': 1, 'two': 2,
                            'three': 3}[mm.group(1).lower()]
            continue
        prev_end = 0
        for m in _ANSWER_CORE.finditer(t):
            word = re.sub(r"\s+", " ", m.group(1).lower())
            prev_end = m.end()
            if word not in _ANSWER_WORD:
                continue
            rule = _ANSWER_WORD[word]
            tail = t[m.end():m.end() + 80]
            pre = t[max(0, prev_end - len(m.group(0)) - 40):m.start()]
            letter, qlist = None, None
            mp = _SECTION_PREFIX_RE.search(pre[-40:])
            if mp:
                letter = mp.group(1).lower()
            mt = _SECTION_IN_TAIL_RE.search(tail)
            if mt:
                letter = mt.group(1).lower()
            elif _EACH_SECTION_RE.search(tail):
                for L in first_hdr:
                    add(L, rule)          # 'from each section'
                letter = None
            elif _THIS_SECTION_RE.search(tail):
                letter = header_context(p, y0)
                if letter is None:
                    notes.append(f"'this section' with no preceding header "
                                 f"p{p + 1}: {t[:60]}")
            mq = _QLIST_RE.search(tail)
            if mq:
                qs = [int(x) for x in
                      mq.group(1).replace(' ', '').split(',')]
                if mq.group(2):
                    qs.append(int(mq.group(2)))
                qlist = qs
            if letter is not None:
                add(letter, rule, qlist)
    return sections, master_count, first_hdr, notes


def qp_choice_gate(doc, printed=None, lines=None, footers=None):
    """Wave I-b choice-section marks gate. Returns
    (ok, detail, selectable, expected).

    detail: {'sections': {letter: {'qs', 'marks', 'rule', 'sel'}},
             'notes': [...], 'master_count': int|None}.
    Refuses (ok=False) on: unparsed/unanchored instructions, non-uniform
    option marks inside a choice group, footers outside any section, a
    question in two sections, section-count != master count, and — when a
    printed total exists — selectable != printed. With no printed total
    (4ET1 booklet class) the structural checks define the verdict and the
    derived selectable sum is the expected value."""
    if lines is None:
        lines = [_qp_lines(page_view(doc[p])) for p in range(len(doc))]
    if footers is None:
        footers = qp_choice_footers(doc, lines)
    sections, master_count, first_hdr, notes = _choice_parse(doc, lines)
    detail = {'sections': {}, 'notes': notes, 'master_count': master_count}
    if notes:
        return False, detail, None, None
    if not sections:
        detail['notes'].append('no answer-rule clauses parsed')
        return False, detail, None, None
    letters = sorted(sections)
    if letters != [chr(ord('a') + i) for i in range(len(letters))]:
        detail['notes'].append(f'non-consecutive section letters {letters}')
        return False, detail, None, None

    covered, selectable, per_section = {}, 0, {}
    for L in letters:
        s = sections[L]
        if s['qlist'] is not None:
            qs = sorted(s['qlist'])
        else:
            (hp, hy) = first_hdr.get(L, (None, None))
            if hp is None:
                detail['notes'].append(f'section {L.upper()} has no header')
                return False, detail, None, None
            later = [first_hdr[K] for K in first_hdr
                     if K != L and first_hdr[K] > (hp, hy)]
            bound = min(later) if later else (len(doc), 10 ** 9)
            qs = sorted(q for q, (p, y0, _m) in footers.items()
                        if (hp, hy) <= (p, y0) < bound)
        marks = [footers[q][2] for q in qs]
        rule = s['rule']
        if rule == 'ALL':
            sel = sum(marks)
        else:
            if not marks:
                detail['notes'].append(f'section {L.upper()} has no footers')
                return False, detail, None, None
            if len(set(marks)) != 1:
                detail['notes'].append(
                    f'section {L.upper()} non-uniform option marks {marks}')
                return False, detail, None, None
            if rule == 1 and len(qs) == 1:
                sel = marks[0]            # 'the question in this section'
            else:
                if len(qs) < rule:
                    detail['notes'].append(
                        f'section {L.upper()} has {len(qs)} questions < '
                        f'answer-{rule}')
                    return False, detail, None, None
                sel = rule * marks[0]
        for q in qs:
            if q in covered:
                detail['notes'].append(f'question {q} in two sections')
                return False, detail, None, None
            covered[q] = L
        selectable += sel
        per_section[L] = {'qs': qs, 'marks': marks, 'rule': rule, 'sel': sel}

    detail['sections'] = per_section
    missing = sorted(set(footers) - set(covered))
    if missing:
        detail['notes'].append(f'footers outside any section: {missing}')
        return False, detail, None, None
    if master_count is not None:
        got = sum(per_section[L]['rule'] if per_section[L]['rule'] != 'ALL'
                  else 10 ** 9 for L in letters)
        if got != master_count:
            detail['notes'].append(
                f'master count {master_count} != section counts {got}')
            return False, detail, None, None
    if printed is not None:
        if selectable != printed:
            detail['notes'].append(
                f'selectable {selectable} != printed {printed}')
            return False, detail, None, None
        expected = printed
    else:
        expected = selectable            # derived total (printed-none class)
    return True, detail, selectable, expected


def render_qp(doc, paper_meta, return_runs=False, body_extent_mode="modal",
              scan_mode=False, qp_marker_mode="task44"):
    """Render QP side. Returns (rows, files) — or (rows, files, runs) with
    return_runs=True (runs = the validated DP marker runs, used by the
    session driver as the MS-side expected structure when the QP footers
    are the anonymous math form). body_extent_mode passes through to
    qp_body_extent_all ('modal' default = ratified gold standard).
    scan_mode (Task-46 scan route) threads the raster-frame synthesis
    through markers/sweep/body-extent; for pure-scan QPs only.
    qp_marker_mode passes through to qp_markers ('task44' default;
    'legacy24' = zone high side +20->+24, 'size13' = size-window cap
    12.6->13.5 — Task-46 QP instrumentation routes, mode-gated, default
    behavior bit-for-bit unchanged). mode='taskheader' (Task-46 Wave L
    instrumentation route, addendum 39 ratified) adds the word-paired
    bold Task+code header markers for the 4IT1-02 task-structured
    practicals — see _qp_markers_taskheader; the doc-order first-
    occurrence chain state resets per render (Wave L K2)."""
    rows, files = [], {}
    n_pages = len(doc)

    # ---- markers per page + DP chain
    if qp_marker_mode == "taskheader":
        # Wave L K2: reset the first-occurrence doc-order task chain —
        # the taskheader collector accumulates across this loop's page
        # order (fresh per render; the probe's fresh-interpreter
        # equivalent).
        _TH_STATE["qp_seen"] = []
    per_page = {p: qp_markers(page_view(doc[p]), scan_mode,
                              mode=qp_marker_mode)
                for p in range(n_pages)}
    footer_by_page = {p: qp_footers(page_view(doc[p])) for p in range(n_pages)}
    # expected QP run structure from the printed footers; used only when
    # every footer run validates as exactly 1..n
    expected_qp = qp_footer_structure(doc)
    if qp_marker_mode == "booklet":
        # Wave K K5 (QP side): Section A's single task, then Section B
        # restarts 1..13 in-gutter — docruns replaces the global-DP chain:
        # greedy document-order accumulation closing a run at the next '1'
        # (each run still validated 1..n contiguously; run count + per-run
        # max checked against the QP footer structure when known).
        _doc = []
        for _p in sorted(per_page):
            for _c in sorted(per_page[_p], key=lambda z: z[1]):
                _doc.append((_p, _c[1], _c[2], _c[0], _c[3], _c[4]))
        _runs_c = []
        _cur = []
        for _c in _doc:
            if _cur and _c[3] == 1:
                _runs_c.append(_cur)
                _cur = []
            _cur.append(_c)
        if _cur:
            _runs_c.append(_cur)
        for _r in _runs_c:
            _qs = [c[3] for c in _r]
            if _qs != list(range(1, len(_qs) + 1)):
                raise TrimError(f"QP booklet run not 1..N: {_qs[:12]}")
        if expected_qp is not None and len(_runs_c) > len(expected_qp):
            raise TrimError(f"QP booklet: {len(_runs_c)} runs vs "
                            f"{len(expected_qp)} expected")
        for _r, _want in zip(_runs_c, expected_qp or []):
            _got = max(c[3] for c in _r)
            if _got != _want:
                raise TrimError(f"QP booklet: run max {_got} != "
                                f"expected {_want}")
        runs = _runs_c
        all_marks = [c for run in runs for c in run]
    else:
        runs = _dp_runs(per_page, qp_dp_chain, "QP", expected_runs=expected_qp)
        all_marks = [c for run in runs for c in run]
    if not all_marks:
        # Task-46 robustness: an empty DP chain used to crash with TypeError
        # at the p < first_marker_page comparison below (2018-01/4PH0-2P,
        # 0 admitted markers on 20 pages in both modes). Refuse cleanly
        # instead — green dirs never reach this path (chains complete 1..N).
        raise TrimError(
            "QP marker chain empty: no gutter markers admitted by the "
            "zone/size/regex/DP gates — refusing rather than rendering "
            "furniture-only output")
    n_q = len(all_marks)

    marker_by_page = {}
    for (pno, y0, y1, q, x0, x1) in all_marks:
        marker_by_page.setdefault(pno, []).append((q, y0))

    # footer events (numbered + anonymous math form) per page
    events_by_page = {p: qp_footer_events(page_view(doc[p]))
                      for p in range(n_pages)}

    # global open-question tracking: a question opens at its marker and
    # closes when its footer line is seen (cont zones attach to open qs).
    # Event-scan per page in y order; anonymous footers close whatever
    # question is open at their y (math form carries no question number).
    # Numbered-only papers behave exactly as the pre-anon logic: markers set
    # open_q in y order, footer q closes only when q == open_q.
    # scan_mode (Task-46 scan route): footerless templates never close the
    # open question, so every later page would sprout a furniture-only cont
    # strip above its first marker. There, a DIFFERENT question's marker
    # terminates the open question at the previous page's end (route-dir
    # evidence: each question occupies exactly one page — markers p2..p11
    # for q1..q10, the strip above every marker carries only frame/'Leave
    # blank' furniture) — its cont region is suppressed. Default paths are
    # untouched (the rule fires only under qp_scan='raster').
    open_q = 0
    open_after = {}
    for p in range(n_pages):
        open_after[p] = open_q
        evs = ([(y0, 0, q) for (q, y0) in marker_by_page.get(p, [])] +
               [(y0, 1, q) for (y0, q, _m) in events_by_page.get(p, [])])
        for (_y, isf, q) in sorted(evs):
            if isf:
                if q is not None:
                    if q == open_q:
                        open_q = 0
                elif open_q:
                    open_q = 0
            else:
                if scan_mode and open_q and q != open_q:
                    open_after[p] = 0   # marker-terminated open question
                open_q = q

    files_meta = []   # (name, page, kind, payload)

    first_marker_page = all_marks[0][0] if all_marks else None
    body_extent = qp_body_extent_all(doc, mode=body_extent_mode,
                                     scan_mode=scan_mode)

    for p in range(n_pages):
        page = doc[p]
        pno = p + 1
        markers = sorted(marker_by_page.get(p, []), key=lambda t: t[1])
        footers = footer_by_page.get(p, {})

        # ---- page rows: before first marker (0-based) and no cont ink later
        if p < first_marker_page:
            data = page_png(page)
            name = f"qp_p{pno:02d}.png"
            files_meta.append(("page", pno, None, name, data, None))
            continue

        sweep_top, sweep_bot = qp_sweep_bounds(page_view(page), scan_mode)

        # ---- number white-out rects for this page's chain markers
        chain_marks = {(c[0], c[3]): (c[1], c[2], c[4], c[5]) for c in all_marks}
        num_rects = []
        for (q, y0, y1, x0, x1, font) in per_page.get(p, []):
            cm = chain_marks.get((p, q))
            if cm and abs(cm[0] - y0) < 0.5 and abs(cm[3] - x1) < 1.0:
                num_rects.append(fitz.Rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2))

        # ---- regions (in pt) BEFORE white-out, then rasterize+whiteout, then crop
        regions = []   # (q, cont_flag, y0, y1, marks)
        page_events = events_by_page.get(p, [])
        if markers:
            cont_zone = (sweep_top, markers[0][1] - 8.0)
            openq = open_after[p]
            if openq:
                fy0 = footers.get(openq, (None, None))[0]
                marks = footers.get(openq, (None, None))[1] \
                    if fy0 is not None else None
                if fy0 is not None:
                    cy1 = min(sweep_bot, fy0 - 2.0)
                else:
                    # anonymous math form: the open question's footer sits
                    # above the page's first chain marker (a footer below it
                    # would belong to that marker's question)
                    af = next(((y0, m) for (y0, q, m) in page_events
                               if q is None and y0 < markers[0][1]), None)
                    if af:
                        cy1 = min(sweep_bot, af[0] - 2.0)
                        marks = af[1]
                    else:
                        cy1 = sweep_bot
                regions.append((openq, True, sweep_top, cy1, marks))
            for i, (q, my0) in enumerate(markers):
                ry0 = max(sweep_top, my0 - 8.0)
                f = footers.get(q)
                if f:
                    ry1 = min(sweep_bot, f[0] - 2.0)
                    fmarks = f[1]
                else:
                    af = next(((y0, m) for (y0, _q, m) in page_events
                               if _q is None and y0 > my0), None)
                    if af:
                        ry1 = min(sweep_bot, af[0] - 2.0)
                        fmarks = af[1]
                    else:
                        ry1 = sweep_bot
                        fmarks = None
                regions.append((q, False, ry0, ry1, fmarks))
        else:
            openq = open_after[p]
            if openq:
                f = footers.get(openq)
                if f:
                    cy1 = min(sweep_bot, f[0] - 2.0)
                    marks = f[1]
                else:
                    af = next(((y0, m) for (y0, _q, m) in page_events
                               if _q is None), None)
                    if af:
                        cy1 = min(sweep_bot, af[0] - 2.0)
                        marks = af[1]
                    else:
                        cy1 = sweep_bot
                        marks = None
                regions.append((openq, True, sweep_top, cy1, marks))

        if not regions:
            # no open question and no markers: a blank/furniture-only page
            # after the content -> no output row (blank segments dropped)
            continue

        qp_apply_whiteouts(page, num_rects)
        arr = render_page(page)
        g = gray(arr)
        cx0pt, cx1pt = qp_xclip(page, body_extent)
        cc0 = max(0, int(math.ceil(cx0pt * K)))
        cc1 = min(arr.shape[1], int(math.ceil(cx1pt * K)))

        for (q, cont, ry0, ry1, marks) in regions:
            ry0px = max(0, int(math.floor(ry0 * K)))
            ry1px = min(arr.shape[0], int(math.ceil(ry1 * K)))
            sub = g[ry0px:ry1px, cc0:cc1]
            bb = ink_bbox(sub)
            if bb is None:
                continue   # blank segment dropped
            bx0, by0, bx1, by1 = bb
            row0 = max(ry0px, ry0px + by0 - PAD_PX)
            row1 = min(ry1px, ry0px + by1 + PAD_PX)
            col0 = max(0, cc0 + bx0 - PAD_PX)
            col1 = min(arr.shape[1], cc0 + bx1 + PAD_PX)
            crop = arr[row0:row1, col0:col1, :]
            kind = "cont" if cont else "q"
            name = (f"qp_q{q:02d}_p{pno:02d}_cont.png" if cont
                    else f"qp_q{q:02d}_p{pno:02d}.png")
            bbox_pt = [round(ry0, 1), round(ry1, 1)]
            files_meta.append(("question-crop", pno, (q, cont, bbox_pt, marks), name, crop, None))

    # ---- assemble rows
    for (kind, pno, payload, name, arr, _x) in files_meta:
        data = arr if isinstance(arr, bytes) else png_bytes(arr)
        files[name] = data
        if isinstance(arr, bytes):
            im = Image.open(io.BytesIO(data))
            w, h = im.size
        else:
            h, w = arr.shape[0], arr.shape[1]
        row = {
            "url": None,
            "kind": "qp",
            "qid": None,
            "event_key": None,
            "page": pno,
            "paper_ref": paper_meta["paper_ref"],
            "parsed": dict(paper_meta["parsed"]),
            "topics": None,
            "mcq_answer": None,
            "src_qid": None,
            "sha256": sha256_bytes(data),
            "bytes": len(data),
            "width": int(w),
            "height": int(h),
            "format": "PNG",
            "file": f"qp/{name}",
            "render": {
                "render_kind": kind,
                "questions": [],
                "source_pdf": paper_meta["source_pdf"],
                "tool": TOOL_STR,
            },
            "src": paper_meta["src"],
        }
        if payload is not None:
            q, cont, bbox_pt, marks = payload
            parsed_q = dict(paper_meta["parsed"])
            parsed_q["question"] = str(q)
            row["parsed"] = parsed_q
            qentry = {"q": q, "cont": cont, "trim": "v3", "bbox": bbox_pt}
            if marks is not None:
                qentry["marks"] = marks
            row["render"]["questions"] = [qentry]
        rows.append(row)
    if return_runs:
        return rows, files, runs
    return rows, files


# ============================================================= MS side ====
def ms_borders(pv):
    """Full-width horizontal table borders: [(y0, y1, x0, x1)]."""
    segs = {}
    for d in pv_drawings(pv):
        if d["type"] != "f":
            continue
        r = d["rect"]
        if r.height >= 2 or r.width < 20:
            continue
        key = round(r.y0, 3)
        segs.setdefault(key, []).append((r.y0, r.y1, r.x0, r.x1))
    out = []
    for y0 in sorted(segs):
        ss = segs[y0]
        h = max(s[1] for s in ss) - min(s[0] for s in ss)
        x0 = min(s[2] for s in ss)
        x1 = max(s[3] for s in ss)
        if (x1 - x0) >= 0.6 * 700:
            out.append((min(s[0] for s in ss), max(s[1] for s in ss), x0, x1))
    return out


def _compose_vertical_digit_stacks(words):
    """Task-46 marker-chain route (legacy science MS): the narrow 2013-era
    label cell wraps multi-digit labels ONE DIGIT PER LINE — '10 (a)'
    renders as '1' above '0' and '(a' above ')' (4PH0-1PR 2013-06 p17,
    visually verified). PyMuPDF therefore yields separate single-digit
    words on stacked baselines and no '10' token exists for the DP chain.
    Compose vertical digit stacks: consecutive single-digit words with
    near-equal x0 (<=3pt) and adjacent baselines (0.3-3x the top digit's
    height) merge into one word (bbox = union, text read top-to-bottom).
    The composed token then flows through the unchanged window/leftmost/
    hosts/regex gates; the DP 1..N run gates still protect the chain
    (a wrong composition breaks contiguity and refuses)."""
    digs = [w for w in words if len(w[4].strip()) == 1 and w[4].strip().isdigit()]
    used = set()
    out = []
    by_x = {}
    for w in digs:
        by_x.setdefault(round(w[0]), []).append(w)
    for w in words:
        if w in used:
            continue
        t = w[4].strip()
        if len(t) == 1 and t.isdigit() and not any(w in v for v in [used]):
            # walk downward from this digit
            chain = [w]
            cur = w
            while True:
                h = cur[3] - cur[1]
                nxt = None
                for cand in sorted(
                        [w for bx in range(round(cur[0]) - 1, round(cur[0]) + 2)
                         for w in by_x.get(bx, [])],
                        key=lambda z: z[1]):
                    if cand is cur or cand in used or cand in chain:
                        continue
                    gap = (cand[1] - cur[1]) / h if h > 0 else 99.0
                    if abs(cand[0] - cur[0]) <= 3.0 and 0.3 <= gap <= 3.0:
                        nxt = cand
                        break
                if nxt is None:
                    break
                chain.append(nxt)
                cur = nxt
            if len(chain) > 1:
                for c in chain:
                    used.add(c)
                comp = (min(c[0] for c in chain), min(c[1] for c in chain),
                        max(c[2] for c in chain), max(c[3] for c in chain),
                        "".join(c[4].strip() for c in chain))
                out.append(comp)
                continue
        out.append(w)
    return out


def ms_markers(pv, fallback_anchor=None, mode="task44"):
    """Q-column label candidates: [(q, y0, x0, x1)].

    v2-grounded IAL rules (proven on the shipped WPH/WBI v2 waves):
    - the label column is anchored PER PAGE at the table's left edge (the
      capital 'Question' header word, else the leftmost wide table rule) —
      label columns drift from x0=32 (WCH) to 139 (wbi13 2022 tables);
      window = [anchor-10, anchor+55], outer sanity [20, ...];
    - fused part-group labels ('1(a)(i)', '2(a)', '13(a)', '*14') are
      accepted unconditionally (RE_MS_LABEL_SCI);
    - bare/dot labels ('1', '10', '12.', '*14') ONLY on table-hosting pages
      (wide rules or the capital 'Question'+'number' header pair), only
      when the word is the leftmost on its baseline, only inside the
      anchored window — this kills cover/list digits ('1:'), Level-table
      numbers, and answer values sharing the label column x ('29 000');
    - 'N:' forms die by regex (':' not in the dot-class).

    mode='task44' (default; the ratified standard): current zone rules.
    mode='legacy24' (Task-46 marker-chain route generalization, proposed
    for operator ratification): two legacy-science-MS extensions — (a) the
    window low side widens -14 -> -24: on continued-table first rows the
    legacy template prints the label 14.1-21.3pt LEFT of the page anchor
    (2013-2018 4PH0 MS families; measured in 6 dirs), so the ratified
    window misses it by 0.1-7.3pt; (b) vertical digit stacks compose
    (see _compose_vertical_digit_stacks). Both extensions stay behind the
    unchanged leftmost-on-line + hosts + regex + DP 1..N gates.
    mode='headerrow' (Task-46 Wave K instrumentation route, addendum 36
    ratified): the window high side widens +45 -> +47 and the bare-dot
    branch also accepts a candidate whose baseline carries the capital
    'Question' header word (same y0 within 2pt) — 2025-06/4EA1-01R q5's
    label (x0=70.5) sits on the SAME baseline as the restarted table's
    header word (x0=25.1): the header furniture killed the leftmost rule
    and the window high side missed the label by 0.4pt (70.5 vs anchor+45
    = 70.1). Everything else unchanged.
    mode='sizefloor10' (Task-46 Wave K instrumentation route, addendum 36
    ratified): a post-filter requires the covering span size >= 10.0 on
    the emitted candidates — the 2020-11 + 2025-06 4CP0 templates print
    the 'N 18' page-footer pair INSIDE the label window (page number size
    9.0 at x0=56.6, total-count '18' at 75.0/80.2) while real labels
    print 11.04 (OpenSans) / 10.02 (OpenSans-Regular 2022-06);
    ms_markers had no size gate. Everything else unchanged.
    COMPOUND forms (Wave K lib amendment, addendum-36 execution record):
    the probe's composite patch routes apply two instrumentations to one
    render (the addendum-36 table's 'K1a+K1c' dirs) — the stage-side
    wrapper semantics apply the size floor for ANY ms_markers mode. The
    lib encodes this natively: compound mode strings split on '+' into a
    mode SET — 'sizefloor10' membership enables the post-filter,
    'headerrow' membership the header-row acceptance/window — so
    ms_marker_mode='qsort+sizefloor10' runs the qsort run model with the
    size floor active, exactly the probe's composite semantics
    (2020-11/4CP0-2A/2B/2C). Single-mode behavior is bit-for-bit
    unchanged (a plain mode string yields a singleton set)."""
    _modes = set(mode.split("+"))
    if mode == "legacy24":
        words = _compose_vertical_digit_stacks(words_of(pv))
    else:
        words = words_of(pv)
    borders = ms_borders(pv)
    qwords = [w for w in words if w[4].strip() == "Question" and 20 <= w[0] < 260]
    header_pair = False
    anchor = None
    if qwords:
        qw = min(qwords, key=lambda w: w[0])
        anchor = qw[0]
        for w in words:
            if w[4].strip().lower() == "number" and w[0] < 260 \
                    and abs(w[1] - qw[1]) < 40.0:
                header_pair = True
                break
    if anchor is None and borders:
        anchor = min(b[2] for b in borders)
    if anchor is None:
        anchor = fallback_anchor   # paper-level modal label x0 (continuation
        # pages without headers/rules, e.g. wph15 2025-10 MS p7)
    hosts = bool(borders) or header_pair
    out = []
    if anchor is not None:
        # low side -14 (not the v2 -10): mathematics-2018 templates draw the
        # label column LEFT of the table's leftmost rule on some continuation
        # pages (wme01 2025-06 p12: labels x0=85.1, rules x0=96.4 — the -10
        # window missed the bare '5' by 1.3pt); leftmost-on-line + hosts +
        # the DP run gates still protect the column.
        # Task 44 ratification: the absolute sanity clamp drops 20 -> 10 —
        # wst02 2024-10 prints its label column at x0=15.4 (q4) with the
        # 'Question' header at x0=5, so anchor-14 went below the old 20
        # clamp; the DP run gates still protect the column.
        # Task 46 marker-chain route: mode 'legacy24' widens the low side
        # -14 -> -24 (legacy continued-table first-row labels sit 14.1-21.3pt
        # left of the anchor; measured 2013-2018 4PH0 MS).
        lo = max(10.0, anchor - (24.0 if mode == "legacy24" else 14.0))
        hi = anchor + (47.0 if "headerrow" in _modes else 45.0)
        xhi = anchor + 130.0
        for w in words:
            x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
            t = t.strip()
            if not (lo <= x0 <= hi and x1 <= xhi):
                continue
            # Task 44: fused part rows print '+' between part groups
            # ('7(a)(i)+(ii)', wfm02 2025-01) — layout, not content;
            # normalize so the existing grammars match
            tn = re.sub(r"\)\s*\+\s*\(", ")(", t)
            m = RE_MS_LABEL_SCI.match(tn)
            if m:
                q = int(m.group(1))
            elif hosts and (_leftmost_on_line(words, w)
                            or ("headerrow" in _modes
                                and _on_header_baseline(qwords, w))):
                m2 = RE_MS_LABEL_DOT.match(tn)
                if not m2:
                    continue
                q = int(m2.group(1))
            else:
                continue
            if q == 0 or q > 60:
                continue
            out.append((q, y0, x0, x1))
    if "sizefloor10" in _modes:
        # Wave K K1a: covering-span size floor 10.0 (the 2020-11 + 2025-06
        # page-footer pair prints 9.0 inside the label window; real labels
        # 11.04/10.02). Words without a covering span keep the default
        # admission (the filter only drops a MEASURED sub-10.0 span).
        spans = spans_of(pv)
        keep = []
        for (q, y0, x0, x1) in out:
            cx, cy = (x0 + x1) / 2.0, y0 + 4.0
            size = None
            for sp in spans:
                bx0, by0, bx1, by1 = sp["bbox"]
                if (bx0 - 0.5 <= cx <= bx1 + 0.5
                        and by0 - 0.5 <= cy <= by1 + 0.5):
                    size = sp["size"]
                    break
            if size is not None and size < 10.0:
                continue
            keep.append((q, y0, x0, x1))
        out = keep
    return out


def _on_header_baseline(qwords, w):
    """Task-46 Wave K headerrow helper: the word shares its baseline with a
    capital 'Question' header word (same y0 within 2pt)."""
    return any(abs(qw[1] - w[1]) < 2.0 for qw in qwords)


def _ms_hosts_table(pv):
    """A page hosts a question table when it carries wide table rules or the
    capital 'Question' + 'number'/'Number' header pair (stacked or same
    line, both in the left band). Lowercase body-text 'question' does NOT
    count (wph11 2019-01 p4 guidance page fired the loose check)."""
    if ms_borders(pv):
        return True
    qs = [w for w in words_of(pv)
          if w[4].strip() == "Question" and w[0] < 150]
    if not qs:
        return False
    ns = [w for w in words_of(pv)
          if w[4].strip().lower() == "number" and w[0] < 150]
    for q in qs:
        for n in ns:
            if abs(q[1] - n[1]) < 40.0:
                return True
    return False


def _leftmost_on_line(words, w):
    """v2 rule: no other word starts left of this one on roughly the same
    baseline (0.6 x height tolerance)."""
    x0, y0, x1, y1 = w[0], w[1], w[2], w[3]
    for o in words:
        if o is w:
            continue
        if abs(o[1] - y0) < (y1 - y0) * 0.6 and o[0] < x0 - 1:
            return False
    return True


def ms_dp_chain(all_markers):
    cands = []
    for pno, ms in all_markers.items():
        for (q, y0, x0, x1) in ms:
            cands.append((pno, y0, q, x0))
    cands.sort(key=lambda c: (c[0], c[1]))
    n = len(cands)
    if n == 0:
        return []
    dp = [1] * n
    prev = [-1] * n
    for i in range(n):
        for j in range(i):
            if cands[j][2] < cands[i][2] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                prev[i] = j
    maxdp = max(dp)
    # Task 44 tie-break: among equal-length chain ends prefer the smallest
    # question number, then the LATEST position. The DP is length-only, so
    # an on-column ghost digit reached earlier in the document used to win
    # the tie and invalidate the run (wma12 2023-10 S10-subscript '10'@p17
    # vs real '10.(i)(a)'@p21; wma13 2024-10 table '40' vs real '9'@p23;
    # wfm01 2020-10 work-digit '9'@p18 vs real '8(i)'@p21; wfm03 2021-10
    # discriminant '36' vs real '8(a)'@p23; wma14-01A '20' vs real '10'@p29;
    # wme02-01A 2026 '23' vs real '7(a)'@p16).
    end = min((i for i in range(n) if dp[i] == maxdp),
              key=lambda i: (cands[i][2], -cands[i][0], -cands[i][1]))
    chain = []
    while end != -1:
        chain.append(cands[end])
        end = prev[end]
    chain.reverse()
    return chain


def _absorb_window(pool, chain):
    """Absorb candidates inside a run's window (same-q repeats of
    part-labelled rows and in-table strays between the chain's first and
    last marker). Mutates pool in place."""
    p0, y0f = chain[0][0], chain[0][1]
    p1, y1l = chain[-1][0], chain[-1][1]
    qmax = max(c[3] if len(c) == 6 else c[2] for c in chain)
    for p in list(pool):
        keep = []
        for c in pool[p]:
            q, y0 = c[0], c[1]
            after = (p > p0) or (p == p0 and y0 >= y0f - 0.5)
            before = (p < p1) or (p == p1 and y0 <= y1l + 0.5)
            if after and before and 1 <= q <= qmax:
                continue   # absorbed by this run
            keep.append(c)
        pool[p] = keep


def _q_of(c):
    return c[3] if len(c) == 6 else c[2]


def _dp_runs(per_page, dp_fn, tag, expected_runs=None):
    """Decompose marker candidates into maximal strictly-increasing DP runs
    (section-restart support: 2026 01A variants number both sections 1..n).

    Each run must be exactly 1..n. Candidates covered by a run — same-q
    repeats of part-labelled rows (mode-A '1(a)(i)' tables) and in-table
    strays between the run's first and last marker — are absorbed; leftovers
    on pages before the first run's first page (front-matter guidance
    numbering) are dropped.

    expected_runs: the OTHER side's run structure ([n1, n2, ...] per-run
    maxima, None = unknown). The runs must form a PREFIX of the expected
    structure (fewer runs is legitimate: some 01A MS PDFs cover only
    section A — v2 shipped the same scope; a shorter run that is not
    exactly 1..n still fails). Extra runs beyond the expected structure
    are artifacts and fail the dir.

    expected_runs=None (math-lane '(Total N marks)' footers carry no
    numbers, so no QP structure is derivable): a chain that CONTIGUOUSLY
    extends the last run (k+1, k+2, ...) merges into it (the run window
    ends at the chain's last marker; same-q repeat rows printed below it
    on continuation pages were left in the pool); beyond-window same-q
    repeats (q <= last run max) are absorbed once and the DP retried —
    genuine section restarts chain as their own 1..n run before this
    branch is ever reached; anything else refuses (strict, unchanged)."""
    pool = {p: list(v) for p, v in per_page.items()}
    runs = []
    first_page = None
    while any(pool.values()):
        chain = dp_fn(pool)
        if not chain:
            if expected_runs is None:
                raise TrimError(f"{tag}: unmatched marker candidates remain "
                                f"(first: {sorted((p, c) for p, ms in pool.items() for c in ms)[:4]})")
            break
        qs = [_q_of(c) for c in chain]
        if qs != list(range(1, len(qs) + 1)):
            # contiguous-extension prefix merge (both expected modes): a
            # leftover chain led by k+1, k+2, ... extends the last run;
            # trailing strays inside the same chain stay pooled
            if runs:
                last = runs[-1]
                lmax = max(_q_of(c) for c in last)
                # Task 44 position gate: a contiguous extension must start
                # AFTER the run's last marker — an earlier on-column ghost
                # (wma11 2021-01 '10'@p17 with run end p22, wma14 2025-01
                # '10'@p7 with run end p25) must not merge into the run
                lp, ly = last[-1][0], last[-1][1]
                starts_after = ((chain[0][0] > lp) or
                                (chain[0][0] == lp and chain[0][1] > ly))
                m = 0
                if starts_after:
                    while m < len(qs) and qs[m] == lmax + 1 + m:
                        m += 1
                if m:
                    runs[-1] = last + chain[:m]
                    _absorb_window(pool, chain[:m])
                    continue
            if expected_runs is None:
                # no expected structure: beyond-window same-q repeats
                # (q <= last run max) are absorbed once and the DP retried;
                # anything else refuses (strict)
                if not runs:
                    raise TrimError(f"{tag} marker run not 1..N: {qs[:12]}")
                removed = False
                pend = (last[-1][0], last[-1][1])
                pstart = (last[0][0], last[0][1])
                for p in list(pool):
                    keep = []
                    for c in pool[p]:
                        pos = (p, c[1])
                        # pool candidates are MARKER-format tuples: q is
                        # c[0] (the DP-format accessor _q_of does not apply
                        # here — latent original bug: it read x0/y1, so the
                        # beyond-window absorb never fired)
                        if pos > pend and c[0] <= lmax:
                            removed = True   # beyond-window same-q repeat
                            continue
                        # Task 44: leftovers INSIDE a settled 1..n run's
                        # span are strictly dominated (the DP would have
                        # chained them had they extended it): work-digit
                        # ghosts like wfm01 2020-10 '9'@p18 or wma12
                        # 2019-06 '27'@p16 — absorb and retry
                        if pstart <= pos <= pend:
                            removed = True
                            continue
                        keep.append(c)
                    pool[p] = keep
                if removed:
                    continue
                raise TrimError(f"{tag} marker run not 1..N: {qs[:12]}")
            # expected_runs is not None — trailing-stray trim: the DP
            # maximizes length, so ONE on-column stray above the last real
            # marker (wdm11 2023-01 '11' on p17, wma11 2025-10 '12' on p30)
            # extends the chain past 1..n and invalidates it whole. Trim the
            # chain to its longest 1..k prefix — the stray tail stays in the
            # pool for the leftover absorber, and the run-max check against
            # expected_runs still catches under-detection. When the expected
            # structure is already met, stop here (leftovers handled below).
            if len(runs) >= len(expected_runs):
                break
            k = 0
            while k < len(qs) and qs[k] == k + 1:
                k += 1
            if not k:
                break   # chain starts with a stray — repeats/strays path
            chain = chain[:k]
            qs = qs[:k]
        elif len(runs) >= (len(expected_runs) if expected_runs is not None
                           else len(runs) + 1):
            # a full 1..n chain beyond the expected structure (or any full
            # chain with no expected structure after the first — math-form
            # papers have no sections) — stop, leftovers handled below
            break
        if first_page is None:
            first_page = chain[0][0]
        runs.append(chain)
        _absorb_window(pool, chain)
        for p in list(pool):
            if p < first_page:
                pool[p] = []
    # leftovers after the expected structure is met: same-q repeats and
    # off-column strays are absorbed; on-column impossible values refuse
    if expected_runs is not None:
        if len(runs) > len(expected_runs):
            raise TrimError(f"{tag}: {len(runs)} marker runs vs {len(expected_runs)} "
                            f"expected (other side's structure)")
        for r, want in zip(runs, expected_runs):
            got = max(c[3] if len(c) == 6 else c[2] for c in r)
            if got != want:
                raise TrimError(f"{tag}: run max {got} != expected {want}")
    if pool and any(pool.values()):
        if not runs:
            raise TrimError(f"{tag}: no valid 1..N marker run but candidates "
                            f"remain (detection failure)")
        # prefix check already passed: absorb every leftover (same-q repeat
        # rows, off-column strays, answer values sharing the label column
        # like the '29 000 to 30 000' ghost). Under-detection is caught by
        # the run-max check above, not here.
    return runs


def ms_total_rows(pv, borders):
    """Row indices whose content is the question's 'Total N marks' line.
    The Total label lives in the last table column (x > 600pt) — anchoring
    there avoids false hits from the words total/marks inside answers."""
    import bisect
    ys = [b[0] for b in borders]
    rows = set()
    seen = {}
    for w in words_of(pv):
        t = w[4].strip().lower()
        if t in ("total", "marks") and w[0] > 600:
            i = bisect.bisect_right(ys, w[1]) - 1
            if i >= 0:
                seen.setdefault(i, set()).add(t)
    for i, ts in seen.items():
        if {"total", "marks"} <= ts:
            rows.add(i)
    return rows


def _plan_msocr(doc, expected_max):
    """Wave L K10 (addendum 39 ratified): find label-less content rows and
    plan synthetic labels. Missing numbers = the ascending set difference
    vs the QP-derived expected max; carrier pages = label-less
    'Question'-headed table pages between labeled pages; the synthetic
    label sits at the label-column position (modal offset vs the page's
    own Question anchor across labeled pages, first content row below the
    header per the page's top borders). Verbatim from the probe reference
    (scripts/waveL_patches.py K10 _plan_msocr)."""
    plan = {}
    n = len(doc)
    labeled = set()
    page_rows = {}
    for p in range(n):
        pv = page_view(doc[p])
        ws = words_of(pv)
        qw = [w for w in ws
              if w[4].strip() == "Question" and 20 <= w[0] < 260]
        lab = [w for w in ws
               if re.match(r"^\d{1,2}", w[4].strip())
               and w[0] < 120 and w[4].strip().split("(")[0].isdigit()]
        # labels: standalone digits (or digit(...) forms) at the
        # label column
        labs = []
        for w in ws:
            t = w[4].strip()
            m = re.match(r"^(\d{1,2})(?:\([a-zivx0-9]+\))?$", t)
            if m and w[0] < 120:
                labs.append((p, int(m.group(1)), w[0], w[1]))
        page_rows[p] = (qw, labs, ws)
        for (_, q, _x, _y) in labs:
            labeled.add(q)
    if expected_max is None:
        return plan
    missing = [q for q in range(1, expected_max + 1)
               if q not in labeled]
    if not missing:
        return plan
    # carrier pages: no labels at all, has a Question header word,
    # sits between labeled pages
    carriers = []
    for p in range(n):
        qw, labs, ws = page_rows[p]
        if labs or not qw:
            continue
        prev_lab = next(((pp, qq) for pp in range(p - 1, -1, -1)
                         for qq in [page_rows[pp][1]] if qq), None)
        if prev_lab is None:
            continue
        carriers.append(p)
    for q, p in zip(missing, carriers):
        pv = page_view(doc[p])
        ws = words_of(pv)
        b = ms_borders(pv)
        qw = page_rows[p][0]
        qy = min(w[1] for w in qw)
        anchor = min(qw, key=lambda w: w[0])[0]
        # label x: modal label x0 across labeled pages (offset vs
        # their own Question words), applied to this page's anchor
        offs = []
        for pp in range(n):
            _qw, labs_, _ws = page_rows[pp]
            if not labs_:
                continue
            _qwp = page_rows[pp][0]
            if not _qwp:
                continue
            ax = min(w[0] for w in _qwp)
            lx = min(l[2] for l in labs_ if l[0] == pp)
            offs.append(lx - ax)
        off = sorted(offs)[len(offs) // 2] if offs else 0.0
        lx = anchor + off
        # label y: top of the first content row below the header
        # row (the row whose top border sits below qy + 6)
        ys = [bb[0] for bb in b]
        import bisect
        i = bisect.bisect_right(ys, qy + 6.0)
        ly = ys[i] + 2.0 if i < len(ys) else qy + 20.0
        plan[p] = [(lx, ly, lx + 12.0, ly + 11.0, str(q))]
    return plan


def _render_ms_msocr(doc, paper_meta, expected_runs):
    """Wave L K10 (addendum 39 ratified): synthesize the missing MS label
    words (label cells EMPTY in the official export's text layer — the
    2025-06/4WM2H-01 q19 defect) so the frozen markers/borders/block
    machinery chains 1..N unchanged. The synthetic label exists in the
    word map only — never as ink (the rendered crops stay faithful to
    the source). Markers run on the STANDARD task44 mode — the synthesis
    did the work; the frozen gates judge the merged word map. Verbatim
    mechanics from the probe reference (scripts/waveL_patches.py K10
    render_ms_msocr)."""
    plan = _plan_msocr(doc, max(expected_runs) if expected_runs
                       else None)
    if plan:
        # replacement word maps: real text words + synthetic labels
        pages = {}
        for p, syn in plan.items():
            real = [(w[0], w[1], w[2], w[3], w[4])
                    for w in doc[p].get_text("words")]
            pages[p] = {"words": real + syn, "lines": []}
        attach_ocr_text(doc, pages)
    try:
        return render_ms(doc, paper_meta, expected_runs=expected_runs,
                         ms_marker_mode="task44")
    finally:
        detach_ocr_text(doc)


def render_ms(doc, paper_meta, expected_runs=None, ms_marker_mode="task44"):
    if ms_marker_mode == "taskheader":
        # Wave L K2 (addendum 39 ratified): the 4IT1-02 task-structured
        # MS blocks come from the total-row-driven plan (ground truth —
        # the total rows survive the 2021-11 mislabeled header, the
        # 2023-06 B3a+B3b split, the 2019-06 'Total mark(s) for'
        # variants); expected_runs=None — the QP-derived cap would
        # filter the 2024-06 7th MS block. See _render_ms_taskheader.
        return _render_ms_taskheader(doc, paper_meta)
    if ms_marker_mode == "msocr":
        # Wave L K10 (addendum 39 ratified): the 2025-06/4WM2H-01 q19
        # label cell is EMPTY in the official export's text layer — the
        # synthetic label is injected via attach_ocr_text and the frozen
        # markers/borders/block machinery runs unchanged on the merged
        # word map. See _render_ms_msocr.
        return _render_ms_msocr(doc, paper_meta, expected_runs)
    rows, files = [], {}
    files_meta = []
    n_pages = len(doc)

    # paper-level modal label anchor: continuation pages without header or
    # rules reuse the modal label-column x0 of the anchored pages
    from collections import Counter as _C
    _anchors = []
    for p in range(n_pages):
        _pv = page_view(doc[p])
        _w = words_of(_pv)
        _qw = [w for w in _w if w[4].strip() == "Question" and 20 <= w[0] < 260]
        if _qw:
            _anchors.append(min(_qw, key=lambda w: w[0])[0])
        else:
            _b = ms_borders(_pv)
            if _b:
                _anchors.append(min(b[2] for b in _b))
    fallback_anchor = None
    if _anchors:
        fallback_anchor = _C(round(a) for a in _anchors).most_common(1)[0][0]
    per_page = {p: ms_markers(page_view(doc[p]), fallback_anchor=fallback_anchor,
                              mode=ms_marker_mode)
                for p in range(n_pages)}
    if expected_runs is not None:
        # Task 44: with a QP-verified expected structure (printed numbered
        # footers, or anonymous footers whose count equals the QP DP run
        # maxima — cross-checked in QA), on-column candidates ABOVE the
        # expected maximum are table/answer values that can only poison
        # the DP (wme02 '24/25' mass ratios and '10/18/59', wfm02-01A
        # stacked-fraction '11/16', wdm11 ghost '8', wme01 2024-10 '8')
        cap = max(expected_runs)
        per_page = {p: [c for c in v if c[0] <= cap]
                    for p, v in per_page.items()}
    ms_modes = ms_marker_mode.split("+")
    if "qsort" in ms_modes:
        # Wave K K1c: the 2020-11/2022-06 4CP0 MS layouts are NON-MONOTONIC
        # in document order (algorithm tables first: 1(a,b,d), 3, 5;
        # code-example tables later: 1(c), 2, 4, 6), so the
        # strictly-increasing document-order 1..N run is structurally
        # impossible. Select each question's FIRST-occurrence marker, the
        # q set must be exactly 1..N (== max(expected) when expected runs
        # are known), drive the render from the selected markers in
        # document order (marker_by_page / open_at_page are
        # document-ordered by construction; first marker page = min over
        # the selection, so pre-first content pages keep their rows).
        sel = {}
        for _p in sorted(per_page):
            for _c in per_page[_p]:
                if _c[0] not in sel:
                    # store in the DP chain-tuple format (page, y0, q, x0)
                    sel[_c[0]] = (_p, _c[1], _c[0], _c[2])
        _qs = sorted(sel)
        _want = max(expected_runs) if expected_runs else None
        if _qs != list(range(1, len(_qs) + 1)) or (
                _want is not None and _qs[-1] != _want):
            raise TrimError(
                f"MS qsort: question set {_qs[:12]} != 1..N"
                + (f" (expected max {_want})" if _want else ""))
        all_marks = [sel[_q] for _q in _qs]
        runs = [all_marks]
        first_marker_page = min(_c[0] for _c in all_marks)
    elif "booklet" in ms_modes:
        # Wave K K5 (MS side): the booklet MS repeats the section
        # structure (Section A's q1 table, then Section B restarts 1..13)
        # — doc-order decomposition with restart-at-1; the booklet MS may
        # renumber GLOBALLY (2023-01/4ET1-01 MS: one continuous 1..13 run
        # covering both sections — single-run acceptance with the run
        # count/N recorded for the QA marks gate); multi-run layouts
        # match the expected structure as a multiset ordered by run max
        # (the MS may print the sections in a different order than the
        # QP footers list them).
        _doc = []
        for _p in sorted(per_page):
            for _c in sorted(per_page[_p], key=lambda z: z[1]):
                _doc.append((_p, _c[1], _c[0], _c[2]))
        _runs_c = []
        _cur = []
        for _c in _doc:
            if _cur and _c[2] == 1:
                _runs_c.append(_cur)
                _cur = []
            _cur.append(_c)
        if _cur:
            _runs_c.append(_cur)
        for _r in _runs_c:
            _qs = [c[2] for c in _r]
            if _qs != list(range(1, len(_qs) + 1)):
                raise TrimError(f"MS booklet run not 1..N: {_qs[:12]}")
        if expected_runs is not None:
            _gotmax = [max(c[2] for c in r) for r in _runs_c]
            if len(_runs_c) == 1 and len(_runs_c[0]) > 1:
                # booklet MS renumbers globally: one continuous 1..N run
                runs = _runs_c
            else:
                if len(_runs_c) != len(expected_runs):
                    raise TrimError(f"MS booklet: {len(_runs_c)} runs vs "
                                    f"{len(expected_runs)} expected")
                if _gotmax != sorted(expected_runs):
                    raise TrimError(f"MS booklet: run maxima {_gotmax} != "
                                    f"expected {sorted(expected_runs)}")
                _bymax = {}
                for r, m in zip(sorted(_runs_c,
                                       key=lambda r: max(c[2] for c in r)),
                                sorted(expected_runs)):
                    _bymax[m] = r
                runs = [_bymax[w] for w in expected_runs]
        else:
            runs = sorted(_runs_c, key=lambda r: max(c[2] for c in r))
        all_marks = [c for run in runs for c in run]
        first_marker_page = min(c[0] for c in all_marks)
    else:
        runs = _dp_runs(per_page, ms_dp_chain, "MS", expected_runs=expected_runs)
        all_marks = [c for run in runs for c in run]
        first_marker_page = all_marks[0][0]
    marker_by_page = {}
    for (pno, y0, q, _x0) in all_marks:
        marker_by_page.setdefault(pno, []).append((q, y0))

    # borders per page
    borders_by_page = {p: ms_borders(page_view(doc[p])) for p in range(n_pages)}

    open_q = 0
    open_at_page = {}
    for p in range(n_pages):
        open_at_page[p] = open_q
        for (q, y0) in marker_by_page.get(p, []):
            open_q = q

    rendered_windows = []   # track (page, y0px, y1px) to split cont zones

    for p in range(n_pages):
        page = doc[p]
        pno = p + 1
        borders = borders_by_page[p]
        markers = sorted(marker_by_page.get(p, []), key=lambda t: t[1])

        if pno < first_marker_page or (not markers and open_at_page[p] == 0):
            # cover / front-matter page row
            data = page_png(page)
            files_meta.append(("page", pno, None, f"ms_p{pno:02d}.png", data, None))
            continue

        arr = render_page(page)
        H, W = arr.shape[0], arr.shape[1]
        g = gray(arr)
        ink_mask_full = g < INK_THR

        # marker row lookup: row [B_i, B_{i+1}) containing the marker word y0
        def row_index(y):
            import bisect
            ys = [b[0] for b in borders]
            i = bisect.bisect_right(ys, y) - 1
            return i

        blocks = []   # (q, top_border_idx, next_marker_border_idx, cut_y0)
        # Task 44 borderless-tail classification: a chain marker printed
        # BELOW the last table rule (or on a rule-less page) has no row
        # band — the borderless-tail renderer crops [label top-8, next
        # label top-8 | page bottom-2] instead (wma13 2025-06 01A q2/q3,
        # wfm01 2026-06 01A q1). Markers CLEARLY ABOVE the first rule
        # (>3pt — the established sub-2pt header-row pokes keep their
        # first-band mapping) are also borderless (wma11 2021-01 q9 label
        # 296pt above the only detected rule)
        bless_flags = []
        for i, (q, my0) in enumerate(markers):
            bless_flags.append(
                (not borders) or (my0 > borders[-1][1]) or
                (my0 < borders[0][0] - 3.0))
        for i, (q, my0) in enumerate(markers):
            if bless_flags[i]:
                continue
            # a marker may sit a hair ABOVE the first detected rule (the
            # label baseline pokes over the header row's bottom border,
            # wme02 2023-01 '1'@71.2 vs rule@72.0; wfm03 2021-06 '4'@27.3
            # vs rule@28.3) — its band is the table's first row
            ri = max(0, row_index(my0))
            cut_y0 = None
            if i + 1 < len(markers):
                nri = row_index(markers[i + 1][1])
                # stacked labels: two chain markers inside ONE border band
                # (the table's row separator between them is narrower than
                # the border gate) — the earlier question's block is cut at
                # the next marker's label top (wme02 2019-01 p8: '3'@139.7
                # and '4'@156.6 share the 138.2..174.7 band)
                if nri == ri:
                    cut_y0 = markers[i + 1][1]
                    nri = ri + 1
            else:
                nri = len(borders) - 1   # until last border (table end)
            blocks.append((q, ri, nri, cut_y0))

        # vertical border x bands for blank-row detection (verticals are
        # drawn as many short ~0.5pt fill segments)
        vbands = []
        for d in page.get_drawings():
            if d["type"] == "f":
                r = d["rect"]
                if r.width <= 2.5 and r.height <= 3.0:
                    vbands.append((r.x0, r.x1))
        def in_vband(x0pt, x1pt):
            xc = (x0pt + x1pt) / 2.0
            for (a, b) in vbands:
                if a - 0.45 <= xc <= b + 0.45:
                    return True
            return False

        # leading cont zone: rows above first marker row; a total-marks row
        # of the open question caps the zone (its line is excluded, like QP
        # footers)
        total_rows = ms_total_rows(page_view(page), borders)
        if markers:
            if not borders:
                # Task 44: rule-less marker page — borderless-tail renderer
                # handles the blocks; the cont zone ends at the first label
                zone = (0.0, max(0.0, markers[0][1] - 8.0))
            elif bless_flags[0]:
                # first marker sits below the last rule: the open question's
                # cont zone extends to its region top (a total-marks row
                # above still caps the zone, line excluded)
                zone_top = markers[0][1] - 8.0
                for tr in sorted(total_rows):
                    if borders[tr][0] < zone_top:
                        zone_top = borders[tr][0]
                        break
                zone = (0.0, max(0.0, zone_top))
            else:
                first_ri = blocks[0][1]
                cap_ri = first_ri
                for tr in sorted(total_rows):
                    if tr < first_ri:
                        cap_ri = min(cap_ri, tr)
                        break
                zone_top_px = (int(math.floor(borders[cap_ri][0] * K)) - 1
                               if cap_ri < len(borders) else 0)
                zone = (0.0, zone_top_px / K)
        else:
            zone = (0.0, page.rect.height - 2.0)
        # cont crop: ink bbox of zone +/- 10px
        if open_at_page[p]:
            zy0px = int(math.floor(zone[0] * K))
            zy1px = int(math.ceil(zone[1] * K))
            sub = arr[zy0px:zy1px, :, :]
            bb = ink_bbox(sub)
            if bb is not None:
                bx0, by0, bx1, by1 = bb
                crop = sub[max(0, by0 - PAD_PX):by1 + PAD_PX,
                           max(0, bx0 - PAD_PX):bx1 + PAD_PX, :]
                bbox_pt = [round(zone[0], 1), round(zone[1], 1)]
                files_meta.append(("question-crop", pno,
                                   (open_at_page[p], True, bbox_pt, None),
                                   f"ms_q{open_at_page[p]:02d}_p{pno:02d}_cont.png",
                                   crop, None))

        for (q, ri, nri, cut_y0) in blocks:
            top_b = borders[ri]
            # block bottom = the question's OWN total-marks row top border
            # (the LAST total row inside the block span — an earlier total
            # row inside the span belongs to the previous question, gold
            # q24_p20 keeps it inside the crop); fallback: last content row
            # Task-46 addendum-36 Wave K instrumentation (K7, single
            # line): a question's own total row is searched strictly BELOW
            # the marker row. Inert on healthy dirs BY CONSTRUCTION — a
            # healthy total row always sits strictly below its marker row;
            # the equality case (2017-06/4HB0-01 q7: the table header
            # merges with the answer + total band, the header's 'Marks'
            # word marks the merged band as the q7 total row, stop_ri==ri)
            # rendered an empty block under the frozen range and refused
            # by the under-render guard. When no total row exists below,
            # the existing last-inked fallback bottoms the block at the
            # band's bottom border (line excluded).
            own_totals = [r for r in range(ri + 1, nri) if r in total_rows]
            stop_ri = own_totals[-1] if own_totals else None
            last_inked_ri = None
            for r in range(ri, nri):
                ry_top = borders[r][1] + 0.3
                ry_bot = borders[r + 1][0] - 0.3 if r + 1 < len(borders) else page.rect.height
                py0 = int(math.ceil(ry_top * K))
                py1 = int(math.floor(ry_bot * K))
                if py1 <= py0:
                    continue
                strip = ink_mask_full[py0:py1, :]
                cols = np.where(strip.any(axis=0))[0]
                content = False
                for c in cols:
                    xpt0 = c / K
                    xpt1 = (c + 1) / K
                    if not in_vband(xpt0, xpt1):
                        content = True
                        break
                if content:
                    last_inked_ri = r
            if last_inked_ri is None and stop_ri is None:
                continue
            if stop_ri is not None:
                # block ends at its total-marks row (line excluded)
                bottom_b = borders[stop_ri]
            else:
                bottom_b = borders[last_inked_ri + 1] if last_inked_ri + 1 < len(borders) else None
            if bottom_b is None:
                continue
            interior = [b for b in borders if top_b[0] < b[0] < bottom_b[0]]
            y0px = int(math.floor(top_b[0] * K)) - 1
            # single-row blocks cut at the bottom border's first pixel row;
            # multi-row blocks leave one blank row above it (gold-verified)
            y1px = int(math.floor(bottom_b[0] * K)) - (0 if not interior else 1)
            if cut_y0 is not None:
                y1px = min(y1px, int(math.floor(cut_y0 * K)))
            if y1px <= y0px:
                continue
            sub = arr[y0px:y1px, :, :]
            bb = ink_bbox(sub)
            if bb is None:
                continue
            bx0, by0, bx1, by1 = bb
            crop = sub[:, max(0, bx0 - PAD_PX):bx1 + PAD_PX, :]
            bbox_pt = [round(top_b[0] - (top_b[1] - top_b[0]), 1),
                       round(bottom_b[0] - (bottom_b[1] - bottom_b[0]), 1)]
            files_meta.append(("question-crop", pno, (q, False, bbox_pt, None),
                               f"ms_q{q:02d}_p{pno:02d}.png", crop, None))

        # Task 44 borderless-tail blocks: chain markers printed BELOW the
        # last table rule (or on rule-less pages). Region = [label top-8
        # (never above the last rule's bottom edge), next label top-8 |
        # page bottom-2]; crop = ink bbox +/- 10px inside the region.
        for i, (q, my0) in enumerate(markers):
            if not bless_flags[i]:
                continue
            top_pt = my0 - 8.0
            if not borders:
                top_pt = max(top_pt, 2.0)
            elif my0 > borders[-1][1]:
                # below the last rule: never reach above the rule's bottom
                # edge (the tabled blocks above own that ink)
                top_pt = max(top_pt, borders[-1][1])
            # clearly above the first rule: no clamp — nothing above the
            # marker belongs to this block but the cont zone above it
            nxt = next((m[1] for m in markers[i + 1:]), None)
            bot_pt = ((nxt - 8.0) if nxt is not None
                      else (page.rect.height - 2.0))
            ry0px = max(0, int(math.floor(top_pt * K)))
            ry1px = min(arr.shape[0], int(math.ceil(bot_pt * K)))
            if ry1px <= ry0px:
                continue
            sub = arr[ry0px:ry1px, :, :]
            bb = ink_bbox(sub)
            if bb is None:
                continue
            bx0, by0, bx1, by1 = bb
            crop = sub[max(0, by0 - PAD_PX):by1 + PAD_PX,
                       max(0, bx0 - PAD_PX):bx1 + PAD_PX, :]
            bbox_pt = [round(top_pt, 1), round(bot_pt, 1)]
            files_meta.append(("question-crop", pno,
                               (q, False, bbox_pt, None),
                               f"ms_q{q:02d}_p{pno:02d}.png", crop, None))

    # under-render guard: every chain question must emit at least one row
    # (marker present but block dropped = silent content loss — refuse the
    # dir rather than ship a partial question; the borderless-tail renderer
    # above resolves the below-last-rule label class, Task 44 ratified)
    _emitted = set()
    for (_k, _p, pl, _n, _a, _x) in files_meta:
        if pl is not None:
            _emitted.add(pl[0])
    for run in runs:
        for c in run:
            if _q_of(c) not in _emitted:
                raise TrimError(f"MS q{_q_of(c)}: chain marker rendered no "
                                f"rows (under-render guard)")

    for (kind, pno, payload, name, arr, _x) in files_meta:
        data = arr if isinstance(arr, bytes) else png_bytes(arr)
        files[name] = data
        if isinstance(arr, bytes):
            im = Image.open(io.BytesIO(data))
            w, h = im.size
        else:
            h, w = arr.shape[0], arr.shape[1]
        row = {
            "url": None, "kind": "ms", "qid": None, "event_key": None,
            "page": pno, "paper_ref": paper_meta["paper_ref"],
            "parsed": dict(paper_meta["parsed"]), "topics": None,
            "mcq_answer": None, "src_qid": None,
            "sha256": sha256_bytes(data), "bytes": len(data),
            "width": int(w), "height": int(h), "format": "PNG",
            "file": f"ms/{name}",
            "render": {"render_kind": kind, "questions": [],
                       "source_pdf": paper_meta["source_pdf"], "tool": TOOL_STR},
            "src": paper_meta["src"],
        }
        if payload is not None:
            q, cont, bbox_pt, marks = payload
            parsed_q = dict(paper_meta["parsed"])
            parsed_q["question"] = str(q)
            row["parsed"] = parsed_q
            qentry = {"q": q, "cont": cont, "trim": "v3", "bbox": bbox_pt}
            if marks is not None:
                qentry["marks"] = marks
            row["render"]["questions"] = [qentry]
        rows.append(row)
    return rows, files


# ========================================================= session driver ==
MONTH_SEASON = {"01": "January", "06": "Summer", "10": "October", "11": "November"}


def paper_meta_from(manifest, sides, shas, repo_head, repo_dir,
                    session, paper_code):
    season = MONTH_SEASON.get(session.split("-")[1], session.split("-")[1])
    year = int(session.split("-")[0])
    paper_ref = f"{manifest['paper']['official_reference']}_{season}_{year}"
    syllabus = manifest["paper"].get("unit_code") or "4MA1"

    def meta(kind, sha, blen):
        return {"url": None, "sha256": sha, "bytes": blen, "note": NOTE_STR}
    out = {
        "paper_ref": paper_ref,
        "parsed_base": {"syllabus": syllabus, "paper": paper_code,
                        "season": season, "year": year, "question": None},
    }
    for tag in sides:
        out[tag] = meta(tag, shas[tag][0], shas[tag][1])
    return out


def render_session(qp_path, ms_path, manifest, session, paper_code,
                   repo_dir, head_sha, out_dir, sides=("qp", "ms"),
                   ref_check="text", body_extent_mode="modal",
                   ms_marker_mode="task44", qp_text_source="pdf",
                   qp_scan="off", qp_marker_mode="task44"):
    """Render one paper dir -> images/INDEX.jsonl + qp/ ms/ PNGs under out_dir.

    sides: which PDFs exist for this dir ('qp', 'ms' — qp-only cancelled /
    ms-only sessions render the existing side only, mirroring the v2 wave
    scope). Self-cleaning: any pre-existing out_dir/images tree is wiped
    first so the emitted tree always equals the INDEX exactly (INDEX==tree
    contract holds across re-runs; no stale files from earlier iterations
    can survive).

    qp_text_source: 'pdf' (default — the frozen standard) or 'ocr' (the
    Task-46 broken-CMap route: tesseract-derived words/lines are attached
    for the QP's pages before rendering, see ocr_doc_text; opt-in only,
    default paths byte-identical).

    qp_scan: 'off' (default — the frozen standard) or 'raster' (the Task-46
    scan route for pure-scan QPs: the page frame synthesizes from raster
    strokes — scan_frame_rect — so sweep/markers/body-extent work without
    vector geometry, and the marker Bold requirement is waived behind the
    unchanged zone/size/regex/DP gates). Requires qp_text_source='ocr'
    (asserted) and a QP with no vector frame; default paths byte-identical.

    ref_check: 'text' (default) requires the manifest official_reference in
    pages 1-3 of the side being rendered; 'ratified' skips the literal-text
    check for dirs whose identification was operator-ratified on visual
    cover evidence (Task 44: 2019-06 WMA12-01 — scanned QP+MS covers print
    the reference but carry no text layer / split-ref wording; 2022-06
    WFM02-02 — MS cover reads 'F2 (WFM02) Paper 02').
    """
    import os
    import shutil
    if os.path.isdir(f"{out_dir}/images"):
        shutil.rmtree(f"{out_dir}/images")
    os.makedirs(f"{out_dir}/images", exist_ok=True)
    blobs, shas = {}, {}
    for tag in sides:
        b = open(qp_path if tag == "qp" else ms_path, "rb").read()
        blobs[tag] = b
        shas[tag] = (sha256_bytes(b), len(b))
    # manifest verification
    for m in manifest["materials"]:
        p = m["path"]
        if p == "qp.pdf" and "qp" in sides:
            assert m["sha256"] == shas["qp"][0], "qp.pdf sha mismatch vs manifest"
            assert m["size_bytes"] == shas["qp"][1]
        if p == "ms.pdf" and "ms" in sides:
            assert m["sha256"] == shas["ms"][0], "ms.pdf sha mismatch vs manifest"
            assert m["size_bytes"] == shas["ms"][1]

    meta = paper_meta_from(manifest, sides, shas, head_sha, repo_dir,
                           session, paper_code)
    src_common = {"repo": f"syllabai-pastpapers@{head_sha[:10]}",
                  "path": repo_dir, "paper_json": None}

    # paper-reference check on pages 1-3 of the side being rendered (qp
    # preferred; ms-only sessions verify against the mark scheme, which
    # prints the paper reference in its header block)
    if ref_check == "text":
        ref_doc = fitz.open(qp_path if "qp" in sides else ms_path)
        _pages = " ".join(ref_doc[i].get_text("text")
                          for i in range(min(3, len(ref_doc))))
        if manifest["paper"]["official_reference"] not in _pages.replace("\n", " "):
            raise TrimError("page-1/2 text does not carry the paper reference")
        ref_doc.close()
    all_rows = {}
    for tag in sides:
        d = fitz.open(qp_path if tag == "qp" else ms_path)
        m = dict(meta)
        m["parsed"] = dict(meta["parsed_base"])
        paper_meta = {
            "paper_ref": meta["paper_ref"],
            "parsed": m["parsed"],
            "source_pdf": {"url": None, "sha256": meta[tag]["sha256"],
                           "bytes": meta[tag]["bytes"], "note": NOTE_STR},
            "tool": TOOL_STR,
            "src": {"repo": src_common["repo"], "path": f"{repo_dir}/{tag}.pdf",
                    "paper_json": f"wave2121_trim/{session}_{paper_code}/paper.json"},
        }
        if tag == "qp":
            if qp_scan == "raster" and qp_text_source != "ocr":
                raise ValueError("qp_scan='raster' requires qp_text_source='ocr'")
            if qp_text_source == "ocr":
                attach_ocr_text(d, ocr_doc_text(d))
            try:
                rows, files, qp_runs = render_qp(
                    d, paper_meta, return_runs=True,
                    body_extent_mode=body_extent_mode,
                    scan_mode=(qp_scan == "raster"),
                    qp_marker_mode=qp_marker_mode)
            finally:
                if qp_text_source == "ocr":
                    detach_ocr_text(d)
                detach_scan_frames(d)
            ms_expected_runs = [max(_q_of(c) for c in run)
                                for run in qp_runs]
        else:
            # expected MS run structure = the QP's footer-derived section
            # structure when the footers are numbered; the anonymous math
            # form '(Total N marks)' carries no numbers, so the QP's own
            # validated DP marker runs are the structure instead (same
            # run-max arbitration, gold-verified side); extra MS runs are
            # level-table artifacts, missing runs are detection failures;
            # ms-only dirs pass None = single 1..N chain required)
            expected = qp_footer_structure(fitz.open(qp_path)) \
                if "qp" in sides else None
            if expected is None and "qp" in sides:
                expected = ms_expected_runs
            rows, files = render_ms(d, paper_meta, expected_runs=expected,
                                    ms_marker_mode=ms_marker_mode)
        os.makedirs(f"{out_dir}/images/{tag}", exist_ok=True)
        for name, data in files.items():
            with open(f"{out_dir}/images/{tag}/{name}", "wb") as f:
                f.write(data)
        all_rows[tag] = rows
        d.close()
    rows = [r for tag in sides for r in all_rows[tag]]
    os.makedirs(f"{out_dir}/images", exist_ok=True)
    with open(f"{out_dir}/images/INDEX.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return rows
