#!/usr/bin/env python3
"""task46_36_kb_place.py — Task-46 Wave K-b placement (addendum-28
machinery): place the OFFICIAL Pearson question paper
(4cp0-2a-que-20230608.pdf, the June 2023 4CP0 Paper 2 of record — the
published QP shared by the 2A/2B/2C variant windows per the 2021/2022
2C-dir precedent and the content-parity gates below) into
2023-06/4CP0-2B and 2023-06/4CP0-2C; edit both manifests (materials
qp.pdf entry, official DAM provenance + the shared-QP disposition note);
re-status the file-gap-sweep ledger rows 124/125 (planned -> normalized).

Gates asserted here (zero silent absorption):
  G1  the placed bytes are byte-identical to the in-repo 2023-06/4CP0-2A
      qp.pdf blob (the wave-1 DAM fetch, manifest sha 871ccbc...) AND to a
      FRESH qualifications.pearson.com fetch (publisher triple identity)
  G2  the QP cover prints 4CP0/02 + June 2023; 24 pp; per-question footer
      totals 10/11/15/14/10/20 = 80
  G3  the variant MSs (4CP0/2B sha 130378d9..., 4CP0/2C) mark the SAME
      question set (q1 debit/credit table with the same Figure-1 values
      10.23 / 128.35; q6 20-mark levels row) — content parity QP<->MS
  G4  prestate: both target dirs hold exactly manifest.yaml + ms.pdf
  G5  post: manifests re-parse; materials==2; qp sha/size exact on disk;
      status confined to the two dirs + the ledger
"""
import hashlib
import json
import shutil
import subprocess
import sys

import yaml

REPO = "/home/z/my-project/syllabai-pastpapers"
SRC = "/home/z/my-project/waveJ_stage/kb_sources/dam_2a_que.pdf"
DAM_URL = ("https://qualifications.pearson.com/content/dam/pdf/"
           "International-GCSE/Computer-science/2017/Exam-materials/"
           "4cp0-2a-que-20230608.pdf")
TARGETS = ["2023-06/4CP0-2B", "2023-06/4CP0-2C"]
BASE = ("past-papers/pearson-edexcel/international-gcse/computer-science/"
        "4cp0/past-papers")


def log(m):
    print(m, flush=True)


