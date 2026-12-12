#!/usr/bin/env python3
"""task46_45_wo_probe.py — Wave O route probe orchestrator.

Runs the worker (fresh interpreter per dir x route) over the 4 remaining
refusal dirs and maintains wave_o_stage/probe_report.json.
Resume-safe: completed keys are skipped.

Route matrix (the Wave O probe of record):
  wph15 2021-01 WPH15-01  : frozen_text, boldwaive
  wbi15 2026-06 WBI15-01A : frozen_text, booklet
  wph12 2022-01 WPH12-01  : frozen_text, ms_legacy24, ms_headerrow
  wbi14 2026-06 WBI14-01  : frozen_text, ocr_raster
"""
import json
import os
import subprocess
import sys

STAGE = "/home/z/my-project/wave_o_stage"
WORKER = "/home/z/my-project/syllabai-pastpapers/scripts/task46_45_wo_worker.py"
REPORT = f"{STAGE}/probe_report.json"

IAL = "past-papers/pearson-edexcel/international-a-level"
JOBS = [
    (f"{IAL}/physics/wph15/past-papers/2021-01/WPH15-01", "frozen_text"),
    (f"{IAL}/physics/wph15/past-papers/2021-01/WPH15-01", "boldwaive"),
    (f"{IAL}/biology/wbi15/past-papers/2026-06/WBI15-01A", "frozen_text"),
    (f"{IAL}/biology/wbi15/past-papers/2026-06/WBI15-01A", "booklet"),
    (f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01", "frozen_text"),
    (f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01", "ms_legacy24"),
    (f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01", "ms_headerrow"),
    (f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01", "frozen_text"),
    (f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01", "ocr_raster"),
]


def main():
    rep = json.load(open(REPORT)) if os.path.exists(REPORT) else {}
    only = sys.argv[1:] or None
    for dirkey, route in JOBS:
        key = f"{dirkey}::{route}"
        if only and not any(o in key for o in only):
            continue
        if rep.get(key, {}).get("done"):
            print(f"skip {key}")
            continue
        print(f"=== {key}", flush=True)
        try:
            r = subprocess.run([sys.executable, WORKER, dirkey, route],
                               capture_output=True, text=True, timeout=1800)
            if r.returncode != 0:
                entry = {"done": True, "ok": False,
                         "error": r.stderr[-600:]}
            else:
                try:
                    entry = {"done": True,
                             **json.loads(r.stdout.strip().splitlines()[-1])}
                except Exception:  # noqa: BLE001
                    entry = {"done": True, "ok": False,
                             "error": r.stdout[-600:]}
        except subprocess.TimeoutExpired:
            entry = {"done": True, "ok": False, "error": "timeout 1800s"}
        rep[key] = entry
        json.dump(rep, open(REPORT, "w"), indent=1)
        brief = {k: entry.get(k) for k in
                 ("ok", "error_type", "error", "n_rows", "pngs", "chains",
                  "marks_sum", "secs") if k in entry}
        if "error" in brief and brief["error"]:
            brief["error"] = str(brief["error"])[:200]
        print(f"    -> {json.dumps(brief)}", flush=True)
    print("REPORT COMPLETE")


if __name__ == "__main__":
    main()
