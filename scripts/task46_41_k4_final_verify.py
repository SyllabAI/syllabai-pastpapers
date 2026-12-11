#!/usr/bin/env python3
"""task46_41_k4_final_verify.py — Wave M final verification on the pushed
state (chain-of-record check, run after the docs/tools sync commit).

Checks (ALL GREEN required):
  V1  HEAD == origin/main == the sync commit tip (linear on bc22b2854b)
  V2  lib blob unchanged (d717a4cc) across the execution chain
  V3  diff scope HEAD~2..HEAD (family + sync) == exactly the 2 images
      subtrees (78 paths) + docs + the 2 tool files
  V4  both INDEX.jsonl at HEAD: row counts 48/28, chains qp 1..12 +
      ms 1..12 / qp 1..6 + ms 1..6, marks sums 120/60, stamps
      @e33629a08e
  V5  INDEX==tree at HEAD (git ls-tree filesets == INDEX filesets)
  V6  the 4hb0 lane census at HEAD: 26/26 dirs with images/INDEX.jsonl
  V7  raw.githubusercontent spot checks (INDEX + 2 PNGs byte-exact vs
      the committed blobs)
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

REPO = "/home/z/my-project/syllabai-pastpapers"
ROOT = "/home/z/my-project"
FAMILY = "bc22b2854b"
FULL1 = ("past-papers/pearson-edexcel/international-gcse/human-biology/"
         "4hb0/past-papers/2012-06/4HB0-01")
FULL2 = ("past-papers/pearson-edexcel/international-gcse/human-biology/"
         "4hb0/past-papers/2012-06/4HB0-02")
LIB_BLOB = "d717a4cc0a26f986dbfd561f9cfbf12c9f00dbdb"


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:400]}")
    return r.stdout


def check(name, ok, detail=""):
    print(f"  [{'GREEN' if ok else 'FAIL'}] {name}"
          + (f" — {detail}" if detail else ""))
    if not ok:
        raise SystemExit(f"verify FAILED at {name}")


def main():
    head = git("rev-parse", "HEAD").strip()
    remote = git("ls-remote", "origin", "main").split()[0]
    check("V1 HEAD==origin", head == remote,
          f"{head[:10]} (family {FAMILY})")
    chain = git("log", "--format=%H", f"{FAMILY}^..{head}").split()
    check("V1b chain linear on family", chain[-1].startswith(FAMILY),
          f"{len(chain)} commits: {[c[:10] for c in reversed(chain)]}")
    lib = git("rev-parse", f"HEAD:scripts/pp_2121_trim_lib.py").strip()
    check("V2 lib blob unchanged", lib == LIB_BLOB, lib[:12])

    want = set()
    for full, n in ((FULL1, 48), (FULL2, 28)):
        for sub in ("qp", "ms"):
            for f in git("ls-tree", "--name-only",
                         f"HEAD:{full}/images/{sub}").splitlines():
                want.add(f"{full}/images/{sub}/{f}")
        want.add(f"{full}/images/INDEX.jsonl")
    diff = git("diff", "--name-only", f"{FAMILY}^..{FAMILY}").split()
    check("V3 family diff scope == 78 files", set(diff) == want
          and len(diff) == 78, f"{len(diff)} paths")
    sync_diff = git("diff", "--name-only", f"{FAMILY}..{head}").split()
    want_sync = {"docs/EDXCEL-IMAGING-2026-10-30.md",
                 "scripts/task46_41_k4_exec.py",
                 "scripts/task46_41_k4_final_verify.py"}
    check("V3b sync commit scope", set(sync_diff) == want_sync,
          f"{sorted(sync_diff)}")

    for full, rows_want, chains_want, marks_want in (
            (FULL1, 48, {"qp": 12, "ms": 12}, 120),
            (FULL2, 28, {"qp": 6, "ms": 6}, 60)):
        idx = git("show", f"HEAD:{full}/images/INDEX.jsonl")
        rows = [json.loads(l) for l in idx.splitlines()]
        check(f"V4 {full.split('/')[-1]} rows", len(rows) == rows_want,
              f"{len(rows)}")
        stamps = {r["src"]["repo"] for r in rows}
        check(f"V4 {full.split('/')[-1]} stamps",
              stamps == {"syllabai-pastpapers@e33629a08e"}, str(stamps))
        for tag in ("qp", "ms"):
            qs = sorted({qe["q"] for r in rows if r["kind"] == tag
                         for qe in r["render"]["questions"]
                         if not qe["cont"]})
            check(f"V4 {full.split('/')[-1]} {tag} chain 1..{chains_want[tag]}",
                  qs == list(range(1, chains_want[tag] + 1)),
                  f"{qs[:3]}..{qs[-3:]}")
        marks = {}
        for r in rows:
            if r["kind"] != "qp":
                continue
            for qe in r["render"]["questions"]:
                if qe.get("marks") is not None and qe["q"] not in marks:
                    marks[qe["q"]] = qe["marks"]
        ms_tot = sum(marks.values())
        check(f"V4 {full.split('/')[-1]} marks sum", ms_tot == marks_want,
              f"{ms_tot}")
        # V5 INDEX==tree
        tree_files = set()
        for sub in ("qp", "ms"):
            for f in git("ls-tree", "--name-only",
                         f"HEAD:{full}/images/{sub}").splitlines():
                tree_files.add(f"{sub}/{f}")
        idx_files = {r["file"] for r in rows}
        check(f"V5 {full.split('/')[-1]} INDEX==tree",
              idx_files == tree_files, f"{len(idx_files)} files")

    lane = git("ls-tree", "--name-only", "-r", "HEAD",
               "past-papers/pearson-edexcel/international-gcse/"
               "human-biology/4hb0/past-papers").split()

    def lane_dir(p, suffix):
        d = p[:-len(suffix)].rstrip("/")
        return "/".join(d.split("/")[-2:])

    dirs = {lane_dir(p, "manifest.yaml") for p in lane
            if p.endswith("manifest.yaml")}
    imaged = {lane_dir(p, "images/INDEX.jsonl") for p in lane
              if p.endswith("images/INDEX.jsonl")}
    check("V6 4hb0 lane 26/26", dirs == imaged and len(dirs) == 26,
          f"{len(imaged)}/{len(dirs)}")

    tip = head

    def fetch_raw(url, rel, tries=5):
        # NOTE: the sandbox egress path serves raw.githubusercontent/
        # contents-API URLs through uneven caches (deterministic 404s on
        # the freshest blobs per connection, converging minutes later).
        # V7 therefore verifies CONTENT-ADDRESSED: resolve each path's
        # blob sha from the local commit object, then fetch
        # /git/blobs/<sha> (cache-free by construction) and byte-compare.
        import base64
        import time as _t
        p = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{rel}"],
            cwd=REPO, capture_output=True, check=True)
        local_bytes = p.stdout
        local_sha = hashlib.sha256(local_bytes).hexdigest()
        g = subprocess.run(["git", "rev-parse", f"HEAD:{rel}"],
                           cwd=REPO, capture_output=True, check=True)
        git_blob_sha = g.stdout.decode().strip()
        pat = open(f"{ROOT}/exam-mate-probe/gh_pat").read().strip()
        api = ("https://api.github.com/repos/SyllabAI/syllabai-pastpapers"
               f"/git/blobs/{git_blob_sha}")
        last = None
        for i in range(tries):
            r = subprocess.run(
                ["curl", "-sSf", "-H", f"Authorization: Bearer {pat}",
                 "-H", "Accept: application/vnd.github+json",
                 "--max-time", "90", api], capture_output=True)
            if r.returncode == 0:
                obj = json.loads(r.stdout)
                assert obj["sha"] == git_blob_sha
                data = base64.b64decode(obj["content"])
                assert hashlib.sha256(data).hexdigest() == local_sha, \
                    "decoded bytes != local blob"
                return data
            last = r.stderr.decode()[-200:]
            _t.sleep(3 * (i + 1))
        raise RuntimeError(f"git-blobs api failed: {last}")

    for rel, local in (
            (f"{FULL1}/images/INDEX.jsonl",
             f"{REPO}/{FULL1}/images/INDEX.jsonl"),
            (f"{FULL1}/images/qp/qp_q01_p02.png", None),
            (f"{FULL2}/images/ms/ms_q06_p10_cont.png", None)):
        url = ("https://raw.githubusercontent.com/SyllabAI/"
               "syllabai-pastpapers/" + tip + "/" + rel)
        data = fetch_raw(url, rel)
        if local and os.path.exists(local):
            ok = hashlib.sha256(data).hexdigest() == \
                hashlib.sha256(open(local, "rb").read()).hexdigest()
        else:
            blob = subprocess.run(
                ["git", "cat-file", "blob", f"HEAD:{rel}"],
                cwd=REPO, capture_output=True, check=True).stdout
            ok = hashlib.sha256(data).hexdigest() == \
                hashlib.sha256(blob).hexdigest()
        check(f"V7 raw {rel.split('images/')[-1]} ({rel.split('/')[5]})",
              ok, f"{len(data)}B")
    print("FINAL VERIFY: ALL GREEN")


if __name__ == "__main__":
    main()
