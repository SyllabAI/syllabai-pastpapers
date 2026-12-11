#!/usr/bin/env python3
"""task46_43_wn_probe.py — Wave N route probe orchestrator.

Runs the worker (fresh interpreter per dir x route) over the 16-dir
WPH/WBI11-16 refusal queue and maintains wave_n_stage/probe_report.json.
Resume-safe: completed keys are skipped.

Routes: frozen_text for all 16 (the re-gate of record); ocr_raster for
the 3 scanned-QP dirs; ocr_vector fallback only if raster fails.
"""
import json
import os
import subprocess
import sys

STAGE = "/home/z/my-project/wave_n_stage"
WORKER = f"{STAGE}/task46_43_wn_worker.py"
REPORT = f"{STAGE}/probe_report.json"

IAL = "past-papers/pearson-edexcel/international-a-level"
DIRS = [
    f"{IAL}/biology/wbi13/past-papers/2020-10/WBI13-01",
    f"{IAL}/biology/wbi13/past-papers/2023-06/WBI13-01",
    f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01",
    f"{IAL}/biology/wbi15/past-papers/2025-06/WBI15-01",
    f"{IAL}/biology/wbi15/past-papers/2026-06/WBI15-01A",
    f"{IAL}/biology/wbi16/past-papers/2019-06/WBI16-01",
    f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01",
    f"{IAL}/physics/wph12/past-papers/2025-10/WPH12-01A",
    f"{IAL}/physics/wph14/past-papers/2019-06/WPH14-01",
    f"{IAL}/physics/wph14/past-papers/2025-10/WPH14-01A",
    f"{IAL}/physics/wph15/past-papers/2019-06/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2021-01/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01A",
    f"{IAL}/physics/wph15/past-papers/2026-01/WPH15-01",
    f"{IAL}/physics/wph16/past-papers/2019-06/WPH16-01",
]
SCANNED = [
    f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01",
    f"{IAL}/physics/wph15/past-papers/2019-06/WPH15-01",
    f"{IAL}/physics/wph16/past-papers/2019-06/WPH16-01",
]


def jobs():
    for d in DIRS:
        yield d, "frozen_text"
    for d in SCANNED:
        yield d, "ocr_raster"


def main():
    rep = json.load(open(REPORT)) if os.path.exists(REPORT) else {}
    only = sys.argv[1:] or None
    for dirkey, route in jobs():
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
                 ("ok", "error_type", "error", "n_rows", "pngs",
                  "marks_sum", "secs") if k in entry}
        if "error" in brief and brief["error"]:
            brief["error"] = str(brief["error"])[:200]
        print(f"    -> {json.dumps(brief)}", flush=True)
    print("REPORT COMPLETE")


if __name__ == "__main__":
    main()
