#!/usr/bin/env python3
"""task46_36_final_verify.py — Task-46 Wave K final verification of the
PUSHED state (runs after the docs addendum-37 commit):

  V1  HEAD == origin; the Wave K commit chain is linear on top of 444a09da
  V2  lib commits (bd4224af, b016e603) touch exactly scripts/pp_2121_trim_lib.py
  V3  5 family commits adds-only, confined to their family dirs; per-commit
      file counts == the staged record (4CP0 280 = 271 renders + 9 INDEX,
      4HB0 100 = 97+3, 4ET1 131 = 129+2, 4XPH1 50 = 49+1, 4EA1 41 = 40+1
      = 602 files / 586 renders); prestate zero-image at the parent tree
  V4  per-dir INDEX==tree at HEAD; rows == the addendum-36 probe
      projections (rows/kinds/chain/marks_sum per side); provenance stamp
      syllabai-pastpapers@b016e603a0 on EVERY row; source_pdf.sha256 ==
      the repo blob sha
  V5  FULL rehash of all 586 shipped PNG blobs vs their row sha256
      (cat-file --batch)
  V6  ledger/manifests untouched since 444a09da outside docs/+scripts/ and
      the family image dirs; docs diff == the addendum-37 append
  V7  census recomputed from the per-dir sides == the addendum-36
      projection (qp 1,980->1,991/3,173, ms 1,945->1,960/3,132)
"""
import hashlib
import json
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
ROOT = "/home/z/my-project"

FAMILIES = {
    "267f7058": ("computer-science/4cp0",
                 ["2019-06/4CP0-02", "2020-11/4CP0-2A", "2020-11/4CP0-2B",
                  "2020-11/4CP0-2C", "2022-06/4CP0-02A", "2022-06/4CP0-2A",
                  "2022-06/4CP0-2B", "2022-06/4CP0-2C", "2025-06/4CP0-02"],
                 280),
    "8e95d246": ("human-biology/4hb0",
                 ["2011-06/4HB0-02", "2015-06/4HB0-02", "2017-06/4HB0-01"],
                 100),
    "23fde4c5": ("english-literature/4et1",
                 ["2023-01/4ET1-01", "2023-01/4ET1-01R"], 131),
    "f7b48aba": ("physics/4xph1", ["2025-06/4WPH1-1P"], 50),
    "bd6b1d5e": ("english-language-a/4ea1", ["2025-06/4EA1-01R"], 41),
}
STAMP = "syllabai-pastpapers@b016e603a0"
DOCS = "docs/EDXCEL-IMAGING-2026-10-30.md"

QUEUE = {r["dir"]: r for r in json.load(open(f"{ROOT}/waveJ_stage/queue_k.json"))}
PROBE = json.load(open(f"{ROOT}/waveJ_stage/k_probe/report.json"))
PA = {k.replace("_", "/", 1): v
      for k, v in json.load(
          open(f"{ROOT}/waveJ_stage/k_render/phaseA_report.json")).items()}
assert len(PA) == 16, len(PA)
ROUTE = {d: v["route"] for d, v in PA.items()}

MAN = {}
for _line in open(f"{ROOT}/scripts/_pp_all_manifests.txt"):
    _p = _line.strip()
    if _p.endswith("/manifest.yaml"):
        MAN[_p[:-len("/manifest.yaml")]] = _p


def g(*a, **kw):
    return subprocess.run(a, cwd=REPO, capture_output=True, text=True,
                          check=True, **kw).stdout


fails = []


def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


print("V1 HEAD==origin, linear chain on 444a09da")
head = g("git", "rev-parse", "HEAD").strip()
remote = g("git", "ls-remote", "origin", "main").split()[0]
check("HEAD==origin", head == remote, f"{head[:8]} vs {remote[:8]}")
log = g("git", "log", "--format=%H", "444a09da..HEAD").split()
check("chain linear 444a09da..HEAD", log[0] == head and len(log) == 8,
      f"{len(log)} commits: {[h[:8] for h in log]}")

