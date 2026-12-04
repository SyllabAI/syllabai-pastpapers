#!/usr/bin/env python3
"""task46_39_waveL_exec.py — Task-46 Wave L Phase A (addendum-39 proposal
ratified, operator 'Ratify' 2026-12-04 trace 1a24092708dce07d): render the
13 green dirs on the COMMITTED lib (repo scripts/ at the lib commit of the
lane), per-dir det2 x2 fresh-interpreter renders + byte-exact trees,
probe-tree comparison modulo the provenance stamp, and the addendum-16
10-gate QA with the addendum-39 probe projections of record. Stage trees
OUTSIDE the repo (waveL_stage/l_render/); zero repo mutation; resume-safe.

Wave L environment (addendum-39 lesson of record): renders read the
qp/ms/manifest blobs from waveL_stage/blobs/<full>/ (cat-file-extracted,
sha-asserted); repo_dir/head_sha stay metadata-only. The provenance head
is PINNED per lane to the lane's lib commit of record (the Wave I-b
lesson): L-a -> lib commit A (taskheader), L-b -> lib commit B (msocr),
L-c -> lib commit B (no lib change for the ratified route; the last lib
commit of record is the pin, the Wave J convention).

Lanes of record:
  L-a  10 dirs — 4IT1-02 sessions 2019-06..2025-11 on the taskheader
       route {qp_marker_mode: taskheader, ms_marker_mode: taskheader}
       (probe route k2_taskheader, K2)
  L-b  1 dir — 2025-06/4WM2H-01 on the msocr route
       {ms_marker_mode: msocr} (probe route k10_msocr, K10)
  L-c  2 dirs — 2023-06/4CP0-2B/2C on the ratified route
       {ref_check: ratified} (probe route ratified, K11b; frozen-
       equivalent otherwise)

Gates per dir:
  G1  render1 ok (no refusal)
  G2  det2: render2 whole-images-tree byte-exact vs render1
  G3  probe-tree equal modulo src.repo stamp (probe @the addendum-39
      probe head; exec stamps the lane's lib-commit pin) + per-file PNG
      digest equality
  G4  schema parity vs the 2019-06/4AC1-01 Wave I reference row keys
  G5  provenance: stamp syllabai-pastpapers@<pin> on EVERY row,
      src.path == <dir>/<tag>.pdf, source_pdf.sha256 == the repo blob
  G6  prestate zero-image (no images/ dir at HEAD)
  G7  INDEX==tree (row file set == actual PNG set, no extras)
  G8  projections == addendum-39 probe record (rows/kinds/page/cont/
      chain/marks_sum/pngs per side)
  G9  chain complete 1..max per side (n == max, min == 1)
  G10 marks-vs-printed where the probe recorded printed totals (K10 qp
      100, K11b qp 80) / for K2 the per-task QP-footer == MS-total
      reconciliation of record re-asserted per session (both sides sum
      to the printed 100 — the k2_qp_footers_ci.json ==
      k2_ms_totals_widened.json evidence pair)

Usage: task46_39_waveL_exec.py <lane>   (lane in l_a|l_b|l_c)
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
BLOBS = f"{ROOT}/waveL_stage/blobs"
STAGE = f"{ROOT}/waveL_stage/l_render"
WORKER = f"{REPO}/scripts/task46_36_worker.py"
LIBDIR = f"{REPO}/scripts"          # the COMMITTED lib (HEAD scripts/)
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()

QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveL_stage/queue_l.json"))}
PROBE = json.load(open(f"{ROOT}/waveL_stage/l_probe/report.json"))

LANES = {
    "l_a": {
        "dirs": [f"{s}/4IT1-02" for s in
                 ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
                  "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
        "route": {"qp_marker_mode": "taskheader", "ms_marker_mode": "taskheader"},
        "probe_route": "k2_taskheader",
        "pin": "lib_a",       # resolved to the lib commit sha by --pin
        "kcls": "K2",
        "g10": "k2_reconciliation",
    },
    "l_b": {
        "dirs": ["2025-06/4WM2H-01"],
        "route": {"ms_marker_mode": "msocr"},
        "probe_route": "k10_msocr",
        "pin": "lib_b",
        "kcls": "K10",
        "g10": "printed",
    },
    "l_c": {
        "dirs": ["2023-06/4CP0-2B", "2023-06/4CP0-2C"],
        "route": {"ref_check": "ratified"},
        "probe_route": "ratified",
        "pin": "lib_b",       # no lib change; the last lib commit of record
        "kcls": "K11b",
        "g10": "printed",
    },
}

# pinned provenance heads, loaded from waveL_stage/l_render/pins.json
# (written by the driver task46_39_run.py after each lib commit; the
# Wave I-b lesson: Phase A/B pin the provenance head to the lib commit)
PINS = {}


def load_pins():
    p = f"{ROOT}/waveL_stage/l_render/pins.json"
    if os.path.exists(p):
        PINS.update(json.load(open(p)))

REF_ROW_KEYS = None


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:300]}")
    return r.stdout


def ensure_blobs(dirkey):
    full = QUEUE[dirkey]["full"]
    files = [n for n in git("ls-tree", "--name-only", f"HEAD:{full}").splitlines()
             if n.strip() and n != "images"]
    os.makedirs(f"{BLOBS}/{full}", exist_ok=True)
    for f in files:
        if f in ("qp.pdf", "ms.pdf", "manifest.yaml"):
            dst = f"{BLOBS}/{full}/{f}"
            if os.path.exists(dst):
                continue
            data = subprocess.run(
                ["git", "cat-file", "blob", f"HEAD:{full}/{f}"],
                cwd=REPO, capture_output=True, check=True).stdout
            with open(dst, "wb") as fh:
                fh.write(data)
    return full


def tree_state(images_dir):
    """{rel_path: sha256} over the images/ tree (files only)."""
    out = {}
    for root, _dirs, files in os.walk(images_dir):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, images_dir).replace(os.sep, "/")] = \
                sha256_file(p)
    return out


def render(dirkey, tag, out, head_sha):
    full = ensure_blobs(dirkey)
    sides = QUEUE[dirkey]["sides"]
    a = {
        "lib_dir": LIBDIR,
        "qp": f"{BLOBS}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{BLOBS}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{BLOBS}/{full}/manifest.yaml",
        "out": out, "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": head_sha,
    }
    lane = sys.argv[1]
    a.update(LANES[lane]["route"])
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


def probe_dirkey(lane, dirkey):
    rec = QUEUE[dirkey]
    kcls = LANES[lane]["kcls"]
    route = LANES[lane]["probe_route"]
    return (f"{ROOT}/waveL_stage/l_probe/render/"
            f"{kcls}_{dirkey.replace('/', '_')}/{route}")


def k2_reconciliation_ok(dirkey):
    """G10 for the K2 lane: the per-task QP-footer == MS-total
    reconciliation of record (the addendum-39 evidence pair), re-asserted
    per session — per-task dict equality and both sides summing to the
    printed 100."""
    session = dirkey.split("/")[0]
    qp = json.load(open(f"{ROOT}/waveL_stage/l_probe/k2_qp_footers_ci.json"))
    ms = json.load(open(f"{ROOT}/waveL_stage/l_probe/k2_ms_totals_widened.json"))
    assert session in qp and session in ms, f"{session}: no reconciliation record"
    qd = qp[session]
    md = dict((c, n) for c, n in ms[session])
    if qd != md:
        return False, f"qp {qd} != ms {md}"
    if sum(qd.values()) != 100 or sum(md.values()) != 100:
        return False, f"sums qp {sum(qd.values())} ms {sum(md.values())} != 100"
    return True, f"reconciliation EXACT ({len(qd)} tasks, both sum 100)"


def qa(lane, dirkey, r1_out, pin_sha):
    full = QUEUE[dirkey]["full"]
    sides = QUEUE[dirkey]["sides"]
    stamp = f"syllabai-pastpapers@{pin_sha[:10]}"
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

    # G5 provenance stamp + paths + source pdf sha (vs the stage blob AND
    # the repo blob)
    ok_stamp, ok_path, ok_sha, ok_blob = True, True, True, True
    for r in erows:
        if r["src"]["repo"] != stamp:
            ok_stamp = False
        tag = r["kind"]
        if r["src"]["path"] != f"{full}/{tag}.pdf":
            ok_path = False
        sp = r["render"]["source_pdf"]["sha256"]
        if sp != sha256_file(f"{BLOBS}/{full}/{tag}.pdf"):
            ok_sha = False
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{full}/{tag}.pdf"],
            cwd=REPO, capture_output=True, check=True).stdout
        if hashlib.sha256(blob).hexdigest() != sp:
            ok_blob = False
    g["G5_stamp"] = ok_stamp
    g["G5_path"] = ok_path
    g["G5_source_sha"] = ok_sha
    g["G5_blob_parity"] = ok_blob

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
    pk = f"{dirkey}::{LANES[lane]['probe_route']}"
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
        if pt and LANES[lane]["g10"] == "printed":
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
    if LANES[lane]["g10"] == "k2_reconciliation":
        ok, msg = k2_reconciliation_ok(dirkey)
        g["G10_k2_reconciliation"] = ok
        g["G10_k2_detail"] = msg

    # G3 probe-tree equality modulo stamp
    pbase = probe_dirkey(lane, dirkey)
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


def run_dir(lane, dirkey):
    safe = dirkey.replace("/", "_")
    rep_path = f"{STAGE}/{lane}/reports/{safe}.json"
    os.makedirs(f"{STAGE}/{lane}/reports", exist_ok=True)
    if os.path.exists(rep_path):
        rep = json.load(open(rep_path))
        if rep.get("phaseA_done") and rep.get("all_gates"):
            return dirkey, True, "cached"
    pin_sha = PINS[LANES[lane]["pin"]]
    r1 = render(dirkey, "r1", f"{STAGE}/{lane}/{safe}/r1", pin_sha)
    if not r1.get("ok"):
        rep = {"phaseA_done": False, "error": r1.get("error")}
        json.dump(rep, open(rep_path, "w"), indent=1)
        return dirkey, False, f"render1 refused: {r1.get('error')}"
    r2 = render(dirkey, "r2", f"{STAGE}/{lane}/{safe}/r2", pin_sha)
    t1 = tree_state(f"{STAGE}/{lane}/{safe}/r1/images")
    t2 = tree_state(f"{STAGE}/{lane}/{safe}/r2/images")
    det2 = (t1 == t2) and r2.get("ok")
    gates = qa(lane, dirkey, f"{STAGE}/{lane}/{safe}/r1", pin_sha)
    gates["G1_ok"] = True
    gates["G2_det2"] = det2
    gate_bools = {k: v for k, v in gates.items()
                  if k.startswith("G") and isinstance(v, bool)}
    allok = all(gate_bools.values())
    rep = {"phaseA_done": True, "all_gates": allok, "gates": gates,
           "lane": lane, "pin": pin_sha[:10], "sec": r1["sec"],
           "head": HEAD[:10]}
    json.dump(rep, open(rep_path, "w"), indent=1)
    bad = [k for k, v in gate_bools.items() if v is False]
    return dirkey, allok, (f"ALL GATES GREEN ({r1['sec']}s)" if allok
                           else f"FAIL gates: {bad}")


def main():
    lane = sys.argv[1]
    assert lane in LANES, lane
    load_pins()
    pin_sha = PINS[LANES[lane]["pin"]]
    assert pin_sha, f"pin {LANES[lane]['pin']} not injected"
    if lane == "l_a":
        assert HEAD.startswith(pin_sha[:10]), \
            f"HEAD {HEAD[:10]} != lib commit A pin {pin_sha[:10]}"
    if lane in ("l_b", "l_c"):
        blob_head = subprocess.run(
            ["git", "rev-parse", "HEAD:scripts/pp_2121_trim_lib.py"],
            cwd=REPO, capture_output=True, text=True).stdout.strip()
        blob_pin = subprocess.run(
            ["git", "rev-parse", f"{pin_sha}:scripts/pp_2121_trim_lib.py"],
            cwd=REPO, capture_output=True, text=True).stdout.strip()
        assert blob_head == blob_pin, \
            f"lib blob drift: HEAD {blob_head[:12]} != pin {blob_pin[:12]}"
    os.makedirs(f"{STAGE}/{lane}", exist_ok=True)
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    dirs = [d for d in LANES[lane]["dirs"] if not only or d in only]
    log(f"Wave L Phase A [{lane}]: {len(dirs)} dirs queued "
        f"(provenance pin {pin_sha[:10]})")
    with ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(lambda d: run_dir(lane, d), sorted(dirs)))
    for key, ok, msg in results:
        log(f"{key}: {'PASS' if ok else 'FAIL'} {msg}")
    rep_dir = f"{STAGE}/{lane}/reports"
    done = {}
    for f in os.listdir(rep_dir):
        if f.endswith(".json"):
            done[f[:-5]] = json.load(open(f"{rep_dir}/{f}"))
    n = sum(1 for v in done.values()
            if v.get("phaseA_done") and v.get("all_gates"))
    log(f"Phase A [{lane}] done: {n}/{len(dirs)} all-gates-green")
    json.dump(done, open(f"{STAGE}/{lane}/phaseA_report.json", "w"),
              indent=1)
    if n != len(dirs):
        sys.exit(1)


if __name__ == "__main__":
    main()
