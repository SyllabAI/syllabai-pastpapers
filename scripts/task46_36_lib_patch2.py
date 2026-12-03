#!/usr/bin/env python3
"""task46_36_lib_patch2.py — Task-46 Wave K lib AMENDMENT (compound marker
modes): the Phase A probe-equality gate (G3) caught that the probe's
COMPOSITE K1a+K1c patch semantics apply the K1a covering-span size floor in
qsort mode as well (the stage-side wrapper filtered ms_markers output for
ANY mode), while the bd4224af native integration gated the filter to
mode=='sizefloor10' only — the 2020-11/4CP0-2B/2C exec renders admitted the
9.0pt page-footer pair (rows 35/37 vs the probe of record 23/24, caught
pre-placement, zero repo mutation). The amendment encodes the composite
semantics natively: compound ms_marker_mode forms ('qsort+sizefloor10')
split into mode sets in ms_markers (filter on 'sizefloor10' membership,
headerrow window/acceptance on membership) and render_ms (qsort/booklet
branch on membership). Single-mode behavior is bit-for-bit unchanged.

v1 (the bd4224af lib) is copied stage-side for the amendment battery A/B.
"""
import os
import shutil
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
STAGE = "/home/z/my-project/waveJ_stage"
LIB = "scripts/pp_2121_trim_lib.py"

EA_OLD = '''    mode='sizefloor10' (Task-46 Wave K instrumentation route, addendum 36
    ratified): a post-filter requires the covering span size >= 10.0 on
    the emitted candidates — the 2020-11 + 2025-06 4CP0 templates print
    the 'N 18' page-footer pair INSIDE the label window (page number size
    9.0 at x0=56.6, total-count '18' at 75.0/80.2) while real labels
    print 11.04 (OpenSans) / 10.02 (OpenSans-Regular 2022-06);
    ms_markers had no size gate. Everything else unchanged."""'''
EA_NEW = '''    mode='sizefloor10' (Task-46 Wave K instrumentation route, addendum 36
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
    unchanged (a plain mode string yields a singleton set)."""'''

EB_OLD = '''    if mode == "legacy24":
        words = _compose_vertical_digit_stacks(words_of(pv))
    else:
        words = words_of(pv)'''
EB_NEW = '''    _modes = set(mode.split("+"))
    if mode == "legacy24":
        words = _compose_vertical_digit_stacks(words_of(pv))
    else:
        words = words_of(pv)'''

EC_OLD = '''        hi = anchor + (47.0 if mode == "headerrow" else 45.0)'''
EC_NEW = '''        hi = anchor + (47.0 if "headerrow" in _modes else 45.0)'''

ED_OLD = '''            elif hosts and (_leftmost_on_line(words, w)
                            or (mode == "headerrow"
                                and _on_header_baseline(qwords, w))):'''
ED_NEW = '''            elif hosts and (_leftmost_on_line(words, w)
                            or ("headerrow" in _modes
                                and _on_header_baseline(qwords, w))):'''

EE_OLD = '''    if mode == "sizefloor10":
        # Wave K K1a: covering-span size floor 10.0 (the 2020-11 + 2025-06'''
EE_NEW = '''    if "sizefloor10" in _modes:
        # Wave K K1a: covering-span size floor 10.0 (the 2020-11 + 2025-06'''

EF_OLD = '''    if ms_marker_mode == "qsort":'''
EF_NEW = '''    ms_modes = ms_marker_mode.split("+")
    if "qsort" in ms_modes:'''

EG_OLD = '''    elif ms_marker_mode == "booklet":'''
EG_NEW = '''    elif "booklet" in ms_modes:'''

EDITS = [
    ("EA ms docstring compound", EA_OLD, EA_NEW),
    ("EB mode set", EB_OLD, EB_NEW),
    ("EC window hi", EC_OLD, EC_NEW),
    ("ED bare-dot", ED_OLD, ED_NEW),
    ("EE sizefloor membership", EE_OLD, EE_NEW),
    ("EF render_ms qsort membership", EF_OLD, EF_NEW),
    ("EG render_ms booklet membership", EG_OLD, EG_NEW),
]


def main():
    blob = subprocess.run(["git", "show", f"HEAD:{LIB}"], cwd=REPO,
                          capture_output=True, check=True).stdout
    blob_sha = subprocess.run(["git", "rev-parse", f"HEAD:{LIB}"], cwd=REPO,
                              capture_output=True, text=True,
                              check=True).stdout.strip()
    src = blob.decode("utf-8")
    for name, old, new in EDITS:
        n = src.count(old)
        assert n == 1, f"{name}: anchor count {n} != 1"
        src = src.replace(old, new, 1)

    # v1 (the bd4224af lib) stage copy for the amendment battery A/B
    v1 = f"{STAGE}/lib_v1/scripts"
    if os.path.isdir(f"{STAGE}/lib_v1"):
        shutil.rmtree(f"{STAGE}/lib_v1")
    os.makedirs(v1, exist_ok=True)
    for f in os.listdir(f"{REPO}/scripts"):
        if f == "pp_2121_trim_lib.py":
            continue
        shutil.copy2(f"{REPO}/scripts/{f}", f"{v1}/{f}")
    with open(f"{v1}/pp_2121_trim_lib.py", "wb") as f:
        f.write(blob)

    # v2 (amended) stage lib
    v2 = f"{STAGE}/lib_k/scripts"
    if os.path.isdir(f"{STAGE}/lib_k"):
        shutil.rmtree(f"{STAGE}/lib_k")
    os.makedirs(v2, exist_ok=True)
    for f in os.listdir(f"{REPO}/scripts"):
        if f == "pp_2121_trim_lib.py":
            continue
        shutil.copy2(f"{REPO}/scripts/{f}", f"{v2}/{f}")
    with open(f"{v2}/pp_2121_trim_lib.py", "w") as f:
        f.write(src)
    import py_compile
    py_compile.compile(f"{v2}/pp_2121_trim_lib.py", doraise=True)
    py_compile.compile(f"{v1}/pp_2121_trim_lib.py", doraise=True)
    print(f"v1 (frozen {blob_sha[:10]}) + v2 (amended) stage libs written")
    print(f"edits applied: {len(EDITS)}/7 all count==1")

    # behavioral spot checks
    sys.path.insert(0, v2)
    for m in [k for k in sys.modules if k == "pp_2121_trim_lib"]:
        del sys.modules[m]
    import pp_2121_trim_lib as lib  # noqa: E402
    assert lib.FOOTER_RE.search("(Total Question 6 = 6 marks)")
    assert lib.RE_MS_LABEL_SCI.match("Q3(b)")
    assert not lib.RE_MS_LABEL_SCI.match("Q3")
    assert hasattr(lib, "_QP_ZONE_HI") and lib._QP_ZONE_HI["booklet"] == 65.0
    import inspect
    msrc = inspect.getsource(lib.ms_markers)
    assert '"sizefloor10" in _modes' in msrc
    assert '"headerrow" in _modes' in msrc
    rsrc = inspect.getsource(lib.render_ms)
    assert '"qsort" in ms_modes' in rsrc and '"booklet" in ms_modes' in rsrc
    print("behavioral spot checks: ALL PASS")


if __name__ == "__main__":
    main()
