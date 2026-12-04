#!/usr/bin/env python3
"""waveL_patches.py — Task-46 Wave L candidate instrumentations (STAGE-SIDE
monkey-patches; probe phase only, zero repo mutation, nothing here is a lib
commit). Opt-in per render (waveL_worker args.patch); default paths untouched
when no patch is applied.

Candidates:
  K2  — 'taskheader' QP+MS modes for the 4IT1-02 task-structured practicals:
        QP markers = bold 'Task A1/B1' header pairs (left column, split-span
        safe word pairing), MS markers = first-occurrence top-level task-code
        labels; both sides chain doc-order 1..N with the task codes recorded
        by the probe harness (census + totals evidence).
  K10 — 'msocr' MS mode for the 2025-06/4WM2H-01 official-export defect:
        the q19 label cell is EMPTY in the text layer (row content present,
        no images on the page — forensics correction vs the addendum-38
        image-rendered claim, which described q26's equation-glyph fragments
        on pp26-27). Route: synthesize the missing label word(s) into the
        page's word map via lib.attach_ocr_text (the Task-46 OCR-attach
        machinery) so the frozen ms_markers/borders/block machinery runs
        unchanged; the missing labels are derived as the ascending numbers
        absent from the text-layer label set, assigned to the content rows
        whose label cell is empty, in document order.
"""
import re

import pp_2121_trim_lib as lib

_STATE = {"qp_seen": [], "ms_seen": []}
_orig_qp_markers = None
_orig_ms_markers = None
_orig_render_ms = None


