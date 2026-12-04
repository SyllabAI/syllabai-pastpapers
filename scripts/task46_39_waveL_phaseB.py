#!/usr/bin/env python3
"""task46_39_waveL_phaseB.py — Task-46 Wave L Phase B (addendum-39 proposal
ratified, operator 'Ratify' 2026-12-04 trace 1a24092708dce07d): per family
— render3 fresh-interpreter byte-exact vs the Phase A render1 (provenance
head PINNED to the lane's lib commit of record per the Wave I-b lesson),
copy the staged images/ trees into the repo worktree (the Wave L sparse
dirs are armed but unmaterialized — git-add of NEW files needs no blob
fetch), adds-only staging CONFINED to the family dirs, commit + push +
ls-remote verify. Resume-safe (per-family placed flags).

Families (3): ict/4it1 (10 dirs, +447 renders) — the K2 taskheader route;
mathematics-a/4xmaf-4xmah (1 dir, +88) — the K10 msocr route;
computer-science/4cp0 (2 dirs, +106) — the K11b ratified route
= 13 dirs / 641 PNGs / 13 INDEX.jsonl.

Usage: task46_39_waveL_phaseB.py <family>   (family in 4it1|4wm2h|4cp0)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/waveL_stage/l_render"

QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveL_stage/queue_l.json"))}
sys.path.insert(0, f"{ROOT}/scripts")
import task46_39_waveL_exec as EXEC  # noqa: E402  (LANES/routes of record)

FAMILIES = {
    "4it1": {
        "lane": "ict/4it1",
        "code": "4IT1",
        "dirs": [f"{s}/4IT1-02" for s in
                 ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
                  "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
        "pin": "lib_a",
        "lane_queued": 10,
        "lane_note": None,
    },
    "4wm2h": {
        "lane": "mathematics-a/4xmaf-4xmah",
        "code": "4WM2H",
        "dirs": ["2025-06/4WM2H-01"],
        "pin": "lib_b",
        "lane_queued": 1,
        "lane_note": None,
    },
    "4cp0": {
        "lane": "computer-science/4cp0",
        "code": "4CP0",
        "dirs": ["2023-06/4CP0-2B", "2023-06/4CP0-2C"],
        "pin": "lib_b",
        "lane_queued": 2,
        "lane_note": None,
    },
}

ROUTE_DESC = {
    "4it1": (
        "the K2 taskheader route for the 4IT1-02 task-structured "
        "practicals (qp_marker_mode=taskheader word-paired bold Task+code "
        "headers, first-occurrence doc-order chain + ms_marker_mode="
        "taskheader total-row-driven MS block plan via the render_ms "
        "wrapper, expected_runs=None - the QP-derived cap would filter "
        "the 2024-06 7th MS block; per-task QP-footer == MS-total "
        "reconciliation of record re-asserted per dir, both sides sum to "
        "the printed 100)"),
    "4wm2h": (
        "the K10 msocr route (ms_marker_mode=msocr: the q19 label cell is "
        "EMPTY in the official export's text layer, the synthetic label "
        "injected via attach_ocr_text at the label-column position - the "
        "frozen markers/borders/block machinery runs unchanged on the "
        "merged word map, the synthetic label exists in the word map "
        "only, never as ink)"),
    "4cp0": (
        "the ratified ref route (the K-b-placed official shared June "
        "2023 Paper 2 QP 4cp0-2a-que-20230608.pdf, sha 871ccbfc..., "
        "backing the 2B/2C variant windows per the 2021/2022 2C-dir "
        "precedents; frozen-equivalent otherwise)"),
}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def tree_state(images_dir):
    out = {}
    for root, _dirs, files in os.walk(images_dir):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, images_dir).replace(os.sep, "/")] = \
                hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


LANE_OF_FAMILY = {"4it1": "l_a", "4wm2h": "l_b", "4cp0": "l_c"}


def render3(family, dirkey, pin_sha):
    """Fresh-interpreter render3; byte-exact vs render1 (head pinned)."""
    safe = dirkey.replace("/", "_")
    rec = QUEUE[dirkey]
    full = rec["full"]
    sides = rec["sides"]
    a = {
        "lib_dir": f"{REPO}/scripts",
        "qp": f"{EXEC.BLOBS}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{EXEC.BLOBS}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{EXEC.BLOBS}/{full}/manifest.yaml",
        "out": f"{STAGE}/{family}/{safe}/r3", "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": pin_sha,
    }
    a.update(EXEC.LANES[LANE_OF_FAMILY[family]]["route"])
    args_path = f"{STAGE}/{family}/{safe}/r3_args.json"
    os.makedirs(f"{STAGE}/{family}/{safe}", exist_ok=True)
    json.dump(a, open(args_path, "w"), indent=1)
    p = subprocess.run([sys.executable, f"{REPO}/scripts/task46_36_worker.py",
                        args_path, f"{STAGE}/{family}/{safe}/r3_result.json"],
                       capture_output=True, text=True, timeout=1200)
    assert os.path.exists(f"{STAGE}/{family}/{safe}/r3_result.json"), \
        f"{dirkey} render3 crashed: {p.stderr[-600:]}"
    r = json.load(open(f"{STAGE}/{family}/{safe}/r3_result.json"))
    assert r.get("ok"), f"{dirkey} render3 refused: {r.get('error')}"
    t3 = tree_state(f"{STAGE}/{family}/{safe}/r3/images")
    t1 = tree_state(f"{STAGE}/{LANE_OF_FAMILY[family]}/{safe}/r1/images")
    assert t3 == t1, f"{dirkey}: render3 TREE DIVERGED from render1"
    return len([k for k in t3 if k.endswith(".png")]), len(t3)


def phaseB(family):
    meta = FAMILIES[family]
    flag = f"{STAGE}/{family}/phaseB_{family}.json"
    if os.path.exists(flag):
        log(f"{family}: already placed ({json.load(open(flag))['commit']})")
        return
    pin_sha = EXEC.PINS[meta["pin"]]
    dirs = meta["dirs"]
    fulls = [QUEUE[d]["full"] for d in dirs]
    # 1. render3 byte-exact per dir
    n_renders, n_files = 0, 0
    for d in dirs:
        nr, nf = render3(family, d, pin_sha)
        n_renders += nr
        n_files += nf
        log(f"  render3 {d}: byte-exact ({nr} renders, {nf} files)")
    # 2. copy trees into the worktree
    for d in dirs:
        full = QUEUE[d]["full"]
        dst = f"{REPO}/{full}/images"
        src = (f"{STAGE}/{LANE_OF_FAMILY[family]}/"
               f"{d.replace('/', '_')}/r1/images")
        assert not os.path.exists(dst), f"{full}/images already exists!"
        shutil.copytree(src, dst,
                        ignore=shutil.ignore_patterns("_args.json",
                                                      "_result.json"))
    # 3. adds-only staging confined to the family dirs
    paths = [f"{QUEUE[d]['full']}/images" for d in dirs]
    subprocess.run(["git", "add", "--"] + paths, cwd=REPO, check=True)
    numstat = subprocess.run(["git", "diff", "--cached", "--name-status"],
                             cwd=REPO, capture_output=True, text=True,
                             check=True).stdout.strip().splitlines()
    assert numstat, f"{family}: empty staged set"
    adds, dels, mods = 0, 0, 0
    for line in numstat:
        parts = line.split("\t")
        st, path = parts[0], parts[-1]
        if st == "A":
            adds += 1
        else:
            mods += 1 if st in ("M", "T") else 0
            dels += 1 if st == "D" else 0
        assert path.startswith("past-papers/"), path
        assert any(path.startswith(f"{f}/images/") for f in fulls), path
        assert st == "A", f"non-add staged ({st}): {line}"
    assert adds == n_files, f"{family}: staged {adds} != rendered {n_files}"
    assert dels == 0 and mods == 0
    staged_files = subprocess.run(
        ["git", "diff", "--cached", "--name-only"], cwd=REPO,
        capture_output=True, text=True, check=True).stdout.split()
    assert len(staged_files) == adds
    # nothing else dirty in the worktree outside the family dirs
    other = []
    for l in subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                            capture_output=True, text=True,
                            check=True).stdout.splitlines():
        body = l[3:].rstrip("/")
        if not any(body == p or body.startswith(p + "/") for p in paths):
            other.append(l)
    assert not other, f"worktree dirty outside family: {other[:5]}"
    # 4. commit + push + ls-remote
    msg = (
        f"images({meta['code']}): place {n_renders} question renders "
        f"beside pdfs ({len(dirs)} dirs) - addendum-39 Wave L "
        f"({len(dirs)} dir(s) {ROUTE_DESC[family]}, provenance "
        f"@{pin_sha[:10]} (the Wave L lib commit of record for this "
        f"lane, lib blob @HEAD unchanged since); per-dir det2 x2 + "
        f"render3 byte-exact + addendum-16 10-gate QA + marks gate vs "
        f"the addendum-39 probe projections; "
        f"{len(dirs)}/{meta['lane_queued']} queued lane dirs placed"
        + (f" ({meta['lane_note']})" if meta["lane_note"] else "")
        + "); images/INDEX.jsonl per dir; no manifest/pdf changes")
    c = subprocess.run(["git", "commit", "-m", msg], cwd=REPO,
                       capture_output=True, text=True)
    assert c.returncode == 0, c.stderr[-600:]
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                         capture_output=True, text=True).stdout.strip()
    p = subprocess.run(["git", "push", "origin", "main"], cwd=REPO,
                       capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr[-600:]
    remote = subprocess.run(["git", "ls-remote", "origin", "main"],
                            cwd=REPO, capture_output=True, text=True,
                            timeout=60).stdout.split()[0]
    assert remote == sha, f"ls-remote {remote} != local {sha}"
    json.dump({"commit": sha[:8], "dirs": len(dirs), "renders": n_renders,
               "files": n_files, "adds": adds}, open(flag, "w"), indent=1)
    log(f"{family}: COMMITTED {sha[:8]} (+{n_renders} renders + "
        f"{len(dirs)} INDEX.jsonl = {n_files} files) pushed + "
        f"ls-remote verified")


def main():
    family = sys.argv[1]
    assert family in FAMILIES, family
    EXEC.load_pins()
    pin_sha = EXEC.PINS[FAMILIES[family]["pin"]]
    assert pin_sha, "pin not injected"
    phaseB(family)
    log(f"Phase B [{family}] complete")


if __name__ == "__main__":
    main()
