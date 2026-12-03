#!/usr/bin/env python3
"""wavek_probe.py — Task-46 Wave K probe orchestrator (resume-safe).

Phases:
  baseline  — frozen routes reproduce each residue dir's refusal of record
              (K4 also runs the addendum-34 v2 route ratified_qpleg24).
  candidate — per-class candidate instrumentation routes (wavek_patches).

Results keyed "<dir>::<route>" in waveJ_stage/k_probe/report.json; completed
pairs skipped on re-run. Fresh interpreter per render (wavek_worker.py);
stage trees OUTSIDE the repo; zero repo mutation. The 2 no-qp dirs (K11) are
source-gap class: no render possible, forensics separately.
"""
import json
import os
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/waveJ_stage/k_probe"
WORKER = f"{REPO}/scripts/wavek_worker.py"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()

BASELINE = {
    "K1": [("frozen", {}),
           ("ratified_msleg24", {"ref_check": "ratified",
                                 "ms_marker_mode": "legacy24"})],
    "K2": [("frozen", {})],
    "K3": [("frozen", {})],
    "K4": [("frozen", {}),
           ("ratified_qpleg24", {"ref_check": "ratified",
                                 "qp_marker_mode": "legacy24"})],
    "K5": [("frozen", {})],
    "K6": [("frozen", {})],
    "K7": [("frozen", {})],
    "K8": [("frozen", {})],
    "K9": [("frozen", {})],
    "K10": [("frozen", {})],
    "K11": [],  # source-gap: no render possible
}

CANDIDATE = {
    "K6": [("k6_for_optional", {"patch": "K6"})],
    "K7": [("k7_own_total_row", {"patch": "K7"})],
    "K8": [("k8_boldwaive", {"patch": "K8", "qp_marker_mode": "boldwaive"}),
           ("k8_boldwaive_msleg24", {"patch": "K8", "qp_marker_mode": "boldwaive",
                                     "ms_marker_mode": "legacy24"})],
    "K9": [("k9_header_row", {"patch": "K9", "ms_marker_mode": "headerrow"})],
    "K10": [],  # source-gap: acquisition route, no detection fix possible
    "K11": [],  # source-gap: QP fetch route
    # filled per-dir after the baseline + dumps (K1a/K1b/K1c, K5):
    "K2": [], "K3": [], "K4": [], "K5": [],
    "K1": [],  # per-dir overrides below
}

CANDIDATE_OVERRIDES = {
    "2019-06/4CP0-02": [("k1b_qprefix", {"patch": "K1b"})],
    "2020-11/4CP0-2A": [("k1ac_qsort", {"patch": "K1a+K1c",
                                        "ms_marker_mode": "qsort",
                                        "ref_check": "ratified"})],
    "2020-11/4CP0-2B": [("k1ac_qsort", {"patch": "K1a+K1c",
                                        "ms_marker_mode": "qsort"})],
    "2020-11/4CP0-2C": [("k1ac_qsort", {"patch": "K1a+K1c",
                                        "ms_marker_mode": "qsort"})],
    "2022-06/4CP0-02A": [("k1c_qsort", {"patch": "K1c",
                                        "ms_marker_mode": "qsort",
                                        "ref_check": "ratified"})],
    "2022-06/4CP0-2A": [("k1c_qsort", {"patch": "K1c",
                                       "ms_marker_mode": "qsort",
                                       "ref_check": "ratified"})],
    "2022-06/4CP0-2B": [("k1c_qsort", {"patch": "K1c",
                                       "ms_marker_mode": "qsort"})],
    "2022-06/4CP0-2C": [("k1c_qsort", {"patch": "K1c",
                                       "ms_marker_mode": "qsort",
                                       "ref_check": "ratified"})],
    "2025-06/4CP0-02": [("k1a_sizefloor", {"patch": "K1a",
                                           "ms_marker_mode": "sizefloor10",
                                           "ref_check": "ratified"})],
    "2011-06/4HB0-02": [("k3_oldtemplate", {"patch": "K3",
                                            "qp_marker_mode": "oldtemplate"})],
    "2023-01/4ET1-01": [("k5_booklet", {"patch": "K5",
                                        "qp_marker_mode": "booklet",
                                        "ms_marker_mode": "booklet"})],
    "2023-01/4ET1-01R": [("k5_booklet", {"patch": "K5",
                                         "qp_marker_mode": "booklet",
                                         "ms_marker_mode": "booklet"})],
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
    args = {
        "qp": f"{REPO}/{rec['full']}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{rec['full']}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{rec['full']}/manifest.yaml",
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
                       "error": f"worker crashed: {p.stderr[-500:]}",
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
    rec_out["cls"] = rec["cls"]
    rep[key] = rec_out
    save_report(rep)
    status = "OK" if rec_out.get("ok") else f"REFUSE[{rec_out.get('error_type')}]"
    err = rec_out.get("error") or ""
    log(f"{rec['dir']} ({rec['kcls']}/{rec['cls']}) {route_name} {sides} -> "
        f"{status} {rec_out.get('sec', '?')}s {err[:140]}")
    return rec_out


def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    os.makedirs(STAGE, exist_ok=True)
    queue = json.load(open(f"{ROOT}/waveJ_stage/queue_k.json"))
    table = BASELINE if phase == "baseline" else CANDIDATE
    rep = load_report()
    todo = []
    for rec in queue:
        if only and rec["kcls"] not in only:
            continue
        routes = (CANDIDATE_OVERRIDES.get(rec["dir"], [])
                  if phase == "candidate" else table.get(rec["kcls"], []))
        if phase != "candidate":
            routes = table.get(rec["kcls"], [])
        for route_name, route_args in routes:
            key = f"{rec['dir']}::{route_name}"
            if key not in rep:
                todo.append((rec, route_name, route_args))
    log(f"Wave K {phase} probe: {len(todo)} renders queued (HEAD {HEAD[:10]})")
    for i, (rec, route_name, route_args) in enumerate(todo):
        run_one(rec, route_name, route_args, rep)
        if (i + 1) % 10 == 0:
            log(f"progress: {i + 1}/{len(todo)}")
    log(f"Wave K {phase} probe complete")


if __name__ == "__main__":
    main()
