#!/usr/bin/env python3
"""waveL_probe.py — Task-46 Wave L probe orchestrator (resume-safe).

Baseline phase: frozen routes reproduce each Wave-L dir's refusal of record
(K2 chain-empty, K4 ref-mismatch/run-not-1..N, K10 MS run max 18 != 27) or
go green (K11b — the K-b-placed QP sides were never probeable before).
Candidate phase: per-class candidate instrumentation routes (waveL_patches).

Inputs: PDFs/manifests materialized at waveL_stage/blobs/<full>/ (git
cat-file from HEAD 839584c7 — all blobs local); the worker stamps
provenance from repo_dir + head_sha (metadata only). Stage trees OUTSIDE
the repo; fresh interpreter per render; zero repo mutation.
"""
import json
import os
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/waveL_stage/l_probe"
BLOBS = f"{ROOT}/waveL_stage/blobs"
WORKER = f"{REPO}/scripts/waveL_worker.py"
if not os.path.exists(WORKER):
    WORKER = f"{ROOT}/waveL_stage/wavek_worker.py"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()

BASELINE = {
    "K2": [("frozen", {})],
    "K4": [("frozen", {}),
           ("ratified_qpleg24", {"ref_check": "ratified",
                                 "qp_marker_mode": "legacy24"})],
    "K10": [("frozen", {})],
    "K11b": [("frozen", {})],
}

CANDIDATE = {
    "K2": [("k2_taskheader", {"patch": "K2",
                              "qp_marker_mode": "taskheader",
                              "ms_marker_mode": "taskheader"})],
    "K4": [],  # body-anchored route: own forensics session (flagged)
    "K10": [("k10_msocr", {"patch": "K10", "ms_marker_mode": "msocr"})],
    "K11b": [("ratified", {"ref_check": "ratified"})],
}


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(f"{STAGE}/probe.log", "a") as f:
        f.write(line + "\n")


def load_report():
    p = f"{STAGE}/report.json"
    if os.path.exists(p):
        return json.load(open(p))
    return {}


def save_report(rep):
    tmp = f"{STAGE}/report.json.tmp"
    json.dump(rep, open(tmp, "w"), indent=1)
    os.replace(tmp, f"{STAGE}/report.json")


def run_one(rec, route_name, route_args, rep):
    key = f"{rec['dir']}::{route_name}"
    if key in rep and (rep[key].get("ok") or rep[key].get("error")):
        return rep[key]
    sides = rec["sides"]
    b = f"{BLOBS}/{rec['full']}"
    args = {
        "qp": f"{b}/qp.pdf" if "qp" in sides else None,
        "ms": f"{b}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{b}/manifest.yaml",
        "out": f"{STAGE}/render/{rec['kcls']}_{rec['dir'].replace('/', '_')}"
               f"/{route_name}",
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
    try:
        p = subprocess.run([sys.executable, WORKER, a_path, r_path],
                           capture_output=True, text=True, timeout=900)
        dt = round(time.time() - t0, 1)
        if not os.path.exists(r_path):
            rec_out = {"ok": False,
                       "error": f"worker crashed: {p.stderr[-2000:]}",
                       "error_type": "WorkerCrash", "sides": sides, "sec": dt}
        else:
            rec_out = json.load(open(r_path))
            rec_out["sides"] = sides
            rec_out["sec"] = dt
    except subprocess.TimeoutExpired:
        rec_out = {"ok": False, "error": "timeout 900s", "error_type": "Timeout",
                   "sides": sides}
    rec_out["route"] = route_name
    rec_out["route_args"] = route_args
    rec_out["kcls"] = rec["kcls"]
    rec_out["cls"] = rec.get("cls")
    rep[key] = rec_out
    save_report(rep)
    status = "OK" if rec_out.get("ok") else f"REFUSE[{rec_out.get('error_type')}]"
    err = rec_out.get("error") or ""
    log(f"{rec['dir']} ({rec['kcls']}) {route_name} {sides} -> "
        f"{status} {rec_out.get('sec', '?')}s {err[:140]}")
    return rec_out


def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    os.makedirs(STAGE, exist_ok=True)
    queue = json.load(open(f"{ROOT}/waveL_stage/queue_l.json"))
    table = BASELINE if phase == "baseline" else CANDIDATE
    rep = load_report()
    todo = []
    for rec in queue:
        if only and rec["kcls"] not in only:
            continue
        for route_name, route_args in table.get(rec["kcls"], []):
            key = f"{rec['dir']}::{route_name}"
            if key not in rep:
                todo.append((rec, route_name, route_args))
    log(f"Wave L {phase} probe: {len(todo)} renders queued (HEAD {HEAD[:10]})")
    for i, (rec, route_name, route_args) in enumerate(todo):
        run_one(rec, route_name, route_args, rep)
        if (i + 1) % 5 == 0:
            log(f"progress: {i + 1}/{len(todo)}")
    log(f"Wave L {phase} probe complete")


if __name__ == "__main__":
    main()
