#!/usr/bin/env python3
"""task46_36_lib_patch.py — Task-46 Wave K (addendum-36 ratified, operator
trace 1a23d0c28b379b45): transplant the 9 probe instrumentations into the
lib as NATIVE mode-gated code, from the HEAD lib blob (d0dd1a2a55 == the
af69f34c Wave I-b lib — no lib change since Wave I-b, preflight-verified).

Edits (each asserted count==1 on the blob):
  E1  K6  FOOTER_RE 'for' optional (fifth marks-token instance, pure-prefix)
  E2  K1b RE_MS_LABEL_SCI optional [Qq] prefix (part groups still REQUIRED)
  E3  K7  render_ms own-total-row strictly-below-marker (default-path edit,
          inert on healthy dirs BY CONSTRUCTION)
  E4  K8/K3/K5-qp  qp_markers modes boldwaive / oldtemplate / booklet
  E5  K9/K1a  ms_markers modes headerrow / sizefloor10 + _on_header_baseline
  E6  K1c/K5-ms  render_ms run-selection: qsort / booklet / else-verbatim
  E7  K5-qp  render_qp run-selection: booklet / else-verbatim

Output: waveJ_stage/lib_k/scripts/ (full scripts/ copy with the patched
lib). Zero repo mutation. The probe's stage-side patch sources
(scripts/wavek_patches.py, committed with addendum 36) are the reference
implementations; every branch here is their verbatim logic.
"""
import os
import shutil
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
STAGE = "/home/z/my-project/waveJ_stage/lib_k"
LIB = "scripts/pp_2121_trim_lib.py"

E1_OLD = '''FOOTER_RE = re.compile(
    r"\\(?\\s*Total for Question (\\d+)\\s*(?:is|=)\\s*(\\d+) [Mm]arks?\\)")'''
E1_NEW = '''FOOTER_RE = re.compile(
    r"\\(?\\s*Total (?:for )?Question (\\d+)\\s*(?:is|=)\\s*(\\d+) [Mm]arks?\\)")'''

E1C_OLD = '''# the literal 'Total for Question' stays case-sensitive and those lines
# carry no question number.'''
E1C_NEW = '''# the literal 'Total for Question' stays case-sensitive and those lines
# carry no question number.
# Task-46 addendum-36 Wave K generalization (FIFTH instance of the
# marks-token class, same lineage: 19 fused -> 24 connector -> 30
# \\s+/[Mm]arks? -> 33 \\s*,/\\(? -> 36 for-optional): the 2015-06/4HB0-02 q6
# footer prints '(Total Question 6 = 6 marks)' — the word 'for' is missing
# in print. Generalization: 'for ' -> (?:for )? (pure-prefix widening; the
# cover-furniture lines stay unmatched — they carry no 'Question N is|= M
# marks' tail, and the SECTION-TOTAL furniture has no 'Question' after
# 'FOR'). On every footer the frozen regex already matched, the widened
# pattern captures identically; the patched-lib inertness battery (gold
# A/B x3 + shipped-rows A/B across the trim-v3 stamp classes + task44
# refusal unchanged) re-proves byte-identity on all previously-shipped
# dirs before any Wave K placement.'''

E2_OLD = '''RE_MS_LABEL_SCI = re.compile(r"^\\*?(\\d{1,3})(?:\\([a-z0-9ivx]+\\)|[a-z])+$")'''
E2_NEW = '''RE_MS_LABEL_SCI = re.compile(r"^\\*?[Qq]?(\\d{1,3})(?:\\([a-z0-9ivx]+\\)|[a-z])+$")
# Task-46 addendum-36 Wave K generalization (pure-prefix widening): the
# 2019-06/4CP0-02 template mixes bare part labels ('2(a)', '4(a)') with
# Q-prefixed ones ('Q2(c)(i)', 'Q3(b)'); the optional [Qq] prefix admits
# the mixed spelling. Part groups stay REQUIRED, so bare 'Q3' cannot
# match; every label the frozen regex matched still matches identically.'''

E3_OLD = '''            own_totals = [r for r in range(ri, nri) if r in total_rows]'''
E3_NEW = '''            # Task-46 addendum-36 Wave K instrumentation (K7, single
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
            own_totals = [r for r in range(ri + 1, nri) if r in total_rows]'''

