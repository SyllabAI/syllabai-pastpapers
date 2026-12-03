#!/usr/bin/env python3
"""task46_36_wavek_exec.py — Task-46 Wave K Phase A (addendum-36 K-a
ratified): render the 16 green dirs on the COMMITTED lib (repo scripts/ at
the lib commit bd4224af), per-dir det2 x2 fresh-interpreter renders +
byte-exact trees, probe-tree comparison modulo the provenance stamp, and
the rebuilt addendum-16 10-gate QA with the addendum-36 probe projections
of record. Stage trees OUTSIDE the repo (waveJ_stage/k_render/); zero repo
mutation; resume-safe (per-dir report entries).

Gates per dir:
  G1  render1 ok (no refusal)
  G2  det2: render2 whole-images-tree byte-exact vs render1
  G3  probe-tree equal modulo src.repo stamp (probe @9f1bf9ac era; exec
      stamps the lib commit bd4224af0e) + per-file PNG digest equality
  G4  schema parity vs the 2019-06/4AC1-01 Wave I reference row keys
  G5  provenance: stamp syllabai-pastpapers@bd4224af0e on EVERY row,
      src.path == <dir>/<tag>.pdf, source_pdf.sha256 == the repo blob
  G6  prestate zero-image (no images/ dir at HEAD)
  G7  INDEX==tree (row file set == actual PNG set, no extras)
  G8  projections == addendum-36 probe record (rows/kinds/page/cont/chain/
      marks_sum/pngs per side)
  G9  chain complete 1..max per side (n == max, min == 1)
  G10 marks-vs-printed where the probe recorded printed totals
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/waveJ_stage/k_render"
WORKER = f"{ROOT}/scripts/task46_36_worker.py"
LIBDIR = f"{REPO}/scripts"          # the COMMITTED Wave K lib
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()
# NOTE: the assert lives in main() — Phase B imports this module for the
# ROUTES of record after HEAD has moved past the lib commit (images commits)
STAMP = f"syllabai-pastpapers@{HEAD[:10]}"

MAN = {}
for _line in open(f"{ROOT}/scripts/_pp_all_manifests.txt"):
    _p = _line.strip()
    if _p.endswith("/manifest.yaml"):
        MAN[_p[:-len("/manifest.yaml")]] = _p

# routes of record (addendum-36 candidate table; the lib carries the
# instrumentations — route args select the modes; empty = default paths
# where the K edit IS the default-path change)
ROUTES = {
    "2019-06/4CP0-02": {},
    "2020-11/4CP0-2A": {"ms_marker_mode": "qsort+sizefloor10",
                        "ref_check": "ratified"},
    "2020-11/4CP0-2B": {"ms_marker_mode": "qsort+sizefloor10"},
    "2020-11/4CP0-2C": {"ms_marker_mode": "qsort+sizefloor10"},
    "2022-06/4CP0-02A": {"ms_marker_mode": "qsort", "ref_check": "ratified"},
    "2022-06/4CP0-2A": {"ms_marker_mode": "qsort", "ref_check": "ratified"},
    "2022-06/4CP0-2B": {"ms_marker_mode": "qsort"},
    "2022-06/4CP0-2C": {"ms_marker_mode": "qsort", "ref_check": "ratified"},
    "2025-06/4CP0-02": {"ms_marker_mode": "sizefloor10",
                        "ref_check": "ratified"},
    "2011-06/4HB0-02": {"qp_marker_mode": "oldtemplate"},
    "2023-01/4ET1-01": {"qp_marker_mode": "booklet",
                        "ms_marker_mode": "booklet"},
    "2023-01/4ET1-01R": {"qp_marker_mode": "booklet",
                         "ms_marker_mode": "booklet"},
    "2015-06/4HB0-02": {},
    "2017-06/4HB0-01": {},
    "2025-06/4WPH1-1P": {"qp_marker_mode": "boldwaive",
                         "ms_marker_mode": "legacy24"},
    "2025-06/4EA1-01R": {"ms_marker_mode": "headerrow"},
}

PROBE = json.load(open(f"{ROOT}/waveJ_stage/k_probe/report.json"))
QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveJ_stage/queue_k.json"))}

# addendum-36 table qp marks of record (the probe marks_sum.qp projection)
REF_ROW_KEYS = None  # loaded lazily from the 2019-06/4AC1-01 reference


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def tree_state(images_dir):
    """{rel_path: sha256} over the images/ tree (files only)."""
    out = {}
    for root, _dirs, files in os.walk(images_dir):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, images_dir).replace(os.sep, "/")] = \
                sha256_file(p)
    return out


def render(dirkey, tag, out):
    full = QUEUE[dirkey]["full"]
    sides = QUEUE[dirkey]["sides"]
    a = {
        "lib_dir": LIBDIR,
        "qp": f"{REPO}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{full}/manifest.yaml",
        "out": out, "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": HEAD,
    }
    a.update(ROUTES[dirkey])
    os.makedirs(out, exist_ok=True)
    a_path, r_path = f"{out}/_args.json", f"{out}/_result.json"
    json.dump(a, open(a_path, "w"), indent=1)
    t0 = time.time()
    p = subprocess.run([sys.executable, WORKER, a_path, r_path],
                       capture_output=True, text=True, timeout=1200)
    dt = round(time.time() - t0, 1)
    assert os.path.exists(r_path), \
        f"{dirkey}/{tag}: worker crashed\n{p.stderr[-800:]}"
    r = json.load(open(r_path))
    r["sec"] = dt
    return r


def rows_of(out):
    return [json.loads(l) for l in open(f"{out}/images/INDEX.jsonl")]


def norm_row(r):
    r = json.loads(json.dumps(r))
    r.pop("src", None)
    return r


def probe_dirkey(dirkey, route):
    rec = QUEUE[dirkey]
    base = f"{ROOT}/waveJ_stage/k_probe/render/{rec['kcls']}_" \
           f"{dirkey.replace('/', '_')}/{route}"
    return base


def qa(dirkey, r1_out, probe_route):
    full = QUEUE[dirkey]["full"]
    sides = QUEUE[dirkey]["sides"]
    g = {}

    # G4 schema parity vs the Wave I reference
    global REF_ROW_KEYS
    if REF_ROW_KEYS is None:
        ref = subprocess.run(
            ["git", "show",
             "HEAD:past-papers/pearson-edexcel/international-gcse/accounting/4ac1/past-papers/2019-06/4AC1-01/images/INDEX.jsonl"],
            cwd=REPO, capture_output=True, text=True, check=True).stdout
        REF_ROW_KEYS = sorted(json.loads(ref.splitlines()[0]).keys())
    erows = rows_of(r1_out)
    g["G4_schema"] = all(sorted(r.keys()) == REF_ROW_KEYS for r in erows)

    # G5 provenance stamp + paths + source pdf sha
    ok_stamp, ok_path, ok_sha = True, True, True
    for r in erows:
        if r["src"]["repo"] != STAMP:
            ok_stamp = False
        tag = r["kind"]
        if r["src"]["path"] != f"{full}/{tag}.pdf":
            ok_path = False
        sp = r["render"]["source_pdf"]["sha256"]
        if sp != sha256_file(f"{REPO}/{full}/{tag}.pdf"):
            ok_sha = False
    g["G5_stamp"] = ok_stamp
    g["G5_path"] = ok_path
    g["G5_source_sha"] = ok_sha

    # G6 prestate zero-image at HEAD
    pre = subprocess.run(["git", "cat-file", "-e",
                          f"HEAD:{full}/images/INDEX.jsonl"],
                         cwd=REPO, capture_output=True)
    g["G6_prestate"] = pre.returncode != 0

    # G7 INDEX==tree
    files_in_idx = {r["file"] for r in erows}
    ts = tree_state(f"{r1_out}/images")
    files_on_disk = {k for k in ts if k != "INDEX.jsonl"}
    g["G7_index_tree"] = files_in_idx == files_on_disk
    g["G7_pngs"] = len(files_on_disk)

    # G8 projections vs the probe of record
    pk = f"{dirkey}::{probe_route}"
    assert pk in PROBE, pk
    probe = PROBE[pk]
    assert probe.get("ok"), f"{pk}: probe entry not green"
    ps = probe["summary"]
    checks = {
        "rows": len(erows) == ps["rows"],
        "rows_per_kind": ({k: sum(1 for r in erows if r["kind"] == k)
                           for k in ps["rows_per_kind"]}
                          == ps["rows_per_kind"]),
        "page_rows": sum(1 for r in erows
                         if r["render"]["render_kind"] == "page")
                   == ps["page_rows"],
        "cont_rows": sum(1 for r in erows
                         if r["render"]["render_kind"] == "cont")
                   == ps["cont_rows"],
        "pngs": len(files_on_disk) == ps["pngs"],
        "chain": True,
        "marks_sum": True,
    }
    # chain + marks per side
    for tag in sides:
        qs = sorted({qe["q"] for r in erows if r["kind"] == tag
                     for qe in r["render"]["questions"] if not qe["cont"]})
        want = ps["chain"].get(tag, {"min": None, "max": None, "n": 0})
        got = {"min": qs[0] if qs else None, "max": qs[-1] if qs else None,
               "n": len(qs)}
        if got != want:
            checks["chain"] = False
        marks = {}
        for r in erows:
            if r["kind"] != tag:
                continue
            for qe in r["render"]["questions"]:
                if qe.get("marks") is not None and qe["q"] not in marks:
                    marks[qe["q"]] = qe["marks"]
        if sum(marks.values()) != ps["marks_sum"].get(tag, 0):
            checks["marks_sum"] = False
        # G9 chain complete 1..max (accumulate over sides)
        _cc = bool(qs) and qs == list(range(1, qs[-1] + 1))
        checks["chain_complete"] = checks.get("chain_complete", True) and _cc
        # G10 marks vs printed totals where the probe recorded them
        pt = probe.get("printed_total_cands", {}).get(tag) or []
        if pt:
            if sum(marks.values()) != pt[0]:
                checks.setdefault("marks_printed", False)
    if "chain_complete" not in checks:
        checks["chain_complete"] = True
    if "marks_printed" not in checks:
        checks["marks_printed"] = True
    g["G8_projections"] = all(v for k, v in checks.items()
                              if k != "chain_complete")
    g["G9_chain_complete"] = checks["chain_complete"]
    g["G10_marks_printed"] = checks["marks_printed"]
    g["G8_detail"] = {k: v for k, v in checks.items()}

    # G3 probe-tree equality modulo stamp
    pbase = probe_dirkey(dirkey, probe_route)
    pidx = f"{pbase}/images/INDEX.jsonl"
    if os.path.isfile(pidx):
        prows = [norm_row(json.loads(l)) for l in open(pidx)]
        erows_n = [norm_row(r) for r in erows]
        g["G3_rows_mod_stamp"] = prows == erows_n
        pts = tree_state(f"{pbase}/images")
        png_eq = all(ts[k] == v for k, v in pts.items() if k != "INDEX.jsonl")
        g["G3_png_digests"] = png_eq
    else:
        g["G3_rows_mod_stamp"] = False
        g["G3_png_digests"] = False
    return g


def run_dir(dirkey):
    safe = dirkey.replace("/", "_")
    rep_path = f"{STAGE}/reports/{safe}.json"
    os.makedirs(f"{STAGE}/reports", exist_ok=True)
    if os.path.exists(rep_path):
        rep = json.load(open(rep_path))
        if rep.get("phaseA_done") and rep.get("all_gates"):
            return dirkey, True, "cached"
    route = {"2019-06/4CP0-02": "k1b_qprefix",
             "2020-11/4CP0-2A": "k1ac_qsort",
             "2020-11/4CP0-2B": "k1ac_qsort",
             "2020-11/4CP0-2C": "k1ac_qsort",
             "2022-06/4CP0-02A": "k1c_qsort",
             "2022-06/4CP0-2A": "k1c_qsort",
             "2022-06/4CP0-2B": "k1c_qsort",
             "2022-06/4CP0-2C": "k1c_qsort",
             "2025-06/4CP0-02": "k1a_sizefloor",
             "2011-06/4HB0-02": "k3_oldtemplate",
             "2023-01/4ET1-01": "k5_booklet",
             "2023-01/4ET1-01R": "k5_booklet",
             "2015-06/4HB0-02": "k6_for_optional",
             "2017-06/4HB0-01": "k7_own_total_row",
             "2025-06/4WPH1-1P": "k8_boldwaive_msleg24",
             "2025-06/4EA1-01R": "k9_header_row"}[dirkey]
    safe = dirkey.replace("/", "_")
    r1 = render(dirkey, "r1", f"{STAGE}/{safe}/r1")
    if not r1.get("ok"):
        rep = {"phaseA_done": False, "error": r1.get("error")}
        json.dump(rep, open(rep_path, "w"), indent=1)
        return dirkey, False, f"render1 refused: {r1.get('error')}"
    r2 = render(dirkey, "r2", f"{STAGE}/{safe}/r2")
    t1 = tree_state(f"{STAGE}/{safe}/r1/images")
    t2 = tree_state(f"{STAGE}/{safe}/r2/images")
    det2 = (t1 == t2) and r2.get("ok")
    gates = qa(dirkey, f"{STAGE}/{safe}/r1", route)
    gates["G1_ok"] = True
    gates["G2_det2"] = det2
    gate_bools = {k: v for k, v in gates.items()
                  if k.startswith("G") and isinstance(v, bool)}
    allok = all(gate_bools.values())
    rep = {"phaseA_done": True, "all_gates": allok, "gates": gates,
           "route": route, "sec": r1["sec"], "head": HEAD[:10]}
    json.dump(rep, open(rep_path, "w"), indent=1)
    bad = [k for k, v in gate_bools.items() if v is False]
    return dirkey, allok, (f"ALL GATES GREEN ({r1['sec']}s)" if allok
                           else f"FAIL gates: {bad}")


def main():
    assert HEAD.startswith("b016e603"), HEAD   # renders run AT the lib commit
    os.makedirs(STAGE, exist_ok=True)
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    dirs = [d for d in ROUTES if not only or d in only]
    log(f"Wave K Phase A: {len(dirs)} dirs queued (provenance {STAMP})")
    with ThreadPoolExecutor(max_workers=2) as ex:
        for key, ok, msg in ex.map(run_dir, sorted(dirs)):
            log(f"{key}: {'PASS' if ok else 'FAIL'} {msg}")
    rep_dir = f"{STAGE}/reports"
    done = {}
    if os.path.isdir(rep_dir):
        for f in os.listdir(rep_dir):
            if f.endswith(".json"):
                done[f[:-5]] = json.load(open(f"{rep_dir}/{f}"))
    n = sum(1 for v in done.values()
            if v.get("phaseA_done") and v.get("all_gates"))
    log(f"Phase A done: {n}/{len(ROUTES)} all-gates-green")
    json.dump(done, open(f"{STAGE}/phaseA_report.json", "w"), indent=1)
    if n != len(ROUTES):
        sys.exit(1)


if __name__ == "__main__":
    main()
