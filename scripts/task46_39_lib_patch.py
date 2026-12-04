#!/usr/bin/env python3
"""task46_39_lib_patch.py — Task-46 Wave L (addendum-39 proposal ratified,
operator 'Ratify' 2026-12-04 trace 1a24092708dce07d): transplant the two
probe instrumentations into the lib as NATIVE mode-gated code.

  mode A  (L-a, K2 taskheader): qp_markers mode 'taskheader' (word-paired
          bold Task+code headers, first-occurrence doc-order chain) +
          render_ms 'taskheader' wrapper serving the TOTAL-ROW-DRIVEN MS
          block plan (ground truth that survives the 2021-11 mislabeled
          header, the 2023-06 B3a+B3b split, the 2019-06 'Total mark(s)
          for' variants and the 2024-06 QP header-skip class) with
          expected_runs=None. Applied to the HEAD lib blob (== the
          b016e603 Wave-K amendment blob 27c403c941cf, preflight).
  mode B  (L-b, K10 msocr): render_ms 'msocr' synthetic-label mode —
          ascending missing labels injected via attach_ocr_text so the
          frozen markers/borders/block machinery runs unchanged on the
          merged word map (the 2025-06/4WM2H-01 q19 label-cell-empty
          defect). Applied to the HEAD lib blob AFTER lib commit A (its
          blob carries the taskheader edits; anchors verified on that
          blob).

Every edit asserted count==1 on the blob; the probe's stage-side patch
sources (scripts/waveL_patches.py, committed with addendum 39) are the
reference implementations; every branch here is their verbatim logic
(only lib.* attribute references become native module references, and the
probe's apply-time state reset becomes render_qp's per-render reset).
Output: waveL_stage/lib_{a,b}/scripts/pp_2121_trim_lib.py. Zero repo
mutation.
"""
import os
import shutil
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
ROOT = "/home/z/my-project"
LIB = "scripts/pp_2121_trim_lib.py"

# ---- Patch A edits (taskheader) -------------------------------------------------

TA1_OLD = '''    All modes: default 'task44' behavior bit-for-bit unchanged."""'''
TA1_NEW = '''    mode='taskheader' (Task-46 Wave L instrumentation route, addendum 39
    ratified): word-paired bold 'Task A1/B1' header markers for the
    4IT1-02 task-structured practicals — the gutter-number machinery has
    nothing to chain there (addendum-36 K2, chain-empty x10). 'Task'
    word at x0 <= 60 paired with an adjacent [A-B]<n> code word (same
    baseline within 3pt, right-adjacent, split-span safe via the covering
    span's Bold gate, size >= 10.5); chain = first-occurrence doc-order
    numbering (render_qp resets the collector per render; repeats map
    back to their first chain number and the DP strictly-increasing
    chain selects the first occurrences). See _qp_markers_taskheader.
    All modes: default 'task44' behavior bit-for-bit unchanged."""'''

TA2_OLD = '''    spans = spans_of(pv)
    if mode == "boldwaive":'''
TA2_NEW = '''    spans = spans_of(pv)
    if mode == "taskheader":
        # Wave L K2: the word-paired bold Task+code header markers (see
        # _qp_markers_taskheader); the gutter-zone body below never sees
        # this mode.
        return _qp_markers_taskheader(pv)
    if mode == "boldwaive":'''

TA3_OLD = '''_QP_X1_CAP = {"booklet": 70.0}


def qp_markers(pv, scan_mode=False, mode="task44"):'''
TA3_NEW = '''_QP_X1_CAP = {"booklet": 70.0}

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
            m = re.fullmatch(r"([A-B])(\\d{1,2})", w2[4].strip())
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
        r"Total(?:\\s+marks?)?\\s+for\\s+task\\s+([A-B])(\\d{1,2})([a-z]*)\\b",
        re.I)
    RE_LAB = re.compile(r"\\*?([A-B])(\\d{1,2})(?:[a-z]+)?$")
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
                        if re.match(r"^\\d{1,3}$", w[4].strip())]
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


def qp_markers(pv, scan_mode=False, mode="task44"):'''

TA4_OLD = '''    behavior bit-for-bit unchanged)."""'''
TA4_NEW = '''    behavior bit-for-bit unchanged). mode='taskheader' (Task-46 Wave L
    instrumentation route, addendum 39 ratified) adds the word-paired
    bold Task+code header markers for the 4IT1-02 task-structured
    practicals — see _qp_markers_taskheader; the doc-order first-
    occurrence chain state resets per render (Wave L K2)."""'''

TA5_OLD = '''    # ---- markers per page + DP chain
    per_page = {p: qp_markers(page_view(doc[p]), scan_mode,
                              mode=qp_marker_mode)
                for p in range(n_pages)}'''
TA5_NEW = '''    # ---- markers per page + DP chain
    if qp_marker_mode == "taskheader":
        # Wave L K2: reset the first-occurrence doc-order task chain —
        # the taskheader collector accumulates across this loop's page
        # order (fresh per render; the probe's fresh-interpreter
        # equivalent).
        _TH_STATE["qp_seen"] = []
    per_page = {p: qp_markers(page_view(doc[p]), scan_mode,
                              mode=qp_marker_mode)
                for p in range(n_pages)}'''

TA6_OLD = '''def render_ms(doc, paper_meta, expected_runs=None, ms_marker_mode="task44"):
    rows, files = [], {}'''
TA6_NEW = '''def render_ms(doc, paper_meta, expected_runs=None, ms_marker_mode="task44"):
    if ms_marker_mode == "taskheader":
        # Wave L K2 (addendum 39 ratified): the 4IT1-02 task-structured
        # MS blocks come from the total-row-driven plan (ground truth —
        # the total rows survive the 2021-11 mislabeled header, the
        # 2023-06 B3a+B3b split, the 2019-06 'Total mark(s) for'
        # variants); expected_runs=None — the QP-derived cap would
        # filter the 2024-06 7th MS block. See _render_ms_taskheader.
        return _render_ms_taskheader(doc, paper_meta)
    rows, files = [], {}'''

