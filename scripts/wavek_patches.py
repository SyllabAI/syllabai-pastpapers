#!/usr/bin/env python3
"""wavek_patches.py — Task-46 Wave K candidate instrumentations (STAGE-SIDE
monkey-patches; probe phase only, zero repo mutation, nothing here is a lib
commit). Each patch is opt-in per render (wavek_worker args.patch), pure-
addition/mode-gated, and documents its root cause from the addendum-34
taxonomy. Default lib paths stay untouched when no patch is applied.
"""
import re

import pp_2121_trim_lib as lib


def apply(name):
    if name is None:
        return "none"
    if "+" in name:
        # composite patches apply left-to-right: function-object patches
        # (K1a ms_markers wrapper) MUST precede exec-source patches (K1c
        # render_ms) so the exec'd globals snapshot sees the wrapper.
        for part in name.split("+"):
            apply(part)
        return f"composite {name}"
    if name == "K6":
        # Fifth marks-token instance: 2015-06/4HB0-02 q6 prints
        # '(Total Question 6 = 6 marks)' — the word 'for' is missing in
        # print. Widen FOOTER_RE to make 'for' optional. Every footer the
        # frozen regex matched still matches identically (the alternation
        # only adds flexibility where the literal 'for ' was required).
        lib.FOOTER_RE = re.compile(
            r"\(?\s*Total (?:for )?Question (\d+)\s*(?:is|=)\s*(\d+) [Mm]arks?\)")
        return "K6 footer for-optional"
    if name == "K8":
        # 2025-06/4WPH1-1P: q2 gutter digit prints Regular-weight
        # (MyriadPro-Regular, x0=42.5, size 12) inside the frame zone; the
        # Bold gate rejects it mid-chain. boldwaive mode: waive the Bold
        # requirement for DIGITAL QPs (vector frame present, scan_mode
        # False) behind the unchanged zone/size/regex/DP gates. The scan
        # route's existing Bold waiver is scan-only and does not fire here.
        _orig = lib.qp_markers

        def qp_markers_boldwaive(pv, scan_mode=False, mode="task44"):
            if mode != "boldwaive":
                return _orig(pv, scan_mode=scan_mode, mode=mode)
            import fitz
            try:
                lib.qp_frame_rect(pv)  # vector frame must exist (digital QP)
            except lib.TrimError:
                return _orig(pv, scan_mode=scan_mode, mode="task44")
            out = []
            spans = lib.spans_of(pv)
            try:
                fr, _fw = lib.qp_frame_rect(pv)
                zx0, zx1 = fr.x0 - 14.0, fr.x0 + 20.0
                xx1 = fr.x0 + 36.0
                zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
            except lib.TrimError:
                return _orig(pv, scan_mode=scan_mode, mode="task44")
            for w in lib.words_of(pv):
                x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
                core = lib.QP_MARKER_RE.fullmatch(t.strip())
                if core is None or len(core.group(1).lstrip("*")) > 2:
                    continue
                if not (zx0 <= x0 <= zx1) or x1 > xx1 or y0 < zy0 or y1 > zy1:
                    continue
                cover = None
                for sp in spans:
                    bx0, by0, bx1, by1 = sp["bbox"]
                    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                    if (bx0 - 0.5 <= cx <= bx1 + 0.5
                            and by0 - 0.5 <= cy <= by1 + 0.5):
                        cover = sp
                        break
                if cover is None:
                    continue
                if not (10.5 <= cover["size"] <= 12.6):
                    continue
                out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1,
                            cover["font"]))
            return out

        lib.qp_markers = qp_markers_boldwaive
        return "K8 qp boldwaive (digital QP)"
    if name == "K7":
        # 2017-06/4HB0-01 MS q7 (word-level forensics, waveJ_stage/
        # k_forensics/): the q7 page carries the table header row ('Question
        # number | Answer | Accept | Reject | Marks') but is MISSING the
        # inner border under it, so header + answer + total line merge into
        # ONE border band. The header's 'Marks' word (x0=718.6, y=62.5) sits
        # in that band, so ms_total_rows marks the MERGED band as the q7
        # total row; own_totals includes the marker's own row (ri == stop_ri
        # == 0) and the block crop degenerates to an empty window -> the
        # under-render guard refuses. Fix (single-line, inert on healthy
        # dirs BY CONSTRUCTION: a healthy total row is always strictly BELOW
        # its marker row — stop_ri == ri would already render empty and
        # refuse today): a question's own total row must be searched strictly
        # below the marker's row; when none exists the existing last-inked
        # fallback bottoms the block at the band's bottom border (403.3,
        # which includes the printed 'Total 12' line, line excluded).
        import inspect
        import textwrap
        src = inspect.getsource(lib.render_ms)
        old = "own_totals = [r for r in range(ri, nri) if r in total_rows]"
        new = "own_totals = [r for r in range(ri + 1, nri) if r in total_rows]"
        assert src.count(old) == 1, "render_ms own_totals anchor not unique"
        ns = dict(lib.__dict__)
        exec(compile(textwrap.dedent(src.replace(old, new)),
                     "render_ms_k7", "exec"), ns)
        lib.render_ms = ns["render_ms"]
        return "K7 render_ms own-total-row strictly-below-marker"
    if name == "K9":
        # 2025-06/4EA1-01R: q5's label (x0=70.5) sits on the SAME baseline as
        # the restarted table's capital 'Question' header word (x0=25.1) —
        # the header furniture kills the leftmost-on-line rule, and the
        # window high side (anchor+45 = 70.1) misses the label by 0.4pt.
        # headerrow mode: a candidate whose baseline carries the capital
        # 'Question' header word (same y0 within 2pt) skips the leftmost
        # requirement and gets window hi anchor+47; everything else unchanged.
        _orig = lib.ms_markers

        def ms_markers_headerrow(pv, fallback_anchor=None, mode="task44"):
            if mode != "headerrow":
                return _orig(pv, fallback_anchor=fallback_anchor, mode=mode)
            words = lib.words_of(pv)
            borders = lib.ms_borders(pv)
            qwords = [w for w in words
                      if w[4].strip() == "Question" and 20 <= w[0] < 260]
            header_pair = False
            anchor = None
            if qwords:
                qw = min(qwords, key=lambda w: w[0])
                anchor = qw[0]
                for w in words:
                    if (w[4].strip().lower() == "number" and w[0] < 260
                            and abs(w[1] - qw[1]) < 40.0):
                        header_pair = True
                        break
            if anchor is None and borders:
                anchor = min(b[2] for b in borders)
            if anchor is None:
                anchor = fallback_anchor
            hosts = bool(borders) or header_pair
            out = []
            if anchor is not None:
                lo, hi = max(10.0, anchor - 14.0), anchor + 47.0
                xhi = anchor + 130.0
                for w in words:
                    x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
                    t = t.strip()
                    if not (lo <= x0 <= hi and x1 <= xhi):
                        continue
                    tn = re.sub(r"\)\s*\+\s*\(", ")(", t)
                    m = lib.RE_MS_LABEL_SCI.match(tn)
                    if m:
                        q = int(m.group(1))
                    elif hosts and (lib._leftmost_on_line(words, w)
                                    or _on_header_baseline(qwords, w)):
                        m2 = lib.RE_MS_LABEL_DOT.match(tn)
                        if not m2:
                            continue
                        q = int(m2.group(1))
                    else:
                        continue
                    if q == 0 or q > 60:
                        continue
                    out.append((q, y0, x0, x1))
            return out

        def _on_header_baseline(qwords, w):
            return any(abs(qw[1] - w[1]) < 2.0 for qw in qwords)

        lib.ms_markers = ms_markers_headerrow
        return "K9 ms_markers header-row tolerance"
    if name == "K1a":
        # 4CP0 page-number-pair pollution (2020-11 + 2025-06 templates, word
        # forensics in waveJ_stage/k_forensics/k1_*.json): the 'N 18' page
        # footer pair prints INSIDE the label window (page number at x0=56.6,
        # size 9.0; total-count '18' at x0=75.0) and ms_markers has NO size
        # gate, so the bare page number is admitted as a label and the DP
        # chains q1 + page numbers. sizefloor10 mode: require the covering
        # span size >= 10.0 — real labels print at 11.04 (2020-11/2025-06
        # OpenSans) or 10.02 (2022-06 OpenSans-Regular); the footer pair
        # prints at 9.0. Everything else unchanged.
        _orig = lib.ms_markers

        def ms_markers_sizefloor(pv, fallback_anchor=None, mode="task44"):
            out = _orig(pv, fallback_anchor=fallback_anchor, mode=mode)
            spans = lib.spans_of(pv)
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
            return keep

        lib.ms_markers = ms_markers_sizefloor
        return "K1a ms_markers size floor >= 10.0"
    if name == "K1b":
        # 2019-06/4CP0-02: the template mixes bare part labels ('2(a)',
        # '4(a)') with Q-prefixed ones ('Q2(c)(i)', 'Q3(b)'); RE_MS_LABEL_SCI
        # rejects the 'Q' prefix, so q3's ONLY labels ('Q3(b)' p6) are
        # missing and the DP chains [1,2,4,5] (run max 2 != expected 5).
        # Widen RE_MS_LABEL_SCI with an optional [Qq] prefix (part groups
        # still REQUIRED, so bare 'Q3' cannot match). Pure-prefix widening:
        # every footer/label the frozen regex matched still matches
        # identically. Global for this render only (probe process).
        import re as _re
        lib.RE_MS_LABEL_SCI = _re.compile(
            r"^\*?[Qq]?(\d{1,3})(?:\([a-z0-9ivx]+\)|[a-z])+$")
        return "K1b RE_MS_LABEL_SCI optional Q prefix"
    if name == "K3":
        # 2011-06/4HB0-02: the 2011-era P38752A template has NO vector frame
        # (qp_frame_rect raises) and a non-A4 page height; the frameless
        # fallback window (x1 <= 90) misses the label column entirely — the
        # real gutter digits print at x0=165.8 (MyriadPro-Bold, size 12,
        # measured p1/p3/p5), Bold+size+regex compliant, window-only miss.
        # oldtemplate mode: when the frame is absent, widen the frameless
        # fallback window to x1 <= 200 (the y-zone 17..797 already excludes
        # the old template's page numbers at y=972.4; the Bold gate rejects
        # the Regular-weight passage sub-numbers at the same column).
        _orig = lib.qp_markers

        def qp_markers_oldtemplate(pv, scan_mode=False, mode="task44"):
            if mode != "oldtemplate":
                return _orig(pv, scan_mode=scan_mode, mode=mode)
            try:
                lib.qp_frame_rect(pv)
                return _orig(pv, scan_mode=scan_mode, mode="task44")
            except lib.TrimError:
                pass
            spans = lib.spans_of(pv)
            out = []
            zx0, zx1, xx1, zy0, zy1 = 0.0, 200.0, 200.0, 17.0, 797.0
            for w in lib.words_of(pv):
                x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
                core = lib.QP_MARKER_RE.fullmatch(t.strip())
                if core is None or len(core.group(1).lstrip("*")) > 2:
                    continue
                if not (zx0 <= x0 <= zx1) or x1 > xx1 or y0 < zy0 or y1 > zy1:
                    continue
                cover = None
                for sp in spans:
                    bx0, by0, bx1, by1 = sp["bbox"]
                    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                    if (bx0 - 0.5 <= cx <= bx1 + 0.5
                            and by0 - 0.5 <= cy <= by1 + 0.5):
                        cover = sp
                        break
                if cover is None:
                    continue
                if not (10.5 <= cover["size"] <= 12.6):
                    continue
                if "Bold" not in cover["font"]:
                    continue
                out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1,
                            cover["font"]))
            return out

        lib.qp_markers = qp_markers_oldtemplate
        return "K3 qp_markers oldtemplate fallback window 200"
    if name == "K5":
        # 2023-01/4ET1-01/01R section-restart booklet: (a) Section A's q1
        # label prints at x0=94 (frame.x0+59, Bold 12) OUTSIDE the gutter
        # zone high side +20 — booklet mode widens the zone to +65 / x1 cap
        # +70; (b) the run decomposition must follow DOCUMENT ORDER with a
        # restart at the second '1' (Section A's single task, then Section
        # B restarts 1..13 in-gutter) — docruns replaces the global-DP chain
        # for the QP side: greedy document-order accumulation closing a run
        # at the next '1' (each run still validated 1..n contiguously).
        _orig = lib.qp_markers

        def qp_markers_booklet(pv, scan_mode=False, mode="task44"):
            if mode != "booklet":
                return _orig(pv, scan_mode=scan_mode, mode=mode)
            spans = lib.spans_of(pv)
            try:
                fr, _fw = lib.qp_frame_rect(pv)
                zx0, zx1 = fr.x0 - 14.0, fr.x0 + 65.0
                xx1 = fr.x0 + 70.0
                zy0, zy1 = fr.y0 - 2.0, fr.y1 + 2.0
            except lib.TrimError:
                zx0, zx1, xx1, zy0, zy1 = 0.0, 90.0, 90.0, 17.0, 797.0
            out = []
            for w in lib.words_of(pv):
                x0, y0, x1, y1, t = w[0], w[1], w[2], w[3], w[4]
                core = lib.QP_MARKER_RE.fullmatch(t.strip())
                if core is None or len(core.group(1).lstrip("*")) > 2:
                    continue
                if not (zx0 <= x0 <= zx1) or x1 > xx1 or y0 < zy0 or y1 > zy1:
                    continue
                cover = None
                for sp in spans:
                    bx0, by0, bx1, by1 = sp["bbox"]
                    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                    if (bx0 - 0.5 <= cx <= bx1 + 0.5
                            and by0 - 0.5 <= cy <= by1 + 0.5):
                        cover = sp
                        break
                if cover is None:
                    continue
                if not (10.5 <= cover["size"] <= 12.6):
                    continue
                if "Bold" not in cover["font"]:
                    continue
                out.append((int(core.group(1).lstrip("*")), y0, y1, x0, x1,
                            cover["font"]))
            return out

        lib.qp_markers = qp_markers_booklet

        import inspect
        import textwrap
        src = inspect.getsource(lib.render_qp)
        anchor = '''    runs = _dp_runs(per_page, qp_dp_chain, "QP", expected_runs=expected_qp)
    all_marks = [c for run in runs for c in run]'''
        assert src.count(anchor) == 1, "render_qp run anchor not unique"
        repl = '''    if qp_marker_mode == "booklet":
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
        runs = _dp_runs(per_page, qp_dp_chain, "QP",
                        expected_runs=expected_qp)
        all_marks = [c for run in runs for c in run]'''
        src = src.replace(anchor, repl, 1)
        ns = dict(lib.__dict__)
        exec(compile(textwrap.dedent(src), "render_qp_k5", "exec"), ns)
        lib.render_qp = ns["render_qp"]

        # MS side: the booklet MS repeats the section structure (Section A's
        # q1 table, then Section B restarts 1..13) — same doc-order
        # decomposition behind ms_marker_mode='booklet'
        src2 = inspect.getsource(lib.render_ms)
        anchor2 = '''    runs = _dp_runs(per_page, ms_dp_chain, "MS", expected_runs=expected_runs)
    all_marks = [c for run in runs for c in run]
    first_marker_page = all_marks[0][0]'''
        assert src2.count(anchor2) == 1, "render_ms run anchor not unique"
        repl2 = '''    if ms_marker_mode == "booklet":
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
                # (2023-01/4ET1-01 MS: 13 rows covering both sections) —
                # accept with the run count/N recorded for the QA marks gate
                runs = _runs_c
            else:
                if len(_runs_c) != len(expected_runs):
                    raise TrimError(f"MS booklet: {len(_runs_c)} runs vs "
                                    f"{len(expected_runs)} expected")
                # the MS may print the sections in a different order than
                # the QP footers list them — match runs to the expected
                # structure as a multiset ordered by run max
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
        runs = _dp_runs(per_page, ms_dp_chain, "MS",
                        expected_runs=expected_runs)
        all_marks = [c for run in runs for c in run]
        first_marker_page = all_marks[0][0]'''
        src2 = src2.replace(anchor2, repl2, 1)
        ns2 = dict(lib.__dict__)
        exec(compile(textwrap.dedent(src2), "render_ms_k5", "exec"), ns2)
        lib.render_ms = ns2["render_ms"]
        return "K5 qp+ms booklet zone + docruns decomposition"
    if name == "K1c":
        # 2020-11/2022-06 4CP0 MS layouts are NON-MONOTONIC in document
        # order: the answers are grouped by content type (algorithm tables
        # first: 1(a,b,d), 3, 5; code-example tables later: 1(c), 2, 4, 6 —
        # measured per-page in the k1_* forensics dumps), so the
        # strictly-increasing document-order 1..N run is structurally
        # impossible. qsort mode: select each question's FIRST-occurrence
        # marker, require the q set to be exactly 1..N, and drive the render
        # from the selected markers in document order (marker_by_page /
        # open_at_page are document-ordered by construction; first marker
        # page = min over the selection, so pre-first content pages keep
        # their rows). Default paths untouched.
        import inspect
        import textwrap
        src = inspect.getsource(lib.render_ms)
        old = """    runs = _dp_runs(per_page, ms_dp_chain, "MS", expected_runs=expected_runs)
    all_marks = [c for run in runs for c in run]
    first_marker_page = all_marks[0][0]"""
        new = """    if ms_marker_mode == "qsort":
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
            raise lib.TrimError(
                f"MS qsort: question set {_qs[:12]} != 1..N"
                + (f" (expected max {_want})" if _want else ""))
        all_marks = [sel[_q] for _q in _qs]
        runs = [all_marks]
        first_marker_page = min(_c[0] for _c in all_marks)
    else:
        runs = _dp_runs(per_page, ms_dp_chain, "MS",
                        expected_runs=expected_runs)
        all_marks = [c for run in runs for c in run]
        first_marker_page = all_marks[0][0]"""
        assert src.count(old) == 1, "render_ms run-selection anchor not unique"
        ns = dict(lib.__dict__)
        exec(compile(textwrap.dedent(src.replace(old, new)),
                     "render_ms_k1c", "exec"), ns)
        lib.render_ms = ns["render_ms"]
        return "K1c render_ms qsort run model"
    raise ValueError(f"unknown patch {name}")
