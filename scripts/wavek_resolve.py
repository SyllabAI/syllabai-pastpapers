#!/usr/bin/env python3
"""wavek_resolve.py — Task-46 Wave K: resolve the 31 residue dirs (addendum-34
taxonomy of record) to full tree paths + sides; write waveJ_stage/queue_k.json.

Residue taxonomy per docs/EDXCEL-IMAGING-2026-10-30.md addendum-34
"Residue: 31 dirs with recorded root-causes (Wave K candidates)".
Zero repo mutation: reads only git plumbing + the manifest index dump.
"""
import json
import subprocess
from pathlib import Path

REPO = "/home/z/my-project/syllabai-pastpapers"
IDX = Path("/home/z/my-project/scripts/_pp_all_manifests.txt")
OUT = Path("/home/z/my-project/waveJ_stage/queue_k.json")

# (short_dir, lane, original_cls, kcls, cause)
RESIDUE = [
    # K1 — 4CP0 MS candidate pollution x9
    ("2019-06/4CP0-02", "4cp0", "run-max", "K1",
     "mark-column values admitted (p12-p26 marks 1/2/3/5 at x=57.3) + q3 label missing"),
    ("2020-11/4CP0-2A", "4cp0", "run-max", "K1",
     "2020-11 template: page-number footer 'N 16' prints inside the label window"),
    ("2020-11/4CP0-2B", "4cp0", "run-max", "K1", "same as 2020-11/4CP0-2A"),
    ("2020-11/4CP0-2C", "4cp0", "run-max", "K1", "same as 2020-11/4CP0-2A"),
    ("2022-06/4CP0-02A", "4cp0", "run-max", "K1",
     "2022-06 template: duplicate numbered answer-grid rows (p7-p11 labels at the label x)"),
    ("2022-06/4CP0-2A", "4cp0", "run-max", "K1", "same as 2022-06/4CP0-02A"),
    ("2022-06/4CP0-2B", "4cp0", "run-max", "K1", "same as 2022-06/4CP0-02A"),
    ("2022-06/4CP0-2C", "4cp0", "run-max", "K1", "same as 2022-06/4CP0-02A"),
    ("2025-06/4CP0-02", "4cp0", "run-max", "K1",
     "2025-06 template: same admission at variable footer y=547.7 ('N 18' pair)"),
    # K11 — no-qp source gap x2
    ("2023-06/4CP0-2B", "4cp0", "no-qp", "K11",
     "QP never ingested; source-gap closure (QP fetch per addendum-28 machinery)"),
    ("2023-06/4CP0-2C", "4cp0", "no-qp", "K11", "same as 2023-06/4CP0-2B"),
    # K2 — 4IT1 task-structured QP x10 (marker-chain model inapplicable)
    *[(f"{s}/4IT1-02", "4it1", "chain-empty", "K2",
       "task-structured practical: 'Task A1/B1' bold headers, no gutter numbers; "
       "needs NEW task-header-anchored QP route")
      for s in ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
                "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
    # K3 — 2011-06/4HB0-02 old-template inline numbering
    ("2011-06/4HB0-02", "4hb0", "chain-empty", "K3",
     "old-template inline body numbering ('2 Read the passage...'); "
     "body-number anchoring candidate"),
    # K4 — 2012-06/4HB0-01/02 Regular-weight labels outside zone
    ("2012-06/4HB0-01", "4hb0", "text", "K4",
     "Regular-weight question numbers at x0=84-94 (zone high side 54.9); "
     "body-anchored route candidate"),
    ("2012-06/4HB0-02", "4hb0", "text", "K4", "same as 2012-06/4HB0-01"),
    # K5 — 2023-01/4ET1-01/01R section-restart booklet
    ("2023-01/4ET1-01", "4et1", "run-max", "K5",
     "section-restart booklet: Section A q1 label x0=94 zone-outer, Section B "
     "restarts 1..13; doc-order run decomposition + zone-outer labels"),
    ("2023-01/4ET1-01R", "4et1", "run-max", "K5", "same as 2023-01/4ET1-01"),
    # K6 — 2015-06/4HB0-02 fifth marks-token instance
    ("2015-06/4HB0-02", "4hb0", "run-max", "K6",
     "q6 footer '(Total Question 6 = 6 marks)' missing 'for'; "
     "FOOTER_RE for-optional widening recovers q6:6 (sum 60 == printed 60)"),
    # K7 — 2017-06/4HB0-01 sixth marks-token instance
    ("2017-06/4HB0-01", "4hb0", "other", "K7",
     "q7 total line 'Total 12' without 'marks' -> ms_total_rows finds no "
     "bottom border; 'Total N' marks-column tolerance candidate"),
    # K8 — 2025-06/4WPH1-1P Regular-weight gutter digit (digital QP)
    ("2025-06/4WPH1-1P", "4xph1", "run-max", "K8",
     "q2 gutter digit Regular-weight (x0=42.5 size 12 MyriadPro-Regular); "
     "Bold gate rejects mid-chain; bold-waiver instrumentation candidate"),
    # K9 — 2025-06/4EA1-01R leftmost-on-line failure
    ("2025-06/4EA1-01R", "4ea1", "run-max", "K9",
     "q5 label (x0=70.5) fails leftmost-on-line rule (another word prints "
     "left of it on the baseline); leftmost-rule tolerance candidate"),
    # K10 — 2025-06/4WM2H-01 MS q19 source defect
    ("2025-06/4WM2H-01", "4xmaf-4xmah", "run-max", "K10",
     "SOURCE DEFECT: MS q19 row absent from the PDF text layer entirely "
     "(p19 carries only q18 continuation + 'Total 4 marks'; p20 jumps to '20'); "
     "source-gap closure route (official-MS replacement, addendum-7/28 lineage)"),
]

manifests = {line.strip() for line in IDX.read_text().splitlines() if line.strip()}


def dir_files(full):
    r = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only",
                        f"origin/main:{full}"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ls-tree {full}: {r.stderr[:200]}")
    return sorted(n for n in r.stdout.splitlines() if n.strip())


queue, missing = [], []
for short, lane, cls, kcls, cause in RESIDUE:
    session, code = short.split("/")
    cand = [m for m in manifests
            if m.endswith(f"/{lane}/past-papers/{session}/{code}/manifest.yaml")]
    if len(cand) != 1:
        missing.append((short, len(cand)))
        continue
    full = cand[0][: -len("/manifest.yaml")]
    files = dir_files(full)
    sides = [t for t in ("qp", "ms") if f"{t}.pdf" in files]
    queue.append({"dir": short, "lane": lane, "cls": cls, "kcls": kcls,
                  "cause": cause, "full": full, "files": files, "sides": sides})

if missing:
    raise SystemExit(f"UNRESOLVED: {missing}")
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(queue, indent=1) + "\n")

from collections import Counter  # noqa: E402
print(f"resolved {len(queue)}/31 dirs -> {OUT}")
print("kcls:", dict(Counter(q["kcls"] for q in queue)))
print("cls :", dict(Counter(q["cls"] for q in queue)))
print("sides:", dict(Counter("+".join(q["sides"]) for q in queue)))
sessions = sorted({q["full"].rsplit("/", 1)[0] for q in queue})
print(f"sparse session dirs ({len(sessions)}):")
for s in sessions:
    print("  " + s)
Path("/home/z/my-project/waveJ_stage/k_sessions.txt").write_text(
    "\n".join(sessions) + "\n")
