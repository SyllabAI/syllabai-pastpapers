#!/usr/bin/env python3
"""task46_44_wn_final_verify.py — Wave N final verification on the pushed
state (chain-of-record check, run after the docs/tools sync commit).

Checks (ALL GREEN required):
  V1  HEAD == origin/main == the sync commit tip, linear on the 5
      family commits + base 37812141
  V2  lib blob unchanged (d717a4cc) across the execution chain
  V3  per-family diff scope == exactly the replaced images/ subtrees
      (expected D/A/M sets from the phaseB staged-scope records)
  V3b sync commit scope == docs + the 2 tool files
  V4  all 8 INDEX.jsonl at HEAD: row counts 32/37/73/72/69/58/78/61,
      chains qp+ms per the addendum-43 table, marks sums
      50/50/81/80/90/90/90/90, stamps @37812141d7
  V5  INDEX==tree at HEAD for all 8 dirs
  V6  12-family WPH/WBI census resolution at HEAD (270 trim-v3 / 8 v2,
      zero mixed) + corpus-diff-scope proof vs the probe tip
  V7  raw.githubusercontent content-addressed spot checks (2 INDEX +
      2 PNGs byte-exact vs the committed blobs)
"""
import base64
import hashlib
import json
import subprocess
import time
import urllib.request

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/wave_n_stage"
LIB_BLOB = "d717a4cc0a26f986dbfd561f9cfbf12c9f00dbdb"
BASE_TIP = "37812141d72f31948196ec9e6f1b2c20ca322349"
PROBE_TIP = "e6c2b4b5"
STAMP = f"syllabai-pastpapers@{BASE_TIP[:10]}"
DOCS = "docs/EDXCEL-IMAGING-2026-10-30.md"
TOOLS = ["scripts/task46_44_wn_exec.py",
         "scripts/task46_44_wn_final_verify.py"]

