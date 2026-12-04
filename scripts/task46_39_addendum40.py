#!/usr/bin/env python3
"""task46_39_addendum40.py — Task-46 Wave L docs record (addendum-40):
append-only append to docs/EDXCEL-IMAGING-2026-10-30.md + the task46_39
execution tools committed for recycle-survival; commit + push.
"""
import os
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
ROOT = "/home/z/my-project"
DOCS = f"{REPO}/docs/EDXCEL-IMAGING-2026-10-30.md"
TOOLS = ["task46_39_lib_patch.py", "task46_39_battery.py",
         "task46_39_waveL_exec.py", "task46_39_waveL_phaseB.py",
         "task46_39_run.py", "task46_39_addendum40.py",
         "task46_39_final_verify.py"]

PINS = {}
exec(open(f"{ROOT}/waveL_stage/l_render/pins.json").read(), {"__builtins__": {}}, PINS) \
    if False else None
import json
PINS = json.load(open(f"{ROOT}/waveL_stage/l_render/pins.json"))
LIB_A, LIB_B = PINS["lib_a"][:10], PINS["lib_b"][:10]

ADDENDUM = f"""
## Wave L executed: L-a 10 dirs on the taskheader lib + L-b msocr + L-c ratified route (Task 46 addendum 40, 2026-12-04)

Operator *"Ratify"* (2026-12-04, gateway trace `1a24092708dce07d`, session
`web-0f4fd8ca`) ratified the addendum-39 Wave L proposal and executed it in
full: L-a (K2 lib commit + battery + 10-dir placement), L-b (K10 msocr lib
commit + 1-dir placement), L-c (K11b ratified-route placement x2). L-d
(K4) stays FLAGGED for its own forensics session. The inherited chat
summary had collapsed again to a summary-loop ("Ratify" -> summary);
recovery from the surviving worklog + the lane-of-record clone
(syllabai-pastpapers, HEAD == origin == be315a53 on session open — NO
recycle this time; the sparse patterns armed for the 13 Wave L session
dirs survived recycle #11 and the waveL_stage probe trees + queue + blobs
staged state carried over intact; lib blob 27c403c941cf @HEAD == the
b016e603 Wave-K amendment blob, preflight re-asserted).

### L-a — K2 taskheader lib + 10-dir placement (commits `{LIB_A}`, `5b662c05`)

- Lib commit `{LIB_A}`: the probe's K2 instrumentation transplanted NATIVELY
  behind the mode gates (task46_39_lib_patch.py mode A, 6 edits, every
  anchor count==1 asserted on the 27c403c941cf blob): qp_markers mode
  'taskheader' (word-paired bold Task+code headers, first-occurrence
  doc-order chain via the _TH_STATE collector — reset per render in
  render_qp) + render_ms 'taskheader' wrapper serving the
  TOTAL-ROW-DRIVEN MS block plan (_plan_taskheader_ms + planned
  ms_markers swap, expected_runs=None). Default task44 paths untouched;
  single-mode behavior bit-for-bit unchanged.
- Pre-commit inertness battery (task46_39_battery.py, stage
  waveL_stage/battery_l/l_a, the Wave I-b/K suite): **27/27 ALL GREEN** —
  B1 gold A/B x3 rounds tree byte-identical (2020-06/4MA1-1H
  95e50a2d893fe2ca + 2023-06/4CP0-02A cfc57dd97e98e718); B2 shipped A/B
  x15 across the trim-v3 stamp classes (13 tree byte-identical + 2
  refusal-identical 4CM1) — the Wave-K-placed 2011-06/4HB0-02 +
  2015-06/4HB0-02 + 2017-06/4HB0-01 added so the STRICT leg exercises
  real current-lib rows; B2 STRICT shipped-verbatim x3 @b016e603a0
  stamps (rows byte-equal + PNG rehash-equal: 13/29/55 PNGs); B3 refusal
  classes error-identical x3 (2025-11/4IT1-02 K2 chain-empty, 2012-06/
  4HB0-01 K4 text, 2025-06/4WM2H-01 K10 run-max). Renders read the
  cat-file-extracted stage blobs (the addendum-39 environment lesson);
  the worktree sparse dirs stay unmaterialized.
- Phase A (task46_39_waveL_exec.py lane l_a): **10/10 dirs ALL GATES
  GREEN** (det2 x2 byte-exact, probe-tree equality modulo stamp + PNG
  digests, schema parity vs the 2019-06/4AC1-01 Wave I reference keys,
  provenance @{LIB_A} every row, prestate zero-image, INDEX==tree,
  projections vs the probe record, chain 1..max, G10 = the per-task
  QP-footer/MS-total reconciliation of record re-asserted per session —
  EXACT, both sides sum to the printed 100) = 447 renders.
- **2025-06 probe-record correction** (caught by the G3 gate BEFORE any
  placement, zero repo mutation): the stale l_probe report entry chained
  ms 1..7 while the committed patch renders ms 1..8 — the report's
  resume-safety had kept a PRE-FINAL iteration's entry (probe.log shows
  the k2_taskheader iterations 10:03-10:09; the committed patch file
  post-dates the last green run) and the entry contradicted the probe's
  OWN reconciliation evidence (k2_qp_footers_ci == k2_ms_totals_widened:
  EIGHT tasks A1..B5 per side, both sum 100). Fresh re-probe with the
  COMMITTED patch: GREEN — 44 rows, qp 1..7 (the QP prints 7 bold Task
  headers while its footers carry all 8 totals — the recorded 2024-06
  header-skip class) / ms 1..8 (total-row ground truth) — == the exec
  render exactly; the stale entry superseded in the stage report; the
  addendum-39 prose chain line corrected by this record (the 'qp=ms
  1..7' generalization holds for the other nine sessions; 2025-06 is
  qp 1..7 / ms 1..8 like 2024-06 is qp 1..6 / ms 1..7).
- Phase B (task46_39_waveL_phaseB.py): render3 byte-exact per dir with
  the provenance head PINNED to the lib commit (the Wave I-b lesson),
  adds-only staging confined to the family (name-status all-A asserted):
  commit `5b662c05` 4IT1 (10 dirs, +447 renders + 10 INDEX.jsonl = 457
  files), pushed + ls-remote verified.

### L-b — K10 msocr lib + 4WM2H-01 placement (commits `{LIB_B}`, `09687638`)

- Lib commit `{LIB_B}` (blob 8cb25f9397c6 on the post-A lib): render_ms
  'msocr' synthetic-label mode behind the mode gates (task46_39_lib_patch.py
  mode B, 2 edits, anchors count==1 on the post-A blob): _plan_msocr
  derives the ascending missing labels vs the QP-derived expected max,
  locates the carrier pages (label-less Question-headed table pages
  between labeled pages), and injects the synthetic label word at the
  label-column position (modal offset vs the page's own Question anchor,
  first content row below the header) via attach_ocr_text; the frozen
  markers/borders/block machinery runs unchanged on the merged word map
  (markers on the standard task44 mode); detach in finally. The synthetic
  label exists in the word map only — never as ink.
- Battery on the post-A lib: **27/27 ALL GREEN** (same suite; B1 gold
  digests unchanged 95e50a2d893fe2ca / cfc57dd97e98e718 — the msocr
  branch is inert on every gold/shipped/refusal dir).
- Phase A lane l_b: 2025-06/4WM2H-01 **ALL GATES GREEN** (88 rows = 6
  page + 82 crops, chains qp 1..27 + ms 1..27, qp footer marks 100 ==
  the printed total, provenance @{LIB_B}) — the q19 label synthesis
  reproduces the addendum-39 probe render byte-exact.
- Phase B: commit `09687638` mathematics-a/4xmaf-4xmah (1 dir, +88
  renders + 1 INDEX.jsonl = 89 files), pushed + ls-remote verified.

### L-c — K11b ratified-route placement (commit `031ae13d`)

- No lib change (the exec asserts lib blob @HEAD == the {LIB_B} blob):
  2023-06/4CP0-2B/2C on the ratified ref route (the K-b-placed official
  shared June 2023 Paper 2 QP 4cp0-2a-que-20230608.pdf, sha 871ccbfc...,
  backing the 2B/2C variant windows). Phase A lane l_c: 2/2 **ALL GATES
  GREEN** (53 rows each, chains qp 1..6 + ms 1..6, qp footer marks 80 ==
  the printed total, provenance @{LIB_B} — the last lib commit of
  record, the Wave J no-lib-change convention). Phase B: commit
  `031ae13d` computer-science/4cp0 (2 dirs, +106 renders + 2
  INDEX.jsonl = 108 files), pushed + ls-remote verified.

### Census impact (computed from the per-dir sides record)

- 13/13 queued Wave L dirs placed (641 renders + 13 INDEX.jsonl = 654
  files), ZERO refusals: pearson qp 1,991 -> 2,004/3,173, ms
  1,960 -> 1,973/3,132 — == the addendum-39 projection exactly.
- REMAINING of record: **L-d — K4 body-anchor x2 (2012-06/4HB0-01/02)
  FLAGGED, own forensics session (Wave M candidate)** + the
  flagged-not-proposed backlog (WPH/WBI11-16 v2->trim-v3 redo 250 dirs,
  legacy W*01-06 tails, CIE backlog, GCE-2008 science, old-W*
  non-science lanes, Task-42-R docs rewrite).
- Persisted recycle-reusable tools (committed with this addendum):
  scripts/task46_39_{{lib_patch,battery,waveL_exec,waveL_phaseB,run,
  addendum40,final_verify}}.py; stage trees waveL_stage/{{blobs,lib_a,
  lib_b,battery_l,l_render,l_probe,queue_l.json}} (outside the repo).

Base `{LIB_A}`^ = be315a53 (the addendum-39 tip); execution chain
be315a53 -> {LIB_A} -> 5b662c05 -> {LIB_B} -> 09687638 -> 031ae13d ->
this addendum.
"""