E4A_OLD = '''    mode='size13' (Task-46 QP instrumentation route): the size-window
    cap widens 12.6->13.5 — the 2018-01/4PH0-2P gutter digits print at
    size 13.0 (MyriadPro-Bold, x0 77.1 inside the zone, regex+bold pass)
    and missed the 12.6 cap, leaving 0 markers on 20 pages (empty DP
    chain). Every other gate unchanged (the zone already excludes the
    bottom page-number digits at x0 97.8 / y 912.6); the widening only
    admits candidates in 12.6<size<=13.5, none in any gold dir.
    Both modes: default 'task44' behavior bit-for-bit unchanged."""'''
E4A_NEW = '''    mode='size13' (Task-46 QP instrumentation route): the size-window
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
    All modes: default 'task44' behavior bit-for-bit unchanged."""'''

E4B_OLD = '''def qp_markers(pv, scan_mode=False, mode="task44"):
    """Candidate question-number markers: [(q, y0, y1, x0, x1, font)] gutter.'''
E4B_NEW = '''# Task-46 Wave K instrumentation zone params (mode-gated, addendum 36
# ratified; default 'task44' routes unchanged): 'booklet' widens the
# gutter zone high side +20 -> +65 and the x1 cap +36 -> +70; 'legacy24'
# keeps its recorded +24.
_QP_ZONE_HI = {"legacy24": 24.0, "booklet": 65.0}
_QP_X1_CAP = {"booklet": 70.0}


def qp_markers(pv, scan_mode=False, mode="task44"):
    """Candidate question-number markers: [(q, y0, y1, x0, x1, font)] gutter.'''

E4C_OLD = '''    spans = spans_of(pv)
    try:
        fr, _fw = qp_frame_rect(pv)
        zx0, zx1 = fr.x0 - 14.0, fr.x0 + (24.0 if mode == "legacy24" else 20.0)
        xx1 = fr.x0 + 36.0
        zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
    except TrimError:
        fr = None
        if scan_mode:
            try:
                fr, _fw = scan_frame_rect(pv)
            except TrimError:
                fr = None
        if fr is not None:
            zx0, zx1 = fr.x0 - 14.0, fr.x0 + (24.0 if mode == "legacy24" else 20.0)
            xx1 = fr.x0 + 36.0
            zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
        else:
            zx0, zx1, xx1, zy0, zy1 = 0.0, 90.0, 90.0, 17.0, 797.0'''
E4C_NEW = '''    spans = spans_of(pv)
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
                zx0, zx1, xx1, zy0, zy1 = 0.0, 90.0, 90.0, 17.0, 797.0'''

E4D_OLD = '''        if "Bold" not in cover["font"] and not scan_mode:
            continue
        out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1, cover["font"]))
    return out


def qp_dp_chain(all_markers):'''
E4D_NEW = '''        if ("Bold" not in cover["font"] and not scan_mode
                and mode != "boldwaive"):
            continue
        out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1, cover["font"]))
    return out


def qp_dp_chain(all_markers):'''

E5A_OLD = '''    (see _compose_vertical_digit_stacks). Both extensions stay behind the
    unchanged leftmost-on-line + hosts + regex + DP 1..N gates."""'''
E5A_NEW = '''    (see _compose_vertical_digit_stacks). Both extensions stay behind the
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
    ms_markers had no size gate. Everything else unchanged."""'''

E5B_OLD = '''        lo, hi = (max(10.0, anchor - (24.0 if mode == "legacy24" else 14.0)),
                  anchor + 45.0)'''
E5B_NEW = '''        lo = max(10.0, anchor - (24.0 if mode == "legacy24" else 14.0))
        hi = anchor + (47.0 if mode == "headerrow" else 45.0)'''

E5C_OLD = '''            elif hosts and _leftmost_on_line(words, w):'''
E5C_NEW = '''            elif hosts and (_leftmost_on_line(words, w)
                            or (mode == "headerrow"
                                and _on_header_baseline(qwords, w))):'''

E5D_OLD = '''            out.append((q, y0, x0, x1))
    return out


def _ms_hosts_table(pv):'''
E5D_NEW = '''            out.append((q, y0, x0, x1))
    if mode == "sizefloor10":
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


def _ms_hosts_table(pv):'''

E5E_OLD = '''def _ms_hosts_table(pv):'''
E5E_NEW = '''def _on_header_baseline(qwords, w):
    """Task-46 Wave K headerrow helper: the word shares its baseline with a
    capital 'Question' header word (same y0 within 2pt)."""
    return any(abs(qw[1] - w[1]) < 2.0 for qw in qwords)


def _ms_hosts_table(pv):'''