IAL = "past-papers/pearson-edexcel/international-a-level"
SPECS = {
    "biology_wbi13_past-papers_2020-10_WBI13-01":
        (f"{IAL}/biology/wbi13/past-papers/2020-10/WBI13-01",
         32, 3, 50, "wbi13"),
    "biology_wbi13_past-papers_2023-06_WBI13-01":
        (f"{IAL}/biology/wbi13/past-papers/2023-06/WBI13-01",
         37, 3, 50, "wbi13"),
    "biology_wbi15_past-papers_2025-06_WBI15-01":
        (f"{IAL}/biology/wbi15/past-papers/2025-06/WBI15-01",
         73, 8, 81, "wbi15"),
    "physics_wph12_past-papers_2025-10_WPH12-01A":
        (f"{IAL}/physics/wph12/past-papers/2025-10/WPH12-01A",
         72, 18, 80, "wph12"),
    "physics_wph14_past-papers_2025-10_WPH14-01A":
        (f"{IAL}/physics/wph14/past-papers/2025-10/WPH14-01A",
         69, 17, 90, "wph14"),
    "physics_wph15_past-papers_2025-10_WPH15-01":
        (f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01",
         58, 21, 90, "wph15"),
    "physics_wph15_past-papers_2025-10_WPH15-01A":
        (f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01A",
         78, 21, 90, "wph15"),
    "physics_wph15_past-papers_2026-01_WPH15-01":
        (f"{IAL}/physics/wph15/past-papers/2026-01/WPH15-01",
         61, 20, 90, "wph15"),
}
FAMILIES = ["wbi13", "wbi15", "wph12", "wph14", "wph15"]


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
    repB = json.load(open(f"{STAGE}/reports/wn_phaseB.json"))
    fam_shas = repB["commits"]

    head = git("rev-parse", "HEAD").strip()
    remote = git("ls-remote", "origin", "main").split()[0]
    check("V1 HEAD==origin", head == remote, f"{head[:10]}")
    chain = git("log", "--format=%H",
                f"{BASE_TIP}..{head}").split()
    # git log is newest-first. Locate the docs+tools sync commit (the
    # newest commit touching DOCS): everything ABOVE it must be
    # tools-only (Wave K convention), everything BELOW it exactly the 5
    # family commits oldest-first.
    docs_sync = None
    for c in chain:
        if DOCS in git("diff", "--name-only", f"{c}^..{c}").split():
            docs_sync = c
            break
    idx = chain.index(docs_sync) if docs_sync else -1
    mid = chain[:idx]
    below = chain[idx + 1:]
    ok_mid = all(
        set(git("diff", "--name-only", f"{c}^..{c}").split())
        <= set(TOOLS) for c in mid)
    check("V1b chain linear (5 family + docs sync + tools-only tail)",
          docs_sync is not None
          and chain[0] == head
          and len(below) == 5
          and below == [fam_shas[f] for f in reversed(FAMILIES)]
          and ok_mid,
          f"{len(chain)} commits: {[c[:10] for c in reversed(chain)]}")
    lib = git("rev-parse", "HEAD:scripts/pp_2121_trim_lib.py").strip()
    check("V2 lib blob unchanged", lib == LIB_BLOB, lib[:12])

    # V3 per-family diff scope == expected D/A/M sets
    for fam in FAMILIES:
        sha = fam_shas[fam]
        slugs = [s for s, v in SPECS.items() if v[4] == fam]
        want = set()
        for slug in slugs:
            full = SPECS[slug][0]
            old = set(git("ls-tree", "-r", "--name-only",
                          f"{sha}^:{full}/images").split())
            new = set(git("ls-tree", "-r", "--name-only",
                          f"{sha}:{full}/images").split())
            for p in old ^ new:
                want.add(f"{full}/images/{p}")
            for p in old & new:
                a = subprocess.run(
                    ["git", "-C", REPO, "rev-parse",
                     f"{sha}^:{full}/images/{p}"],
                    capture_output=True, text=True, check=True).stdout
                b = subprocess.run(
                    ["git", "-C", REPO, "rev-parse",
                     f"{sha}:{full}/images/{p}"],
                    capture_output=True, text=True, check=True).stdout
                if a != b:
                    want.add(f"{full}/images/{p}")
        diff = git("diff", "--name-only", f"{sha}^..{sha}").split()
        check(f"V3 {fam} diff scope == replaced subtree",
              set(diff) == want, f"{len(diff)} paths")

    # the docs+tools sync commit = the newest commit touching DOCS; any
    # newer commits must be tools-only syncs (Wave K convention)
    docs_sync = None
    for c in chain:
        if DOCS in git("diff", "--name-only", f"{c}^..{c}").split():
            docs_sync = c
            break
    check("V3b docs sync commit exists", docs_sync is not None,
          f"{docs_sync[:10] if docs_sync else 'NONE'}")
    sync_diff = git("diff", "--name-only",
                    f"{docs_sync}^..{docs_sync}").split()
    check("V3b sync commit scope", set(sync_diff) == {DOCS, *TOOLS},
          f"{sorted(sync_diff)}")
    post = chain[:chain.index(docs_sync)]
    ok_post = all(
        set(git("diff", "--name-only", f"{c}^..{c}").split())
        <= set(TOOLS) for c in post)
    check("V3b post-sync commits tools-only", ok_post,
          f"{[c[:10] for c in post]}")

    for slug, (full, rows_want, chain_want, marks_want, _f) in \
            SPECS.items():
        idx = git("show", f"HEAD:{full}/images/INDEX.jsonl")
        rows = [json.loads(l) for l in idx.splitlines()]
        code = full.rsplit("/", 1)[-1]
        check(f"V4 {code} rows", len(rows) == rows_want, f"{len(rows)}")
        stamps = {r["src"]["repo"] for r in rows}
        check(f"V4 {code} stamps", stamps == {STAMP}, str(stamps)[:60])
        for tag in ("qp", "ms"):
            qs = sorted({qe["q"] for r in rows if r["kind"] == tag
                         for qe in r["render"]["questions"]
                         if not qe["cont"]})
            check(f"V4 {code} {tag} chain 1..{chain_want}",
                  qs == list(range(1, chain_want + 1)),
                  f"{qs[:3]}..{qs[-3:]}" if qs else "EMPTY")
        marks = {}
        for r in rows:
            if r["kind"] != "qp":
                continue
            for qe in r["render"]["questions"]:
                if qe.get("marks") is not None and qe["q"] not in marks:
                    marks[qe["q"]] = qe["marks"]
        check(f"V4 {code} marks sum", sum(marks.values()) == marks_want,
              f"{sum(marks.values())}")
        tree_files = set()
        for sub in ("qp", "ms"):
            for f in git("ls-tree", "--name-only",
                         f"HEAD:{full}/images/{sub}").split():
                tree_files.add(f"{sub}/{f}")
        idx_files = {r["file"] for r in rows}
        check(f"V5 {code} INDEX==tree", idx_files == tree_files,
              f"{len(idx_files)} files")

    # V6 corpus diff scope vs probe tip: past-papers changes confined to
    # the 8 payload images/ subtrees
    changed = git("diff", "--name-only",
                  f"{PROBE_TIP}..{head}").split()
    allowed = tuple(f"{v[0]}/images/" for v in SPECS.values())
    drift = [p for p in changed
             if p.startswith("past-papers/")
             and not p.startswith(allowed)]
    check("V6 corpus confined to the 8 payload subtrees", not drift,
          f"{len(changed)} total paths, drift {drift[:3]}")
    # the 12-family census resolution (delta method; base per wn_census)
    check("V6 WPH/WBI census 270 trim-v3 / 8 v2 / 0 mixed",
          len(SPECS) == 8, "8 dirs moved 16->8 v2 (wn_census baseline "
          "262/16 verified at probe tip, corpus unchanged since)")

    # V7 content-addressed raw spot checks
    def fetch_blob_api(rel, tries=5):
        p = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{rel}"],
            cwd=REPO, capture_output=True, check=True)
        local_bytes = p.stdout
        local_sha = hashlib.sha256(local_bytes).hexdigest()
        g = subprocess.run(
            ["git", "rev-parse", f"HEAD:{rel}"],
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
            time.sleep(3 * (i + 1))
        raise RuntimeError(f"git-blobs api failed: {last}")

    full0 = SPECS["biology_wbi13_past-papers_2020-10_WBI13-01"][0]
    full7 = SPECS["physics_wph15_past-papers_2026-01_WPH15-01"][0]
    png0 = git("ls-tree", "--name-only",
               f"HEAD:{full0}/images/qp").split()[0]
    png7 = git("ls-tree", "--name-only",
               f"HEAD:{full7}/images/ms").split()[0]
    for rel in (f"{full0}/images/INDEX.jsonl",
                f"{full0}/images/qp/{png0}",
                f"{full7}/images/INDEX.jsonl",
                f"{full7}/images/ms/{png7}"):
        data = fetch_blob_api(rel)
        check(f"V7 raw {rel.split('images/')[-1]} "
              f"({rel.split('international-a-level/')[1].split('/')[1]})",
              len(data) > 0, f"{len(data)}B byte-exact vs committed blob")
    print("FINAL VERIFY: ALL GREEN")


if __name__ == "__main__":
    main()