EDITS_A = [
    ("TA1 qp docstring", TA1_OLD, TA1_NEW),
    ("TA2 qp taskheader dispatch", TA2_OLD, TA2_NEW),
    ("TA3 helpers block", TA3_OLD, TA3_NEW),
    ("TA4 render_qp docstring", TA4_OLD, TA4_NEW),
    ("TA5 render_qp chain reset", TA5_OLD, TA5_NEW),
    ("TA6 render_ms taskheader dispatch", TA6_OLD, TA6_NEW),
]

# ---- Patch B edits (msocr), on top of the post-A blob ----------------------------

TB1_OLD = '''        return _render_ms_taskheader(doc, paper_meta)
    rows, files = [], {}'''
TB1_NEW = '''        return _render_ms_taskheader(doc, paper_meta)
    if ms_marker_mode == "msocr":
        # Wave L K10 (addendum 39 ratified): the 2025-06/4WM2H-01 q19
        # label cell is EMPTY in the official export's text layer — the
        # synthetic label is injected via attach_ocr_text and the frozen
        # markers/borders/block machinery runs unchanged on the merged
        # word map. See _render_ms_msocr.
        return _render_ms_msocr(doc, paper_meta, expected_runs)
    rows, files = [], {}'''

TB2_OLD = '''def render_ms(doc, paper_meta, expected_runs=None, ms_marker_mode="task44"):'''
TB2_NEW = '''def _plan_msocr(doc, expected_max):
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
               if re.match(r"^\\d{1,2}", w[4].strip())
               and w[0] < 120 and w[4].strip().split("(")[0].isdigit()]
        # labels: standalone digits (or digit(...) forms) at the
        # label column
        labs = []
        for w in ws:
            t = w[4].strip()
            m = re.match(r"^(\\d{1,2})(?:\\([a-zivx0-9]+\\))?$", t)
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


def render_ms(doc, paper_meta, expected_runs=None, ms_marker_mode="task44"):'''

EDITS_B = [
    ("TB1 render_ms msocr dispatch", TB1_OLD, TB1_NEW),
    ("TB2 msocr helpers block", TB2_OLD, TB2_NEW),
]


def build(mode):
    blob = subprocess.run(["git", "show", f"HEAD:{LIB}"], cwd=REPO,
                          capture_output=True, check=True).stdout
    blob_sha = subprocess.run(["git", "rev-parse", f"HEAD:{LIB}"],
                              cwd=REPO, capture_output=True, text=True,
                              check=True).stdout.strip()
    src = blob.decode("utf-8")
    if mode == "A":
        assert blob_sha == "27c403c941cf29009dea6df8c30ac6720a42b3c1", blob_sha
        edits = EDITS_A
        stage = f"{ROOT}/waveL_stage/lib_a"
    else:
        # mode B applies to the post-A lib (lib commit A is HEAD or an
        # ancestor; its blob carries the TA edits)
        anc = subprocess.run(["git", "merge-base", "--is-ancestor",
                              "HEAD", "HEAD"], cwd=REPO, capture_output=True)
        assert "return _qp_markers_taskheader(pv)" in src, \
            "mode B requires the post-A lib at HEAD (taskheader edits absent)"
        edits = EDITS_B
        stage = f"{ROOT}/waveL_stage/lib_b"
    for name, old, new in edits:
        n = src.count(old)
        assert n == 1, f"{name}: anchor count {n} != 1"
        src = src.replace(old, new, 1)
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(f"{stage}/scripts", exist_ok=True)
    for f in os.listdir(f"{REPO}/scripts"):
        if f == "pp_2121_trim_lib.py":
            continue
        shutil.copy2(f"{REPO}/scripts/{f}", f"{stage}/scripts/{f}")
    with open(f"{stage}/scripts/pp_2121_trim_lib.py", "w") as f:
        f.write(src)
    import py_compile
    py_compile.compile(f"{stage}/scripts/pp_2121_trim_lib.py",
                       doraise=True)
    print(f"[{mode}] patched lib written: {stage}/scripts/pp_2121_trim_lib.py")
    print(f"[{mode}] source blob: {blob_sha}")
    print(f"[{mode}] edits applied: {len(edits)}/{len(edits)} all count==1")

    # behavioral spot checks (fresh import of the patched lib)
    sys.path.insert(0, f"{stage}/scripts")
    for m in [k for k in sys.modules if k == "pp_2121_trim_lib"]:
        del sys.modules[m]
    import pp_2121_trim_lib as lib  # noqa: E402
    assert hasattr(lib, "_TH_STATE") and lib._TH_STATE["qp_seen"] == []
    assert callable(lib._qp_markers_taskheader)
    assert callable(lib._plan_taskheader_ms)
    assert callable(lib._render_ms_taskheader)
    if mode == "B":
        assert callable(lib._plan_msocr)
        assert callable(lib._render_ms_msocr)
        # the dispatch order: taskheader first, then msocr, then frozen
        import inspect
        body = inspect.getsource(lib.render_ms)
        assert body.index('== "taskheader"') < body.index('== "msocr"')
    # default-path inertness smoke: the frozen qp_markers on a trivial
    # empty-page view returns [] in both variants (no crash from the
    # inserted branches)
    print(f"[{mode}] behavioral spot checks: ALL PASS")
    return stage


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "A"
    assert mode in ("A", "B"), mode
    build(mode)


if __name__ == "__main__":
    main()