E6_OLD = '''    runs = _dp_runs(per_page, ms_dp_chain, "MS", expected_runs=expected_runs)
    all_marks = [c for run in runs for c in run]
    first_marker_page = all_marks[0][0]'''
E6_NEW = '''    if ms_marker_mode == "qsort":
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
    elif ms_marker_mode == "booklet":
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
        first_marker_page = all_marks[0][0]'''

E7_OLD = '''    runs = _dp_runs(per_page, qp_dp_chain, "QP", expected_runs=expected_qp)
    all_marks = [c for run in runs for c in run]'''
E7_NEW = '''    if qp_marker_mode == "booklet":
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
        all_marks = [c for run in runs for c in run]'''

EDITS = [
    ("E1 K6 FOOTER_RE", E1_OLD, E1_NEW),
    ("E1c K6 comment", E1C_OLD, E1C_NEW),
    ("E2 K1b RE_MS_LABEL_SCI", E2_OLD, E2_NEW),
    ("E3 K7 own_totals", E3_OLD, E3_NEW),
    ("E4a qp docstring", E4A_OLD, E4A_NEW),
    ("E4b zone dicts", E4B_OLD, E4B_NEW),
    ("E4c qp zone block", E4C_OLD, E4C_NEW),
    ("E4d qp bold gate", E4D_OLD, E4D_NEW),
    ("E5a ms docstring", E5A_OLD, E5A_NEW),
    ("E5b ms window", E5B_OLD, E5B_NEW),
    ("E5c ms bare-dot", E5C_OLD, E5C_NEW),
    ("E5d ms sizefloor", E5D_OLD, E5D_NEW),
    ("E5e headerrow helper", E5E_OLD, E5E_NEW),
    ("E6 render_ms runs", E6_OLD, E6_NEW),
    ("E7 render_qp runs", E7_OLD, E7_NEW),
]


def main():
    blob = subprocess.run(["git", "show", f"HEAD:{LIB}"], cwd=REPO,
                          capture_output=True, check=True).stdout
    blob_sha = subprocess.run(["git", "rev-parse", f"HEAD:{LIB}"], cwd=REPO,
                              capture_output=True, text=True,
                              check=True).stdout.strip()
    assert blob_sha == "d0dd1a2a55aab2622eb98c4294b3632ca48a5b9f", blob_sha
    src = blob.decode("utf-8")
    for name, old, new in EDITS:
        n = src.count(old)
        assert n == 1, f"{name}: anchor count {n} != 1"
        src = src.replace(old, new, 1)
    # stage tree: full scripts/ copy with the patched lib
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(f"{STAGE}/scripts", exist_ok=True)
    for f in os.listdir(f"{REPO}/scripts"):
        if f == "pp_2121_trim_lib.py":
            continue
        shutil.copy2(f"{REPO}/scripts/{f}", f"{STAGE}/scripts/{f}")
    with open(f"{STAGE}/scripts/pp_2121_trim_lib.py", "w") as f:
        f.write(src)
    import py_compile
    py_compile.compile(f"{STAGE}/scripts/pp_2121_trim_lib.py",
                       doraise=True)
    print(f"patched lib written: {STAGE}/scripts/pp_2121_trim_lib.py")
    print(f"source blob: {blob_sha}")
    print(f"edits applied: {len(EDITS)}/15 all count==1")

    # behavioral spot checks (fresh import of the patched lib)
    sys.path.insert(0, f"{STAGE}/scripts")
    for m in [k for k in sys.modules if k == "pp_2121_trim_lib"]:
        del sys.modules[m]
    import pp_2121_trim_lib as lib  # noqa: E402
    assert lib.FOOTER_RE.search("(Total Question 6 = 6 marks)")
    assert lib.FOOTER_RE.search("(Total for Question 4 is 12 marks)")
    assert not lib.FOOTER_RE.search("TOTAL FOR SECTION A = 40 MARKS")
    assert lib.RE_MS_LABEL_SCI.match("Q3(b)")
    assert lib.RE_MS_LABEL_SCI.match("Q2(c)(i)")
    assert lib.RE_MS_LABEL_SCI.match("2(a)")
    assert not lib.RE_MS_LABEL_SCI.match("Q3")
    assert not lib.RE_MS_LABEL_SCI.match("29 000")
    assert lib._on_header_baseline([(25.1, 60.0, 30.0)], (70.5, 60.5, 72.0, 66.0, "5"))
    assert hasattr(lib, "_QP_ZONE_HI") and lib._QP_ZONE_HI["booklet"] == 65.0
    print("behavioral spot checks: ALL PASS")


if __name__ == "__main__":
    main()
