#!/usr/bin/env python3
"""waveL_resolve.py — Task-46 Wave L: resolve the Wave-L queue of record
(addenda 36-38 flags) to full tree paths + sides; write waveL_stage/queue_l.json.

Queue of record:
  K2   x10 — 4IT1-02 task-structured QPs, all 10 sessions (chain-empty,
             task-header-anchored route candidate — addendum-36 K2)
  K4   x2  — 2012-06/4HB0-01 + 4HB0-02 mixed Bold/Regular geometry
             (body-anchored route candidate — addendum-36 K4)
  K10  x1  — 2025-06/4WM2H-01 MS q19 row image-rendered in the official
             export (MS-side OCR route candidate — addendum-38)
  K11b x2  — 2023-06/4CP0-2B/2C: K-b placed the official shared QP
             (1b153733); both sides now renderable, imaging never attempted
             (addendum-38 "route probes before imaging")

Zero repo mutation: git plumbing only.
"""
import json
import subprocess
from pathlib import Path

REPO = "/home/z/my-project/syllabai-pastpapers"
OUT = Path("/home/z/my-project/waveL_stage/queue_l.json")

GCSE = "past-papers/pearson-edexcel/international-gcse"

QUEUE_DEF = [
    # (short_dir, kcls, cause)
    *[(f"{s}/4IT1-02", "K2",
       "task-structured practical: bold 'Task A1/B1' headers + SECTION "
       "dividers with inline '(N)' marks; no gutter numbers to chain "
       "(addendum-36 K2)") for s in
      ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
       "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
    ("2012-06/4HB0-01", "K4",
     "mixed geometry: Bold gutter digits x0=42.4 on some pages, Regular "
     "labels/values interleaved x0 84-135 (addendum-36 K4)"),
    ("2012-06/4HB0-02", "K4", "same as 2012-06/4HB0-01 (addendum-36 K4)"),
    ("2025-06/4WM2H-01", "K10",
     "official MS export renders the q19 scheme row as IMAGE (pp 26-27); "
     "text layer carries q1-18 + q20-24 only; MS-side OCR route candidate "
     "(addendum-38)"),
    ("2023-06/4CP0-2B", "K11b",
     "K-b placed the official shared QP 4cp0-2a-que-20230608.pdf "
     "(sha 871ccbc7, commit 1b153733); both sides need route probes "
     "before imaging (addendum-38)"),
    ("2023-06/4CP0-2C", "K11b", "same as 2023-06/4CP0-2B (addendum-38)"),
]

FULL_PATHS = {
    "K2": [f"{GCSE}/ict/4it1/past-papers/{s}/4IT1-02" for s in
           ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
            "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
    "K4": [f"{GCSE}/human-biology/4hb0/past-papers/2012-06/4HB0-01",
           f"{GCSE}/human-biology/4hb0/past-papers/2012-06/4HB0-02"],
    "K10": [f"{GCSE}/mathematics-a/4xmaf-4xmah/past-papers/2025-06/"
            "4WM2H-01"],
    "K11b": [f"{GCSE}/computer-science/4cp0/past-papers/2023-06/4CP0-2B",
             f"{GCSE}/computer-science/4cp0/past-papers/2023-06/4CP0-2C"],
}


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args[:3])}: {r.stderr[:300]}")
    return r.stdout


def main():
    tip = git("rev-parse", "HEAD").strip()
    queue, missing = [], []
    for short, kcls, cause in QUEUE_DEF:
        session, code = short.split("/")
        cands = [p for p in FULL_PATHS[kcls] if p.endswith(f"/{session}/{code}")]
        if len(cands) != 1:
            missing.append((short, "path-map"))
            continue
        full = cands[0]
        files = [n for n in git("ls-tree", "--name-only", f"HEAD:{full}")
                 .splitlines() if n.strip()]
        sides = [t for t in ("qp", "ms") if f"{t}.pdf" in files]
        queue.append({"dir": short, "kcls": kcls, "cause": cause,
                      "full": full, "files": files, "sides": sides,
                      "head": tip})
    if missing:
        raise SystemExit(f"UNRESOLVED: {missing}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(queue, indent=1) + "\n")

    from collections import Counter
    print(f"resolved {len(queue)}/15 dirs @ {tip[:10]} -> {OUT}")
    print("kcls:", dict(Counter(q["kcls"] for q in queue)))
    print("sides:", dict(Counter("+".join(q["sides"]) for q in queue)))
    for q in queue:
        imgs = "images" in q["files"]
        print(f"  {q['dir']:22s} {q['kcls']:4s} sides={'+'.join(q['sides'])} "
              f"imaged={imgs} files={','.join(f for f in q['files'] if f != 'images')}")
    sessions = sorted({q["full"].rsplit("/", 1)[0] for q in queue})
    Path("/home/z/my-project/waveL_stage/l_sessions.txt").write_text(
        "\n".join(sessions) + "\n")
    print(f"sparse session dirs ({len(sessions)}) -> l_sessions.txt")


if __name__ == "__main__":
    main()