def main():
    src = open(DOCS).read()
    assert "## Wave L executed" not in src, "addendum 40 already appended"
    with open(DOCS, "a") as f:
        f.write(ADDENDUM)
    # commit the tools + the docs append
    for t in TOOLS:
        src_p = f"{ROOT}/scripts/{t}"
        dst_p = f"{REPO}/scripts/{t}"
        assert os.path.isfile(src_p), src_p
        with open(dst_p, "w") as out, open(src_p) as inp:
            out.write(inp.read())
        os.chmod(dst_p, 0o755)
    subprocess.run(["git", "add", "--", "docs/EDXCEL-IMAGING-2026-10-30.md",
                    "scripts/"], cwd=REPO, check=True)
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"], cwd=REPO,
        capture_output=True, text=True, check=True).stdout.split()
    allowed = {"docs/EDXCEL-IMAGING-2026-10-30.md"} | {
        f"scripts/{t}" for t in TOOLS}
    bad = [p for p in staged if p not in allowed]
    assert not bad, f"unexpected staged paths: {bad}"
    numstat = subprocess.run(
        ["git", "diff", "--cached", "--numstat", "--",
         "docs/EDXCEL-IMAGING-2026-10-30.md"], cwd=REPO,
        capture_output=True, text=True, check=True).stdout
    add, deln = numstat.split("\t")[0], numstat.split("\t")[1]
    assert deln == "0", f"docs diff not append-only: {numstat}"
    msg = (
        "docs: EDXCEL-IMAGING Task-46 Wave L execution record (addendum 40, "
        "operator 'Ratify' 2026-12-04 trace 1a24092708dce07d): the "
        "addendum-39 Wave L proposal EXECUTED in full - L-a lib commit "
        f"{LIB_A} (the K2 taskheader route native behind the mode gates, "
        "pre-commit inertness battery 27/27 ALL GREEN incl. the STRICT "
        "shipped-verbatim leg on real current-lib rows) + Phase A 10/10 "
        "ALL GATES GREEN (G10 = the per-task QP-footer/MS-total "
        "reconciliation of record re-asserted per session) + the "
        "2025-06 probe-record correction (the stale pre-final-iteration "
        "report entry superseded: fresh re-probe with the committed patch "
        "reproduces the exec render - qp 1..7 / ms 1..8 per the "
        "reconciliation ground truth, the recorded 2024-06 header-skip "
        "class) + Phase B 5b662c05 (4IT1, 10 dirs, 447 renders); L-b lib "
        f"commit {LIB_B} (the K10 msocr synthetic-label mode, battery "
        "27/27) + Phase A 1/1 + Phase B 09687638 (4WM2H-01, 88 renders, "
        "chains qp+ms 1..27); L-c no-lib-change + Phase A 2/2 + Phase B "
        "031ae13d (4CP0-2B/2C, 106 renders, ratified route) - 13/13 Wave "
        "L dirs placed, 641 renders + 13 INDEX.jsonl = 654 files, ZERO "
        "refusals, census qp 1,991->2,004/3,173 ms 1,960->1,973/3,132 == "
        "the addendum-39 projection; L-d (K4 body-anchor x2) stays "
        "FLAGGED for its own forensics session + the flagged-not-proposed "
        "backlog; recycle-reusable tools committed (scripts/task46_39_*.py); "
        "append-only +N/-0")
    msg = msg.replace("+N/-0", f"+{add}/-0")
    c = subprocess.run(["git", "commit", "-m", msg], cwd=REPO,
                       capture_output=True, text=True)
    assert c.returncode == 0, c.stderr[-600:]
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                         capture_output=True, text=True).stdout.strip()
    p = subprocess.run(["git", "push", "origin", "main"], cwd=REPO,
                       capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr[-600:]
    remote = subprocess.run(["git", "ls-remote", "origin", "main"],
                            cwd=REPO, capture_output=True, text=True,
                            timeout=60).stdout.split()[0]
    assert remote == sha, f"ls-remote {remote[:10]} != local {sha[:10]}"
    print(f"addendum 40 committed + pushed: {sha[:10]} (docs +{add}/-{deln})")
    json.dump({"commit": sha[:10], "docs_add": int(add)},
              open(f"{ROOT}/waveL_stage/l_render/addendum40.json", "w"),
              indent=1)


if __name__ == "__main__":
    main()
