#!/usr/bin/env python3
"""task46_41_k4_probe.py — Wave M (K4) route probe orchestrator.

Runs the worker (fresh interpreter per dir x route) and maintains
probe/probe_report.json. Resume-safe: completed keys are skipped.
"""
import json
import os
import subprocess
import sys

ROOT = "/home/z/my-project/wave_m_k4"
WORKER = f"{ROOT}/probe/task46_41_k4_worker.py"
REPORT = f"{ROOT}/probe/probe_report.json"

DIRS = ["2012-06/4HB0-01", "2012-06/4HB0-02"]
ROUTES = ["frozen_text", "ocr_default", "ocr_widest"]


def main():
    rep = json.load(open(REPORT)) if os.path.exists(REPORT) else {}
    only = sys.argv[1:] or None
    for dirkey in DIRS:
        for route_name in ROUTES:
            key = f"{dirkey}::{route_name}"
            if only and key not in only:
                continue
            if rep.get(key, {}).get("done"):
                print(f"skip {key}")
                continue
            print(f"=== {key}", flush=True)
            r = subprocess.run([sys.executable, WORKER, dirkey, route_name],
                               capture_output=True, text=True, timeout=1800)
            if r.returncode != 0:
                entry = {"done": True, "ok": False, "error": r.stderr[-500:]}
            else:
                try:
                    entry = {"done": True,
                             **json.loads(r.stdout.strip().splitlines()[-1])}
                except Exception:  # noqa: BLE001
                    entry = {"done": True, "ok": False,
                             "error": r.stdout[-500:]}
            rep[key] = entry
            json.dump(rep, open(REPORT, "w"), indent=1)
            print(f"    -> {entry}", flush=True)
    print("REPORT COMPLETE")


if __name__ == "__main__":
    main()
