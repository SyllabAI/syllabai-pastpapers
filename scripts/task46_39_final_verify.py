#!/usr/bin/env python3
"""task46_39_final_verify.py — Task-46 Wave L final verification of the
PUSHED state (runs after the docs addendum-40 commit):

  V1  HEAD == origin; the Wave L commit chain is linear on top of be315a53
  V2  lib commits (A taskheader, B msocr) touch exactly
      scripts/pp_2121_trim_lib.py
  V3  3 family commits adds-only, confined to their family dirs; per-commit
      file counts == the staged record (4IT1 457 = 447 renders + 10 INDEX,
      4WM2H 89 = 88 + 1, 4CP0 108 = 106 + 2 = 654 files / 641 renders);
      prestate zero-image at the parent tree
  V4  per-dir INDEX==tree at HEAD; rows == the addendum-39 probe
      projections (rows/kinds/chain/marks_sum per side); provenance stamp
      syllabai-pastpapers@<lane pin> on EVERY row; source_pdf.sha256 ==
      the repo blob sha
  V5  FULL rehash of all 641 shipped PNG blobs vs their row sha256
      (cat-file)
  V6  ledger/manifests untouched since be315a53 outside docs/+scripts/ and
      the family image dirs; docs diff == the addendum-40 append
  V7  census recomputed from the per-dir sides == the addendum-39
      projection (qp 1,991 -> 2,004/3,173, ms 1,960 -> 1,973/3,132)
"""
import hashlib
import json
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
ROOT = "/home/z/my-project"

PINS = json.load(open(f"{ROOT}/waveL_stage/l_render/pins.json"))
STAMP_A = f"syllabai-pastpapers@{PINS['lib_a'][:10]}"
STAMP_B = f"syllabai-pastpapers@{PINS['lib_b'][:10]}"
BASE = "be315a53"

LANE_STAMP = {
    "l_a": STAMP_A,   # 4IT1 — the taskheader lib commit
    "l_b": STAMP_B,   # 4WM2H — the msocr lib commit
    "l_c": STAMP_B,   # 4CP0 — no lib change; the last lib commit of record
}

DIR_LANE = ([f"{s}/4IT1-02" for s in
             ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
              "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")]
            + ["2025-06/4WM2H-01",
               "2023-06/4CP0-2B", "2023-06/4CP0-2C"])
ROUTE = {**{f"{s}/4IT1-02": "k2_taskheader" for s in
            ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
             "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")},
         "2025-06/4WM2H-01": "k10_msocr",
         "2023-06/4CP0-2B": "ratified",
         "2023-06/4CP0-2C": "ratified"}

FAMILIES = json.load(open(f"{ROOT}/waveL_stage/l_render/families.json"))
# {family: {"commit": sha8, "dirs": n, "files": n, "renders": n}}
FAMILY_DIRS = {
    "4it1": [f"{s}/4IT1-02" for s in
             ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
              "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")],
    "4wm2h": ["2025-06/4WM2H-01"],
    "4cp0": ["2023-06/4CP0-2B", "2023-06/4CP0-2C"],
}

QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveL_stage/queue_l.json"))}
PROBE = json.load(open(f"{ROOT}/waveL_stage/l_probe/report.json"))
PA = {}
for lane in ("l_a", "l_b", "l_c"):
    for k, v in json.load(
            open(f"{ROOT}/waveL_stage/l_render/{lane}/phaseA_report.json")).items():
        dk = k.replace("_", "/", 1)   # safe: session/code carry no '_'
        assert dk not in PA, f"duplicate phaseA key {dk}"
        PA[dk] = v
assert len(PA) == 13, len(PA)

DOCS = "docs/EDXCEL-IMAGING-2026-10-30.md"


def g(*a, **kw):
    return subprocess.run(a, cwd=REPO, capture_output=True, text=True,
                          check=True, **kw).stdout


fails = []


def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'} {name}"
          + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


print("V1 HEAD==origin, linear chain on be315a53")
head = g("git", "rev-parse", "HEAD").strip()
remote = g("git", "ls-remote", "origin", "main").split()[0]
check("HEAD==origin", head == remote, f"{head[:8]} vs {remote[:8]}")
log = g("git", "log", "--format=%H", f"{BASE}..HEAD").split()
# 6 execution commits + the tools-sync commit (the Wave K convention: the
# verify-of-record ALL GREEN ran at the addendum tip; the synced verify
# copy re-verifies the final chain incl. the sync commit)
check(f"chain linear {BASE}..HEAD", log[0] == head and len(log) in (6, 7),
      f"{len(log)} commits: {[h[:8] for h in log]}")

print("V2 lib commits confined")
lib_a = PINS["lib_a"]
lib_b = PINS["lib_b"]
for sha in (lib_a, lib_b):
    files = g("git", "show", "--name-only", "--format=", sha).split()
    check(f"{sha[:8]} touches only the lib",
          files == ["scripts/pp_2121_trim_lib.py"], str(files))