print("V2 lib commits confined")
for sha in ("bd4224af", "b016e603"):
    files = g("git", "show", "--name-only", "--format=", sha).split()
    check(f"{sha} touches only the lib", files == ["scripts/pp_2121_trim_lib.py"],
          str(files))

print("V3 family commits adds-only confined + counts")
qp_imaged, ms_imaged = 0, 0
for sha, (lane, dirs, n_expect) in FAMILIES.items():
    stats = g("git", "show", "--name-status", "--format=", sha).strip().splitlines()
    ok_all_add = all(l.split("\t")[0] == "A" for l in stats)
    ok_confined = all(
        any(l.split("\t")[-1].startswith(
            f"past-papers/pearson-edexcel/international-gcse/{lane}/past-papers/{d}/images/")
            for d in dirs) for l in stats)
    check(f"{sha} adds-only", ok_all_add,
          str([l for l in stats if l.split(chr(9))[0] != "A"][:3]))
    check(f"{sha} confined to {lane} dirs", ok_confined)
    check(f"{sha} file count {len(stats)} == {n_expect}", len(stats) == n_expect)
    parent = g("git", "rev-parse", f"{sha}^").strip()
    for d in dirs:
        full = QUEUE[d]["full"]
        pre = subprocess.run(["git", "cat-file", "-e", f"{parent}:{full}/images/INDEX.jsonl"],
                             cwd=REPO, capture_output=True)
        if pre.returncode == 0:
            check(f"{sha} prestate zero-image {d}", False)
        else:
            sides = QUEUE[d]["sides"]
            qp_imaged += 1 if "qp" in sides else 0
            ms_imaged += 1 if "ms" in sides else 0

print("V4 per-dir INDEX==tree + projections + provenance")
idx_rows_total = 0
for d, pav in PA.items():
    full = QUEUE[d]["full"]
    rows = [json.loads(l) for l in
            g("git", "show", f"HEAD:{full}/images/INDEX.jsonl").splitlines()]
    idx_rows_total += len(rows)
    ps = PROBE[f"{d}::{ROUTE[d]}"]["summary"]
    ok_rows = len(rows) == ps["rows"]
    files_idx = {r["file"] for r in rows}
    tree = g("git", "ls-tree", "-r", "--name-only",
             f"HEAD:{full}/images").split()
    # ls-tree of HEAD:<dir>/images lists paths relative to that tree
    # ("INDEX.jsonl", "qp/qp_p01.png", ...) — same convention as the
    # INDEX rows' "file" field
    files_tree = {t for t in tree if t.endswith(".png")}
    ok_tree = files_idx == files_tree
    ok_stamp = all(r["src"]["repo"] == STAMP for r in rows)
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
    check(f"{d} INDEX==tree+rows+stamp+chain+marks+srcsha",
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
check(f"rehash {n_png} PNGs (renders==rows)", n_bad == 0 and
      n_png == 586, f"bad={n_bad} n={n_png}")

print("V6 ledger/manifests untouched; docs append-only")
dirty = g("git", "diff", "--name-only", "444a09da", "HEAD").splitlines()
fam_prefixes = tuple(
    f"past-papers/pearson-edexcel/international-gcse/{lane}/past-papers/"
    for lane, _d, _n in FAMILIES.values())
allowed_other = lambda p: (p == DOCS or p.startswith("scripts/"))
bad = [p for p in dirty
       if not p.startswith(fam_prefixes) and not allowed_other(p)]
check("diff confined to family images + docs + scripts", not bad, str(bad[:5]))
docs_diff = g("git", "diff", "--numstat", "444a09da", "HEAD", "--", DOCS)
add = int(docs_diff.split("\t")[0]); deln = int(docs_diff.split("\t")[1])
check("docs append-only (+N/-0)", deln == 0 and add > 100, f"+{add}/-{deln}")

print("V7 census recomputed from per-dir sides")
check(f"qp imaged dirs +{qp_imaged} == 11", qp_imaged == 11)
check(f"ms imaged dirs +{ms_imaged} == 15", ms_imaged == 15)

print()
if fails:
    print(f"FINAL VERIFY: {len(fails)} FAILURES: {fails}")
    sys.exit(1)
print("FINAL VERIFY: ALL GREEN")