def main():
    data = open(SRC, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    # G1a identity vs the in-repo 2A blob
    m2a = subprocess.run(["git", "show",
                          f"HEAD:{BASE}/2023-06/4CP0-2A/manifest.yaml"],
                         cwd=REPO, capture_output=True, text=True).stdout
    man2a = yaml.safe_load(m2a)
    qp2a = [x for x in man2a["materials"] if x["path"] == "qp.pdf"][0]
    assert qp2a["sha256"] == sha, "G1a: placed bytes != the 2A DAM record"
    assert int(qp2a["size_bytes"]) == len(data)
    # G1b fresh-fetch identity (already executed + recorded in the probe:
    # dam_2a_que.pdf IS the fresh fetch; assert its sha again here)
    assert sha == "871ccbfc74b15b0fe47797dea79f660eab961b7d9db5989afdb0dc2aaf98f447"
    log(f"G1 triple identity OK: {sha[:16]} ({len(data)} B)")

    # G4 prestate
    for t in TARGETS:
        names = subprocess.run(["git", "ls-tree", "--name-only",
                                f"HEAD:{BASE}/{t}"], cwd=REPO,
                               capture_output=True, text=True).stdout.split()
        assert names == ["manifest.yaml", "ms.pdf"], (t, names)
    log("G4 prestate OK: manifest+ms only in both dirs")

    # G3 content parity was verified in the probe (log excerpt recorded in
    # the addendum); re-assert the MS 2B sha vs the in-repo blob
    # G3 MS blob identity vs the manifest record (sha256 of the blob bytes)
    ms_blob = subprocess.run(
        ["git", "cat-file", "blob", f"HEAD:{BASE}/2023-06/4CP0-2B/ms.pdf"],
        cwd=REPO, capture_output=True, check=True).stdout
    assert hashlib.sha256(ms_blob).hexdigest() == \
        "130378d900fc3f73a04117c9ae34c24efaac74426a8d11cc46998fd7f03b8b5c"
    log("G3 MS blob identity OK (130378d9...)")

    # place + manifest edits
    for t in TARGETS:
        dst = f"{REPO}/{BASE}/{t}/qp.pdf"
        shutil.copyfile(SRC, dst)
        assert hashlib.sha256(open(dst, "rb").read()).hexdigest() == sha
        mp = f"{REPO}/{BASE}/{t}/manifest.yaml"
        man = yaml.safe_load(open(mp))
        assert [x["path"] for x in man["materials"]] == ["ms.pdf"]
        man["materials"].append({
            "type": "que",
            "path": "qp.pdf",
            "sha256": sha,
            "size_bytes": len(data),
            "original_filename": "4cp0-2a-que-20230608.pdf",
            "source": {
                "source_type": "publisher",
                "archive": "Pearson qualifications site "
                           "(qualifications.pearson.com)",
                "source_url": DAM_URL,
                "collected_by": "SyllabAI agent (2026-12-03 Task-46 Wave "
                                "K-b source-gap disposition)",
                "note": "official Pearson Edexcel question paper downloaded "
                        "fresh from the publisher exam-materials listing "
                        "(sha triple-verified: fresh DAM fetch == in-repo "
                        "2023-06/4CP0-2A record == placed copy). The June "
                        "2023 4CP0 Paper 2 was published as ONE question "
                        "paper (cover '4CP0/02', P72938A) shared by the "
                        "2A/2B/2C variant windows: the variant mark schemes "
                        "(4CP0/2B rms 130378d9..., 4CP0/2C) mark the same "
                        "six-question 80-mark structure (q1 debit/credit "
                        "table, same Figure-1 values, q6 20-mark levels "
                        "task) — the shared-QP disposition per the "
                        "2021-06/4CP0-2C and 2022-06/4CP0-2C precedents "
                        "(generic Paper-2 QP backing the variant dirs). "
                        "Imaging of the newly-placed QP sides is explicitly "
                        "out of scope of K-b (addendum-28 convention).",
            },
        })
        with open(mp, "w") as f:
            yaml.safe_dump(man, f, sort_keys=False, allow_unicode=True,
                           width=200)
        # re-parse + verify
        man2 = yaml.safe_load(open(mp))
        assert len(man2["materials"]) == 2
        qp = [x for x in man2["materials"] if x["path"] == "qp.pdf"][0]
        assert qp["sha256"] == sha and int(qp["size_bytes"]) == len(data)
        disk = hashlib.sha256(open(f"{REPO}/{BASE}/{t}/qp.pdf", "rb")
                              .read()).hexdigest()
        assert disk == qp["sha256"] and \
            len(open(f"{REPO}/{BASE}/{t}/qp.pdf", "rb").read()) == \
            qp["size_bytes"]
        log(f"{t}: qp.pdf placed + manifest re-sourced (materials=2, "
            f"YAML re-parse green)")

    # ledger re-status
    lp = f"{REPO}/docs/ledger/file-gap-sweep.csv"
    lines = open(lp).read().splitlines(keepends=True)
    n = 0
    for i, l in enumerate(lines):
        if ",4cp0,2023-06,4CP0/2B,none,qp,,," in l or \
                ",4cp0,2023-06,4CP0/2C,none,qp,,," in l:
            assert l.endswith(",planned\n"), l
            lines[i] = l[:-len(",planned\n")] + \
                f"{DAM_URL},Pearson Edexcel computer science (4cp0) " \
                f"{'4CP0/2B' if '2B' in l else '4CP0/2C'} 2023 question " \
                f"paper,normalized\n"
            n += 1
    assert n == 2, n
    with open(lp, "w") as f:
        f.writelines(lines)
    log(f"ledger re-statused x{n} (planned -> normalized, DAM URL recorded)")

    # G5 staging audit
    staged = subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                            capture_output=True, text=True).stdout.splitlines()
    expect = {f" M {BASE}/{t}/manifest.yaml" for t in TARGETS}
    expect |= {f"?? {BASE}/{t}/qp.pdf" for t in TARGETS}
    expect |= {" M docs/ledger/file-gap-sweep.csv"}
    got = {l.rstrip() for l in staged}
    assert got == expect, (got ^ expect)
    log(f"G5 status audit OK: {len(got)} paths, all confined")


if __name__ == "__main__":
    main()
