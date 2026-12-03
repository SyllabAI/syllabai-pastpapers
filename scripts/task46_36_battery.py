#!/usr/bin/env python3
"""task46_36_battery.py — Task-46 Wave K pre-commit inertness battery
(the Wave I-b battery suite, addendum-36 K-a ratified scope), against the
PATCHED stage lib (waveJ_stage/lib_k/scripts) with the FROZEN repo lib
(scripts/ at HEAD d0dd1a2a55) as the A side:

  B1  gold A/B x3 — 2020-06/4MA1-1H (the Wave I-b battery gold) and
      2023-06/4CP0-02A (the Wave K probe gold): fresh interpreter per
      render, whole-images-tree byte-compare frozen vs patched, 3 rounds.
  B2  shipped-rows A/B x1 on 12 shipped dirs across the trim-v3 stamp
      classes + STRICT shipped-verbatim (rows byte-equal vs the HEAD INDEX
      incl. PNG blob rehash) for dirs whose shipped stamp is the current
      lib stamp @af69f34c (rendered with head_sha = the stamp sha so the
      provenance field reproduces exactly).
  B3  task44/Wave-L refusal classes unchanged: frozen vs patched refusals
      error-identical (2025-11/4IT1-02 chain-empty = the Wave I-b B3
      refusal of record; 2012-06/4HB0-01 K4 text; 2025-06/4WM2H-01 K10
      run-max).

Zero repo mutation; stage trees under waveJ_stage/battery_k/. Resume-safe
(completed case keys skipped).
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
STAGE = f"{ROOT}/waveJ_stage/battery_k"
FROZEN = f"{REPO}/scripts"
WORKER = f"{ROOT}/scripts/task46_36_worker.py"

HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()

# the patched stage lib (built by task46_36_lib_patch.py) and the frozen
# repo lib; the stage dir MUST contain the lib or the import would fall
# through to a stale copy elsewhere
PATCHED = f"{ROOT}/waveJ_stage/lib_k/scripts"
assert os.path.isfile(f"{PATCHED}/pp_2121_trim_lib.py"), PATCHED
assert os.path.isfile(f"{FROZEN}/pp_2121_trim_lib.py"), FROZEN
# per-dir ref_check of record (the Wave K probe gold carries the ratified
# identification, wavek_goldab convention)
REF_CHECK = {"2023-06/4CP0-02A": "ratified"}

MAN = {}
for _line in open(f"{ROOT}/scripts/_pp_all_manifests.txt"):
    _p = _line.strip()
    if _p.endswith("/manifest.yaml"):
        MAN[_p[:-len("/manifest.yaml")]] = _p


def full_of(dirkey):
    session, code = dirkey.split("/")
    cand = [k for k in MAN if k.endswith(f"/{session}/{code}")]
    assert len(cand) == 1, f"{dirkey}: {len(cand)} matches"
    return cand[0]


def stamp_sha(dirkey):
    """The shipped src.repo stamp -> full sha (rev-parse)."""
    p = subprocess.run(
        ["git", "show", f"HEAD:{full_of(dirkey)}/images/INDEX.jsonl"],
        cwd=REPO, capture_output=True, text=True)
    if p.returncode != 0:
        return None, None
    first = json.loads(p.stdout.splitlines()[0])
    stamp = first["src"]["repo"]
    sha = stamp.split("@")[1] if "@" in stamp else None
    if sha is None:
        # legacy non-syllabai-pastpapers stamp (e.g. the 4PH0-1PR
        # repo-2-era rows): no verbatim render possible, A/B only
        return stamp, None
    full = subprocess.run(["git", "rev-parse", sha], cwd=REPO,
                          capture_output=True, text=True).stdout.strip()
    return stamp, (full or sha)


def tree_hash(images_dir):
    """Whole-images-tree hash covering files only (the Wave J lesson:
    stage metadata embeds the differing out path by design)."""
    h = hashlib.sha256()
    items = []
    for root, _dirs, files in os.walk(images_dir):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, images_dir)
            items.append((rel.replace(os.sep, "/"), f"{os.path.getsize(p)}"))
    for rel, size in sorted(items):
        h.update(f"{rel}:{size}".encode())
        with open(os.path.join(images_dir, rel), "rb") as f:
            for c in iter(lambda: f.read(1 << 20), b""):
                h.update(c)
    return h.hexdigest(), dict(items)


def render(dirkey, variant, out, head_sha, extra=None, sides=None):
    full = full_of(dirkey)
    from pathlib import Path
    if sides is None:
        sides = [t for t in ("qp", "ms")
                 if Path(f"{REPO}/{full}/{t}.pdf").is_file()]
    a = {
        "lib_dir": FROZEN if variant == "frozen" else PATCHED,
        "qp": f"{REPO}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{full}/manifest.yaml",
        "out": out, "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": head_sha,
    }
    if dirkey in REF_CHECK:
        a["ref_check"] = REF_CHECK[dirkey]
    if extra:
        a.update(extra)
    os.makedirs(out, exist_ok=True)
    a_path, r_path = f"{out}/_args.json", f"{out}/_result.json"
    json.dump(a, open(a_path, "w"), indent=1)
    t0 = time.time()
    p = subprocess.run([sys.executable, WORKER, a_path, r_path],
                       capture_output=True, text=True, timeout=1200)
    dt = round(time.time() - t0, 1)
    assert os.path.exists(r_path), f"{dirkey}/{variant}: worker crashed\n{p.stderr[-800:]}"
    r = json.load(open(r_path))
    r["sec"] = dt
    r["variant"] = variant
    return r


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run_pair(job):
    tag, dirkey, head_sha, extra, sides = job
    out_f = f"{STAGE}/trees/{tag}_frozen"
    out_p = f"{STAGE}/trees/{tag}_patched"
    rf = render(dirkey, "frozen", out_f, head_sha, extra, sides)
    rp = render(dirkey, "patched", out_p, head_sha, extra, sides)
    if rf.get("ok") != rp.get("ok"):
        return tag, False, f"ok mismatch frozen={rf.get('ok')} patched={rp.get('ok')} errP={rp.get('error')}", rf, rp
    if not rf.get("ok"):
        same = (rf.get("error") == rp.get("error")
                and rf.get("error_type") == rp.get("error_type"))
        return tag, same, ("refusal identical: " + rf.get("error_type", "")
                           if same else
                           f"refusal DIVERGED\n  F: {rf.get('error')}\n  P: {rp.get('error')}"), rf, rp
    hf, _ = tree_hash(f"{out_f}/images")
    hp, _ = tree_hash(f"{out_p}/images")
    same = hf == hp
    return tag, same, ("tree byte-identical " + hf[:16] if same else
                       f"TREE DIVERGED {hf[:16]} != {hp[:16]}"), rf, rp


B1 = [("2020-06/4MA1-1H", None), ("2023-06/4CP0-02A", None)]
B2 = ["2019-06/4AC1-01", "2019-01/4HB0-01", "2015-06/4PH0-1PR",
      "2021-06/4CM1-021", "2022-06/4CM1-02R", "2021-06/4IT1-01",
      "2022-06/4EA1-01", "2019-06/4BS1-01", "2025-06/4WPH2-1P",
      "2020-06/4MA1-1H", "2023-06/4CP0-02A", "2025-06/4EA1-01"]
B3 = ["2025-11/4IT1-02", "2012-06/4HB0-01", "2025-06/4WM2H-01"]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(f"{STAGE}/trees", exist_ok=True)
    state_path = f"{STAGE}/battery_state.json"
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    results = {"B1": [], "B2": [], "B2_verbatim": [], "B3": []}

    # ---- B1 gold A/B x3
    if only in ("all", "B1"):
        jobs, tag2dir = [], {}
        for dirkey, _ in B1:
            for rnd in (1, 2, 3):
                if state.get(f"B1:{dirkey}:{rnd}"):
                    continue
                tag = f"B1_{dirkey.replace('/', '_')}_r{rnd}"
                tag2dir[tag] = dirkey
                jobs.append((tag, dirkey, HEAD, None, None))
        log(f"B1: {len(jobs)} pairs queued")
        with ThreadPoolExecutor(max_workers=2) as ex:
            for tag, ok, msg, rf, rp in ex.map(run_pair, jobs):
                dirkey = tag2dir[tag]
                state[f"B1:{dirkey}:{tag[-1]}"] = {
                    "ok": ok, "msg": msg, "tag": tag}
                results["B1"].append((tag, ok, msg))
                log(f"B1 {dirkey} r{tag[-1]}: {'PASS' if ok else 'FAIL'} {msg}")
        json.dump(state, open(state_path, "w"), indent=1)

    # ---- B2 shipped A/B + strict verbatim
    if only in ("all", "B2"):
        jobs, verbatim, tag2dir = [], [], {}
        for dirkey in B2:
            if state.get(f"B2:{dirkey}"):
                continue
            stamp, sha = stamp_sha(dirkey)
            if stamp is None:
                log(f"B2 {dirkey}: NO shipped images at HEAD — skipped")
                continue
            strict = bool(sha) and stamp.startswith(
                "syllabai-pastpapers@af69f34c")
            hs = sha if strict else HEAD
            tag = f"B2_{dirkey.replace('/', '_')}"
            tag2dir[tag] = dirkey
            jobs.append((tag, dirkey, hs, None, None))
            verbatim.append((dirkey, strict, stamp, hs))
        log(f"B2: {len(jobs)} pairs queued")
        with ThreadPoolExecutor(max_workers=2) as ex:
            for tag, ok, msg, rf, rp in ex.map(run_pair, jobs):
                dirkey = tag2dir[tag]
                state[f"B2:{dirkey}"] = {"ok": ok, "msg": msg, "tag": tag}
                results["B2"].append((tag, ok, msg))
                log(f"B2 {dirkey}: {'PASS' if ok else 'FAIL'} {msg}")
        json.dump(state, open(state_path, "w"), indent=1)
        # strict shipped-verbatim on current-lib stamps
        for dirkey, strict, stamp, hs in verbatim:
            key = f"B2v:{dirkey}"
            if state.get(key) or not strict:
                continue
            ok, msg = verify_verbatim(dirkey, hs)
            state[key] = {"ok": ok, "msg": msg}
            results["B2_verbatim"].append((dirkey, ok, msg))
            log(f"B2-verbatim {dirkey} @af69f34c: "
                f"{'PASS' if ok else 'FAIL'} {msg}")
            json.dump(state, open(state_path, "w"), indent=1)

    # ---- B3 refusal classes
    if only in ("all", "B3"):
        jobs, tag2dir = [], {}
        for dirkey in B3:
            if state.get(f"B3:{dirkey}"):
                continue
            tag = f"B3_{dirkey.replace('/', '_')}"
            tag2dir[tag] = dirkey
            jobs.append((tag, dirkey, HEAD, None, None))
        log(f"B3: {len(jobs)} pairs queued")
        with ThreadPoolExecutor(max_workers=2) as ex:
            for tag, ok, msg, rf, rp in ex.map(run_pair, jobs):
                dirkey = tag2dir[tag]
                state[f"B3:{dirkey}"] = {"ok": ok, "msg": msg}
                results["B3"].append((dirkey, ok, msg))
                log(f"B3 {dirkey}: {'PASS' if ok else 'FAIL'} {msg}")
        json.dump(state, open(state_path, "w"), indent=1)

    npass = sum(1 for grp in results.values() for _t, ok, _m in grp if ok)
    nfail = sum(1 for grp in results.values() for _t, ok, _m in grp if not ok)
    log(f"BATTERY DONE: {npass} pass / {nfail} fail")
    json.dump(results, open(f"{STAGE}/battery_results.json", "w"), indent=1)
    if nfail:
        sys.exit(1)


def verify_verbatim(dirkey, head_sha, extra=None):
    """Rows byte-equal vs the HEAD INDEX + PNG rehash of the HEAD blobs vs
    the patched render (strict shipped-verbatim, current-lib stamp).
    extra: recorded route args for dirs shipped on a non-default route."""
    full = full_of(dirkey)
    out = f"{STAGE}/trees/B2v_{dirkey.replace('/', '_')}_patched"
    rp = render(dirkey, "patched", out, head_sha, extra=extra)
    if not rp.get("ok"):
        return False, f"patched render refused: {rp.get('error')}"
    head_rows = [json.loads(l) for l in subprocess.run(
        ["git", "show", f"HEAD:{full}/images/INDEX.jsonl"], cwd=REPO,
        capture_output=True, text=True, check=True).stdout.splitlines()]
    new_rows = [json.loads(l) for l in
                open(f"{out}/images/INDEX.jsonl")]
    if len(head_rows) != len(new_rows):
        return False, f"row count {len(new_rows)} != shipped {len(head_rows)}"
    for i, (a, b) in enumerate(zip(head_rows, new_rows)):
        if a != b:
            diff = [k for k in set(a) | set(b)
                    if a.get(k) != b.get(k)]
            return False, f"row {i} differs on {diff[:6]}"
    # PNG blob rehash: HEAD blob bytes vs rendered file bytes
    n_checked = 0
    for r in head_rows:
        rel = r["file"]
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{full}/images/{rel}"],
            cwd=REPO, capture_output=True, check=True).stdout
        with open(f"{out}/images/{rel}", "rb") as f:
            data = f.read()
        if hashlib.sha256(blob).hexdigest() != \
                hashlib.sha256(data).hexdigest():
            return False, f"PNG mismatch {rel}"
        if hashlib.sha256(data).hexdigest() != r["sha256"]:
            return False, f"row sha mismatch {rel}"
        n_checked += 1
    return True, f"{len(head_rows)} rows byte-equal, {n_checked} PNGs rehash-equal"


if __name__ == "__main__":
    main()
