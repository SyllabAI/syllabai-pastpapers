#!/usr/bin/env python3
"""task46_36_wavek_phaseB.py — Task-46 Wave K Phase B (addendum-36 K-a
ratified): per family — render3 fresh-interpreter byte-exact vs the Phase
A render1 (provenance head PINNED to the lib commit b016e603 per the Wave
I-b lesson), sparse-extend, copy the staged images/ trees into the repo
worktree, adds-only staging CONFINED to the family dirs, commit + push +
ls-remote verify. Resume-safe (per-family placed flags).

Families (5): computer-science/4cp0 (9 dirs, +271), human-biology/4hb0
(3 dirs, +97), english-literature/4et1 (2 dirs, +129), physics/4xph1
(1 dir, +49), english-language-a/4ea1 (1 dir, +40) = 16 dirs / 586 PNGs.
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
STAGE = f"{ROOT}/waveJ_stage/k_render"
# the provenance head of record = the lib commit at execution (the Wave I-b
# lesson: Phase B must PIN the provenance head to the LIB commit — images
# commits move HEAD)
LIB_COMMIT = subprocess.run(["git", "rev-parse", "b016e603"], cwd=REPO,
                            capture_output=True, text=True).stdout.strip()
assert LIB_COMMIT.startswith("b016e603"), LIB_COMMIT
HEAD = LIB_COMMIT

QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveJ_stage/queue_k.json"))}
sys.path.insert(0, f"{ROOT}/scripts")
import task46_36_wavek_exec as EXEC  # noqa: E402  (ROUTES of record)
FAMILIES = {
    "computer-science": ["2019-06/4CP0-02", "2020-11/4CP0-2A",
                         "2020-11/4CP0-2B", "2020-11/4CP0-2C",
                         "2022-06/4CP0-02A", "2022-06/4CP0-2A",
                         "2022-06/4CP0-2B", "2022-06/4CP0-2C",
                         "2025-06/4CP0-02"],
    "human-biology": ["2011-06/4HB0-02", "2015-06/4HB0-02",
                      "2017-06/4HB0-01"],
    "english-literature": ["2023-01/4ET1-01", "2023-01/4ET1-01R"],
    "physics": ["2025-06/4WPH1-1P"],
    "english-language-a": ["2025-06/4EA1-01R"],
}
ROUTE_DESC = {
    "computer-science": (
        "8 dir(s) the K1c qsort run model for the NON-MONOTONIC 2020-11/"
        "2022-06 MS layouts (ms_marker_mode=qsort, the 3 2020-11 dirs "
        "composite qsort+sizefloor10 = the probe's K1a+K1c semantics - "
        "the compound-mode amendment) + 1 dir(s) covering-span size "
        "floor 10.0 for the 2020-11 + 2025-06 page-footer-pair class "
        "(ms_marker_mode=sizefloor10) + 1 dir(s) the K1b RE_MS_LABEL_SCI "
        "optional-[Qq]-prefix lib widening on the default route"),
    "human-biology": (
        "1 dir(s) the K3 oldtemplate frameless fallback window 200 "
        "(qp_marker_mode=oldtemplate) + 1 dir(s) the K6 FOOTER_RE "
        "for-optional lib widening on the default route + 1 dir(s) the "
        "K7 render_ms own-total-row strictly-below-marker default-path "
        "edit"),
    "english-literature": (
        "2 dir(s) the K5 booklet zone +65/x1cap +70 with doc-order "
        "restart-at-1 run decomposition (qp_marker_mode=booklet) and the "
        "globally-renumbered booklet MS single-run acceptance "
        "(ms_marker_mode=booklet)"),
    "physics": (
        "1 dir(s) the K8 digital-QP Bold waiver (qp_marker_mode="
        "boldwaive) with the addendum-23 MS legacy24 label-gap route "
        "(ms_marker_mode=legacy24)"),
    "english-language-a": (
        "1 dir(s) the K9 header-row baseline acceptance + window +47 "
        "(ms_marker_mode=headerrow)"),
}
LANE_QUEUED = {"computer-science": 11, "human-biology": 5,
               "english-literature": 2, "physics": 1,
               "english-language-a": 1}
LANE_NOTE = {
    "computer-science": "2023-06/4CP0-2B/2C no-qp QP-fetch source gaps "
                        "stay queued for K-b",
    "human-biology": "2012-06/4HB0-01/02 K4 body-anchor class stays "
                     "queued for Wave L",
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


def render3(dirkey):
    """Fresh-interpreter render3; byte-exact vs render1 (head pinned)."""
    safe = dirkey.replace("/", "_")
    rec = QUEUE[dirkey]
    full = rec["full"]
    sides = rec["sides"]
    a = {
        "lib_dir": f"{REPO}/scripts",
        "qp": f"{REPO}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{full}/manifest.yaml",
        "out": f"{STAGE}/{safe}/r3", "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": HEAD,
    }
    a.update(EXEC.ROUTES[dirkey])
    args_path = f"{STAGE}/{safe}/r3_args.json"
    json.dump(a, open(args_path, "w"), indent=1)
    p = subprocess.run([sys.executable, f"{ROOT}/scripts/task46_36_worker.py",
                        args_path, f"{STAGE}/{safe}/r3_result.json"],
                       capture_output=True, text=True, timeout=1200)
    assert os.path.exists(f"{STAGE}/{safe}/r3_result.json"), \
        f"{dirkey} render3 crashed: {p.stderr[-600:]}"
    r = json.load(open(f"{STAGE}/{safe}/r3_result.json"))
    assert r.get("ok"), f"{dirkey} render3 refused: {r.get('error')}"
    t3 = tree_state(f"{STAGE}/{safe}/r3/images")
    t1 = tree_state(f"{STAGE}/{safe}/r1/images")
    assert t3 == t1, f"{dirkey}: render3 TREE DIVERGED from render1"
    return len([k for k in t3 if k.endswith(".png")]), len(t3)


def phaseB(family):
    flag = f"{STAGE}/phaseB_{family}.json"
    if os.path.exists(flag):
        log(f"{family}: already placed ({json.load(open(flag))['commit']})")
        return
    dirs = FAMILIES[family]
    fulls = [QUEUE[d]["full"] for d in dirs]
    # 1. render3 byte-exact per dir
    n_renders, n_files = 0, 0
    for d in dirs:
        nr, nf = render3(d)
        n_renders += nr
        n_files += nf
        log(f"  render3 {d}: byte-exact ({nr} renders, {nf} files)")
    # 2. copy trees into the worktree
    for d in dirs:
        full = QUEUE[d]["full"]
        dst = f"{REPO}/{full}/images"
        src = f"{STAGE}/{d.replace('/', '_')}/r1/images"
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
    # nothing else dirty in the worktree
    other = [l for l in subprocess.run(
        ["git", "status", "--porcelain"], cwd=REPO, capture_output=True,
        text=True, check=True).stdout.splitlines()
        if not l.endswith(tuple(paths)) and
        not any(p.split("/images")[0] + "/images" in l for p in paths)]
    assert not other, f"worktree dirty outside family: {other[:5]}"
    # 4. commit + push + ls-remote
    lane = family.split("/")[-1] if "/" in family else {
        "computer-science": "4CP0", "human-biology": "4HB0",
        "english-literature": "4ET1", "physics": "4XPH1",
        "english-language-a": "4EA1"}[family]
    msg = (
        f"images({lane}): place {n_renders} question renders beside pdfs "
        f"({len(dirs)} dirs) - addendum-36 Wave K ({len(dirs)} dir(s) "
        f"{ROUTE_DESC[family]}, provenance @b016e603a0 (the b016e603 "
        f"Wave K lib commit + compound-mode amendment, lib blob @"
        f"b016e603); per-dir det2 x2 + render3 byte-exact + addendum-16 "
        f"10-gate QA + marks gate vs the addendum-36 probe projections; "
        f"{len(dirs)}/{LANE_QUEUED[family]} queued lane dirs placed"
        + (f" ({LANE_NOTE[family]})" if family in LANE_NOTE else "")
        + "); images/INDEX.jsonl per dir; no manifest/pdf changes")
    c = subprocess.run(["git", "commit", "-m", msg], cwd=REPO,
                       capture_output=True, text=True)
    assert c.returncode == 0, c.stderr[-600:]
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                         capture_output=True, text=True).stdout.strip()
    p = subprocess.run(["git", "push", "origin", "main"], cwd=REPO,
                       capture_output=True, text=True, timeout=180)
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
    anc = subprocess.run(["git", "merge-base", "--is-ancestor",
                          LIB_COMMIT, "HEAD"], cwd=REPO, capture_output=True)
    assert anc.returncode == 0, "the lib commit b016e603 is not an ancestor "
    "of HEAD — refusing to stage"
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    for family in FAMILIES:
        if only and family not in only:
            continue
        phaseB(family)
    log("Phase B complete")


if __name__ == "__main__":
    main()