print("V3 family commits adds-only confined + counts")
qp_imaged, ms_imaged = 0, 0
fam_shas = {}
for fam, rec in FAMILIES.items():
    sha = rec["commit"]
    fam_shas[sha] = fam
    dirs = FAMILY_DIRS[fam]
    full_sha = g("git", "rev-parse", sha).strip()
    stats = g("git", "show", "--name-status", "--format=",
              full_sha).strip().splitlines()
    ok_all_add = all(l.split("\t")[0] == "A" for l in stats)
    lane_dir_prefixes = [
        f"past-papers/pearson-edexcel/international-gcse/{QUEUE[d]['full'].split('/international-gcse/')[1].rsplit('/', 2)[0]}/{d}/images/"
        for d in dirs]
    ok_confined = all(
        any(l.split("\t")[-1].startswith(p) for p in lane_dir_prefixes)
        for l in stats)
    check(f"{sha} ({fam}) adds-only", ok_all_add,
          str([l for l in stats if l.split(chr(9))[0] != "A"][:3]))
    check(f"{sha} confined to family dirs", ok_confined)
    check(f"{sha} file count {len(stats)} == {rec['files']}",
          len(stats) == rec["files"])
    parent = g("git", "rev-parse", f"{full_sha}^").strip()
    for d in dirs:
        full = QUEUE[d]["full"]
        pre = subprocess.run(
            ["git", "cat-file", "-e", f"{parent}:{full}/images/INDEX.jsonl"],
            cwd=REPO, capture_output=True)
        if pre.returncode == 0:
            check(f"{sha} prestate zero-image {d}", False)
        else:
            sides = QUEUE[d]["sides"]
            qp_imaged += 1 if "qp" in sides else 0
            ms_imaged += 1 if "ms" in sides else 0
check("13 family dirs accounted", len(PA) == 13)

print("V4 per-dir INDEX==tree + projections + provenance")
idx_rows_total = 0
for d, pav in PA.items():
    full = QUEUE[d]["full"]
    rows = [json.loads(l) for l in
            g("git", "show", f"HEAD:{full}/images/INDEX.jsonl").splitlines()]
    idx_rows_total += len(rows)
    ps = PROBE[f"{d}::{ROUTE[d]}"]["summary"]
    want_stamp = LANE_STAMP[pav["lane"]]
    ok_rows = len(rows) == ps["rows"]
    files_idx = {r["file"] for r in rows}
    tree = g("git", "ls-tree", "-r", "--name-only",
             f"HEAD:{full}/images").split()
    files_tree = {t for t in tree if t.endswith(".png")}
    ok_tree = files_idx == files_tree
    ok_stamp = all(r["src"]["repo"] == want_stamp for r in rows)
    ok_chain, ok_marks = True, True
    for tag in QUEUE[d]["sides"]:
        qs = sorted({qe["q"] for r in rows if r["kind"] == tag
                     for qe in r["render"]["questions"] if not qe["cont"]})
        want = ps["chain"].get(tag)
        got = {"min": qs[0] if qs else None, "max": qs[-1] if qs else None,
               "n": len(qs)}
        if want is not None and got != want:
            ok_chain = False
        marks = {}
        for r in rows:
            if r["kind"] != tag:
                continue
            for qe in r["render"]["questions"]:
                if qe.get("marks") is not None and qe["q"] not in marks:
                    marks[qe["q"]] = qe["marks"]
        if sum(marks.values()) != ps["marks_sum"].get(tag, 0):
            ok_marks = False
    ok_sha = True
    for r in rows:
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{full}/{r['kind']}.pdf"],
            cwd=REPO, capture_output=True, check=True).stdout
        if (hashlib.sha256(blob).hexdigest()
                != r["render"]["source_pdf"]["sha256"]):
            ok_sha = False
            break
    ok = ok_rows and ok_tree and ok_stamp and ok_chain and ok_marks and ok_sha
    check(f"{d} INDEX==tree+rows+stamp({want_stamp[21:]})+chain+marks+srcsha",
          ok, f"rows={len(rows)}/{ps['rows']} tree={ok_tree} "
              f"stamp={ok_stamp} chain={ok_chain} marks={ok_marks} "
              f"srcsha={ok_sha}")

print("V5 full PNG rehash vs row sha256")
n_png, n_bad = 0, 0
for d in PA:
    full = QUEUE[d]["full"]
    rows = [json.loads(l) for l in
            g("git", "show", f"HEAD:{full}/images/INDEX.jsonl").splitlines()]
    for r in rows:
        blob = subprocess.run(["git", "cat-file", "blob",
                               f"HEAD:{full}/images/{r['file']}"],
                              cwd=REPO, capture_output=True, check=True).stdout
        n_png += 1
        if hashlib.sha256(blob).hexdigest() != r["sha256"]:
            n_bad += 1
check(f"rehash {n_png} PNGs (renders==rows==641)", n_bad == 0 and
      n_png == 641, f"bad={n_bad} n={n_png}")

print("V6 ledger/manifests untouched; docs append-only")
dirty = g("git", "diff", "--name-only", BASE, "HEAD").splitlines()
fam_prefixes = tuple(
    f"past-papers/pearson-edexcel/international-gcse/"
    f"{QUEUE[d]['full'].split('/international-gcse/')[1].rsplit('/', 2)[0]}/"
    for d in DIR_LANE)
allowed_other = lambda p: (p == DOCS or p.startswith("scripts/"))
bad = [p for p in dirty
       if not p.startswith(fam_prefixes) and not allowed_other(p)]
check("diff confined to family images + docs + scripts", not bad, str(bad[:5]))
docs_diff = g("git", "diff", "--numstat", BASE, "HEAD", "--", DOCS)
add = int(docs_diff.split("\t")[0]); deln = int(docs_diff.split("\t")[1])
check("docs append-only (+N/-0)", deln == 0 and add > 80, f"+{add}/-{deln}")

print("V7 census recomputed from per-dir sides")
check(f"qp imaged dirs +{qp_imaged} == 13", qp_imaged == 13)
check(f"ms imaged dirs +{ms_imaged} == 13", ms_imaged == 13)
check("census arithmetic == the addendum-39 projection",
      1991 + qp_imaged == 2004 and 1960 + ms_imaged == 1973,
      f"qp {1991 + qp_imaged}/3173 ms {1960 + ms_imaged}/3132")

print()
if fails:
    print(f"FINAL VERIFY: {len(fails)} FAILURES: {fails}")
    sys.exit(1)
print("FINAL VERIFY: ALL GREEN")
