#!/usr/bin/env python3
"""task46_43_wn_materialize.py — Wave N probe, step 2: materialize the
16 refusal-queue dirs' canonical PDFs + manifest.yaml from origin/main
into the wave_n_stage tree (outside the repo), plus the HEAD render lib.

Read-only vs the repo; every materialized file records its origin path
and sha256 (vs the git blob) into wave_n_stage/materialize_report.json.
Idempotent: existing files with matching sha are kept.
"""
import hashlib
import json
import os
import subprocess

REPO = "/home/z/my-project/syllabai-pastpapers"
STAGE = "/home/z/my-project/wave_n_stage"
REF = "origin/main"
LIB = "scripts/pp_2121_trim_lib.py"

IAL = "past-papers/pearson-edexcel/international-a-level"
DIRS = [
    f"{IAL}/biology/wbi13/past-papers/2020-10/WBI13-01",
    f"{IAL}/biology/wbi13/past-papers/2023-06/WBI13-01",
    f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01",
    f"{IAL}/biology/wbi15/past-papers/2025-06/WBI15-01",
    f"{IAL}/biology/wbi15/past-papers/2026-06/WBI15-01A",
    f"{IAL}/biology/wbi16/past-papers/2019-06/WBI16-01",
    f"{IAL}/physics/wph12/past-papers/2022-01/WPH12-01",
    f"{IAL}/physics/wph12/past-papers/2025-10/WPH12-01A",
    f"{IAL}/physics/wph14/past-papers/2019-06/WPH14-01",
    f"{IAL}/physics/wph14/past-papers/2025-10/WPH14-01A",
    f"{IAL}/physics/wph15/past-papers/2019-06/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2021-01/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01",
    f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01A",
    f"{IAL}/physics/wph15/past-papers/2026-01/WPH15-01",
    f"{IAL}/physics/wph16/past-papers/2019-06/WPH16-01",
]
# scanned-QP class per the 2026-10-31 redo record
SCANNED = [
    f"{IAL}/biology/wbi14/past-papers/2026-06/WBI14-01",
    f"{IAL}/physics/wph15/past-papers/2019-06/WPH15-01",
    f"{IAL}/physics/wph16/past-papers/2019-06/WPH16-01",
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
    report = {"ref": REF, "lib_blob": None, "dirs": {}}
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
        code = d.rsplit("/", 1)[1]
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
    report["scanned_class"] = SCANNED
    out = f"{STAGE}/materialize_report.json"
    json.dump(report, open(out, "w"), indent=1)
    print(f"lib blob {report['lib_blob'][:12]} -> {lib_dst}")
    for d in DIRS:
        e = report["dirs"][d]
        print(f"  {d.split('international-a-level/')[1]:55s} "
              f"qp={e['qp.pdf']['bytes']:>8}B ms={e['ms.pdf']['bytes']:>8}B "
              f"manifest={e['manifest.yaml']['bytes']}B")
    print(f"report -> {out}")


if __name__ == "__main__":
    main()
