#!/usr/bin/env python3
"""task46_45_wo_materialize.py — Wave O probe, step 1: materialize the
4 remaining refusal dirs' canonical PDFs + manifest.yaml from origin/main
into the wave_o_stage tree (outside the repo), plus the HEAD render lib.

The 4 dirs = the addendum-43/44 flagged-not-executed route classes:
  wph15 2021-01 WPH15-01   (q3miss  — Regular-font q3 number)
  wbi15 2026-06 WBI15-01A  (dprun   — section-restart 1..8 x2)
  wph12 2022-01 WPH12-01   (ms910   — continuation label-anchor window)
  wbi14 2026-06 WBI14-01   (ocrq1   — scanned QP, q1 OCR `|} 1)`)

Read-only vs the repo; every materialized file records its origin path
and sha256 (vs the git blob) into wave_o_stage/materialize_report.json.
Idempotent: existing files with matching sha are kept.
"""
import hashlib
import json
import os
import subprocess

REPO = "/home/z/my-project/syllabai-pastpapers"
STAGE = "/home/z/my-project/wave_o_stage"
REF = "origin/main"
LIB = "scripts/pp_2121_trim_lib.py"

IAL = "past-papers/pearson-edexcel/international-a-level"
DIRS = [
    f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01",
    f"{IAL}/biology/wbi15/past-papers/2026-06/WBI15-01A",
    f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01",
    f"{IAL}/physics/wph15/past-papers/2021-01/WPH15-01",
]
# the misfile evidence dirs (read-only HEAD checks, no PDF materialization
# needed beyond the manifests)
MISFILE = [
    f"{IAL}/biology/wbi16/past-papers/2019-06/WBI16-01",
    f"{IAL}/physics/wph14/past-papers/2019-06/WPH14-01",
    f"{IAL}/physics/wph15/past-papers/2019-06/WPH15-01",
    f"{IAL}/physics/wph16/past-papers/2019-06/WPH16-01",
]
MISFILE_LANES = [
    f"{IAL}/physics/wph04/past-papers/2019-06/WPH04-01",
    f"{IAL}/physics/wph05/past-papers/2019-06/WPH05-01",
    f"{IAL}/physics/wph06/past-papers/2019-06/WPH06-01",
    f"{IAL}/biology/wbi06/past-papers/2019-06/WBI06-01",
]


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args[:2]}: {r.stderr[:300]}")
    return r.stdout


def blob_sha(path):
    return git("rev-parse", f"{REF}:{path}").decode().strip()


def main():
    os.makedirs(f"{STAGE}/pdfs", exist_ok=True)
    os.makedirs(f"{STAGE}/lib", exist_ok=True)
    report = {"ref": REF, "lib_blob": None, "dirs": {}, "misfiles": {},
              "misfile_lanes": {}}
    # HEAD lib
    lib_blob = blob_sha(LIB)
    lib_dst = f"{STAGE}/lib/pp_2121_trim_lib.py"
    want = git("show", f"{REF}:{LIB}")
    if not os.path.exists(lib_dst) or \
            hashlib.sha256(open(lib_dst, "rb").read()).hexdigest() != \
            hashlib.sha256(want).hexdigest():
        open(lib_dst, "wb").write(want)
    report["lib_blob"] = lib_blob
    report["lib_sha256"] = hashlib.sha256(want).hexdigest()
    for d in DIRS:
        slug = d.replace(f"{IAL}/", "").replace("/", "_")
        entry = {"slug": slug}
        for fn in ("qp.pdf", "ms.pdf", "manifest.yaml"):
            src = f"{d}/{fn}"
            data = git("show", f"{REF}:{src}")
            dst = f"{STAGE}/pdfs/{slug}_manifest.yaml" \
                if fn == "manifest.yaml" else f"{STAGE}/pdfs/{slug}_{fn}"
            need = True
            if os.path.exists(dst):
                cur = hashlib.sha256(open(dst, "rb").read()).hexdigest()
                need = cur != hashlib.sha256(data).hexdigest()
            if need:
                open(dst, "wb").write(data)
            entry[fn] = {"stage": dst,
                         "blob_sha": blob_sha(src),
                         "sha256": hashlib.sha256(data).hexdigest(),
                         "bytes": len(data)}
        report["dirs"][d] = entry
    # misfile evidence: manifests + images/ presence at HEAD (read-only)
    for d in MISFILE + MISFILE_LANES:
        entry = {}
        try:
            man = git("show", f"{REF}:{d}/manifest.yaml").decode()
            entry["manifest_official_reference"] = next(
                (ln.split(":", 1)[1].strip() for ln in man.splitlines()
                 if ln.strip().startswith("official_reference")), None)
            entry["manifest_bytes"] = len(man)
        except RuntimeError as e:
            entry["manifest_error"] = str(e)[:200]
        tree = git("ls-tree", f"{REF}:{d}").decode()
        entry["has_images_dir"] = "images" in tree
        entry["top_level"] = sorted(
            ln.split("\t")[-1] for ln in tree.strip().splitlines())
        if d in MISFILE:
            report["misfiles"][d] = entry
        else:
            report["misfile_lanes"][d] = entry
    out = f"{STAGE}/materialize_report.json"
    json.dump(report, open(out, "w"), indent=1)
    print(f"lib blob {report['lib_blob'][:12]} -> {lib_dst}")
    for d in DIRS:
        e = report["dirs"][d]
        print(f"  {d.split('international-a-level/')[1]:50s} "
              f"qp={e['qp.pdf']['bytes']:>8}B ms={e['ms.pdf']['bytes']:>8}B "
              f"manifest={e['manifest.yaml']['bytes']}B")
    print("misfile dirs:")
    for d, e in report["misfiles"].items():
        print(f"  {d.split('international-a-level/')[1]:50s} ref="
              f"{e.get('manifest_official_reference')} images="
              f"{e['has_images_dir']}")
    print("misfile lanes:")
    for d, e in report["misfile_lanes"].items():
        print(f"  {d.split('international-a-level/')[1]:50s} ref="
              f"{e.get('manifest_official_reference')} images="
              f"{e['has_images_dir']}")
    print(f"report -> {out}")


if __name__ == "__main__":
    main()