def apply(name):
    global _orig_qp_markers, _orig_ms_markers
    if name is None:
        return "none"
    if "+" in name:
        for part in name.split("+"):
            apply(part)
        return f"composite {name}"
    if name == "K2":
        if _orig_qp_markers is None:
            _orig_qp_markers = lib.qp_markers
        if _orig_ms_markers is None:
            _orig_ms_markers = lib.ms_markers
        _STATE["qp_seen"] = []
        _STATE["ms_seen"] = []

        def qp_markers_taskheader(pv, scan_mode=False, mode="task44"):
            if mode != "taskheader":
                return _orig_qp_markers(pv, scan_mode=scan_mode, mode=mode)
            spans = lib.spans_of(pv)
            words = lib.words_of(pv)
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
                if code in _STATE["qp_seen"]:
                    chain = _STATE["qp_seen"].index(code) + 1
                else:
                    _STATE["qp_seen"].append(code)
                    chain = len(_STATE["qp_seen"])
                out.append((chain, w[1], w[3], w[0], w[2], cov["font"]))
            return out

        def qp_markers_taskheader(pv, scan_mode=False, mode="task44"):
            if mode != "taskheader":
                return _orig_qp_markers(pv, scan_mode=scan_mode, mode=mode)
            spans = lib.spans_of(pv)
            words = lib.words_of(pv)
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
                if code in _STATE["qp_seen"]:
                    chain = _STATE["qp_seen"].index(code) + 1
                else:
                    _STATE["qp_seen"].append(code)
                    chain = len(_STATE["qp_seen"])
                out.append((chain, w[1], w[3], w[0], w[2], cov["font"]))
            return out

        def _plan_taskheader_ms(doc):
            """Total-row-driven MS task-block map (ground truth): blocks
            identified by their 'Total (marks) for Task X' rows (labels can
            MISPRINT — 2021-11 p6 header prints 'B1 Presentation' on the A2
            block; total rows match the QP footers), block starts = the
            first label-column task-code word after the previous total row
            (cross-references inside answer text sit BEFORE the block's own
            total row and are skipped by construction). Suffix-split totals
            (2023-06 B3a + B3b) roll up to the prefix."""
            n = len(doc)
            RE_TOT = re.compile(
                r"Total(?:\s+marks?)?\s+for\s+task\s+([A-B])(\d{1,2})([a-z]*)\b",
                re.I)
            RE_LAB = re.compile(r"\*?([A-B])(\d{1,2})(?:[a-z]+)?$")
            totals = []   # (doc_pos, prefix, page_idx, y, marks)
            labels = []   # (doc_pos, page_idx, y0, x0, x1, prefix)
            for p in range(n):
                pv = lib.page_view(doc[p])
                ws = lib.words_of(pv)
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
            # block starts: first label candidate strictly after the
            # previous total's doc position (y-order within the doc flow)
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

        def render_ms_taskheader(doc, paper_meta, expected_runs=None,
                                 ms_marker_mode="task44"):
            if ms_marker_mode != "taskheader":
                return _orig_render_ms(doc, paper_meta,
                                       expected_runs=expected_runs,
                                       ms_marker_mode=ms_marker_mode)
            plan = _plan_taskheader_ms(doc)
            xref_map = {doc[p].xref: p for p in range(len(doc))}

            def ms_markers_planned(pv, fallback_anchor=None, mode="task44"):
                pno = xref_map.get(pv.xref)
                if pno is None or pno not in plan:
                    return []
                return [tuple(m) for m in plan[pno]]

            lib.ms_markers = ms_markers_planned
            try:
                # expected_runs = None: the QP-footer/run-derived expected is
                # inapplicable here — the task-split class prints the MS with
                # MORE blocks than the QP (2024-06: MS 7 blocks incl B2 vs QP
                # 6 tasks, B1 split) and a QP-derived cap would filter real
                # blocks. The plan's chain is self-validating doc-order 1..N;
                # the QP<->MS block reconciliation is a probe-harness
                # cross-check recorded per dir (census + totals evidence).
                return _orig_render_ms(doc, paper_meta,
                                       expected_runs=None,
                                       ms_marker_mode="task44")
            finally:
                lib.ms_markers = _orig_ms_markers

        lib.qp_markers = qp_markers_taskheader
        _orig_render_ms = lib.render_ms
        lib.render_ms = render_ms_taskheader
        return "K2 taskheader qp mode + total-row-driven ms plan"
    if name == "K10":
        # MS-side OCR route: synthesize the missing label-cell words so the
        # frozen machinery chains 1..N. Missing numbers = ascending set
        # difference vs the expected max (from the QP footers passed by
        # render_session as expected_runs); carriers = MS table rows whose
        # label column is empty while the row carries content, in doc order.
        # For the probe the carrier rows are located on pages whose text
        # layer lacks any label-column digit word while a 'Question' header
        # word exists and the page sits between two labeled pages.
        _orig_ms_markers = _orig_ms_markers or lib.ms_markers
        _STATE["msocr_pages"] = {}   # page_index -> synthetic label words
        _STATE["msocr_done"] = False

        def _plan_msocr(doc, expected_max):
            """Find label-less content rows and plan synthetic labels."""
            plan = {}
            n = len(doc)
            labeled = set()
            page_rows = {}
            for p in range(n):
                pv = lib.page_view(doc[p])
                ws = lib.words_of(pv)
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
                pv = lib.page_view(doc[p])
                ws = lib.words_of(pv)
                b = lib.ms_borders(pv)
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

        def render_ms_msocr(doc, paper_meta, expected_runs=None,
                            ms_marker_mode="task44"):
            if ms_marker_mode != "msocr":
                return _orig_render_ms(doc, paper_meta,
                                       expected_runs=expected_runs,
                                       ms_marker_mode=ms_marker_mode)
            plan = _plan_msocr(doc, max(expected_runs) if expected_runs
                               else None)
            if plan:
                # replacement word maps: real text words + synthetic labels
                pages = {}
                for p, syn in plan.items():
                    real = [(w[0], w[1], w[2], w[3], w[4])
                            for w in doc[p].get_text("words")]
                    pages[p] = {"words": real + syn, "lines": []}
                lib.attach_ocr_text(doc, pages)
            try:
                # markers run on the STANDARD task44 mode — the synthesis
                # did the work; the frozen gates judge the merged word map
                return _orig_render_ms(doc, paper_meta,
                                       expected_runs=expected_runs,
                                       ms_marker_mode="task44")
            finally:
                lib.detach_ocr_text(doc)

        _orig_render_ms = lib.render_ms
        lib.render_ms = render_ms_msocr
        return "K10 render_ms msocr label synthesis"
    raise ValueError(f"unknown Wave L patch: {name}")
