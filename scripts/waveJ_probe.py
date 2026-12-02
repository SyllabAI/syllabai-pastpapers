#!/usr/bin/env python3
"""waveJ_probe.py — Task-46 Wave J Phase-A probe orchestrator.

Scope: the 73 non-choice queued dirs of record (addendum-33 "Remaining queue
after Wave I-b": text 36, run-max 18, chain-empty 11, scanned 1, no-qp 2,
other 5). Probe matrix per recorded class on the recorded routes; frozen
baseline re-confirms the class of record. Fresh interpreter per render
(waveJ_worker.py subprocess); stage trees OUTSIDE the repo; zero mutation.

Resume-safe: results keyed "<dir>::<route>" in waveJ_stage/probe_report.json;
completed pairs are skipped on re-run.
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/waveJ_stage"
PROBE = f"{STAGE}/probe"
WORKER = f"{ROOT}/scripts/waveJ_worker.py"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()

ROUTES = {
    "text": [
        ("frozen", {}),
        ("ratified", {"ref_check": "ratified"}),
    ],
    "chain-empty": [
        ("frozen", {}),
        ("qp_leg24", {"qp_marker_mode": "legacy24"}),
        ("qp_leg24_ms_leg24", {"qp_marker_mode": "legacy24",
                               "ms_marker_mode": "legacy24"}),
    ],
    "scanned": [
        ("frozen", {}),
        ("ocr_raster_ratified", {"ref_check": "ratified",
                                 "qp_text_source": "ocr",
                                 "qp_scan": "raster"}),
    ],
    "run-max": [
        ("frozen", {}),
        ("ms_leg24", {"ms_marker_mode": "legacy24"}),
    ],
    "other": [("frozen", {})],
    "no-qp": [],  # source-gap class: no render possible, forensics separately
}

# per-dir second-iteration routes (probe v2): combined recorded routes for
# dirs whose first-iteration refusal moved past the ref gate
ROUTE_OVERRIDES = {
    "2020-11/4CP0-2A": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2022-06/4CP0-02A": [("ratified_msleg24", {"ref_check": "ratified",
                                               "ms_marker_mode": "legacy24"})],
    "2022-06/4CP0-2A": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2022-06/4CP0-2C": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2025-06/4CP0-02": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2020-11/4CP0-2B": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2020-11/4CP0-2C": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2022-06/4CP0-2B": [("ratified_msleg24", {"ref_check": "ratified",
                                              "ms_marker_mode": "legacy24"})],
    "2025-06/4WSD4-1C": [("ratified_msleg24", {"ref_check": "ratified",
                                               "ms_marker_mode": "legacy24"})],
    "2012-06/4HB0-01": [("ratified_qpleg24", {"ref_check": "ratified",
                                              "qp_marker_mode": "legacy24"})],
    "2012-06/4HB0-02": [("ratified_qpleg24", {"ref_check": "ratified",
                                              "qp_marker_mode": "legacy24"})],
}


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(f"{STAGE}/probe.log", "a") as f:
        f.write(line + "\n")


def load_report():
    path = f"{STAGE}/probe_report.json"
    if os.path.exists(path):
        return json.load(open(path))
    return {}


def save_report(rep):
    tmp = f"{STAGE}/probe_report.json.tmp"
    json.dump(rep, open(tmp, "w"), indent=1)
    os.replace(tmp, f"{STAGE}/probe_report.json")


def run_one(rec, route_name, route_args, rep):
    key = f"{rec['dir']}::{route_name}"
    if key in rep and (rep[key].get("ok") or rep[key].get("error")):
        return rep[key]
    sides = [t for t in ("qp", "ms") if rec["files"].count(f"{t}.pdf")]
    args = {
        "qp": f"{REPO}/{rec['full']}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{rec['full']}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{rec['full']}/manifest.yaml",
        "out": f"{PROBE}/{rec['lane']}_{rec['dir'].replace('/', '_')}/{route_name}",
        "sides": sides,
        "session": rec["dir"].split("/")[0],
        "paper_code": rec["dir"].split("/")[1],
        "repo_dir": rec["full"],
        "head_sha": HEAD,
    }
    args.update(route_args)
    os.makedirs(args["out"], exist_ok=True)
    a_path = f"{args['out']}/_args.json"
    r_path = f"{args['out']}/_result.json"
    json.dump(args, open(a_path, "w"), indent=1)
    t0 = time.time()
    p = subprocess.run([sys.executable, WORKER, a_path, r_path],
                       capture_output=True, text=True, timeout=900)
    dt = round(time.time() - t0, 1)
    if not os.path.exists(r_path):
        rec_out = {"ok": False, "error": f"worker crashed: {p.stderr[-500:]}",
                   "error_type": "WorkerCrash", "sides": sides, "sec": dt}
    else:
        rec_out = json.load(open(r_path))
        rec_out["sides"] = sides
        rec_out["sec"] = dt
    rec_out["route"] = route_name
    rec_out["route_args"] = route_args
    rep[key] = rec_out
    save_report(rep)
    status = "OK" if rec_out.get("ok") else f"REFUSE[{rec_out.get('error_type')}]"
    err = rec_out.get("error") or ""
    log(f"{rec['dir']} ({rec['cls']}) {route_name} {sides} -> {status} "
        f"{dt}s {err[:120]}")
    return rec_out


def main():
    os.makedirs(PROBE, exist_ok=True)
    queue = json.load(open(f"{STAGE}/queue73_resolved.json"))
    rep = load_report()
    todo = []
    for rec in queue:
        routes = ROUTE_OVERRIDES.get(rec["dir"], ROUTES[rec["cls"]])
        for route_name, route_args in routes:
            key = f"{rec['dir']}::{route_name}"
            if key not in rep:
                todo.append((rec, route_name, route_args))
    log(f"Wave J probe start: {len(queue)} dirs, {len(todo)} renders queued "
        f"(HEAD {HEAD[:10]})")
    for i, (rec, route_name, route_args) in enumerate(todo):
        try:
            run_one(rec, route_name, route_args, rep)
        except subprocess.TimeoutExpired:
            log(f"{rec['dir']} {route_name} TIMEOUT(900s)")
            rep[f"{rec['dir']}::{route_name}"] = {
                "ok": False, "error": "timeout 900s", "error_type": "Timeout"}
            save_report(rep)
        if (i + 1) % 10 == 0:
            log(f"progress: {i + 1}/{len(todo)}")
    log("Wave J probe complete")
    # quick class x route outcome matrix
    matrix = {}
    for rec in queue:
        for route_name, _ra in ROUTES[rec["cls"]]:
            key = f"{rec['dir']}::{route_name}"
            r = rep.get(key)
            if r is None:
                st = "missing"
            else:
                st = "green" if r.get("ok") else r.get("error_type", "?")
            matrix.setdefault(rec["cls"], Counter())[f"{route_name}:{st}"] += 1
    json.dump({k: dict(v) for k, v in matrix.items()},
              open(f"{STAGE}/probe_matrix.json", "w"), indent=1)
    log("matrix written to probe_matrix.json")


if __name__ == "__main__":
    main()
