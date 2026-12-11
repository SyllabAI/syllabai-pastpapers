#!/usr/bin/env python3
"""task46_41_k4_exec.py — Task-46 Wave M execution driver (addendum-41
proposal ratified, operator 'Ratify' 2026-12-11 trace 1a265d0a2e5cc075).

Steps (resume-safe by stage records):
  preflight  HEAD==origin==e33629a0 (the addendum-41 tip), lib blob
             d717a4cc @HEAD (no lib change since 38681ae0d6), worktree
             clean, probe staging present
  phaseA     both dirs: 2 fresh-interpreter renders at HEAD (det2) +
             10-gate QA (G1 ok / G2 det2 / G3 probe-tree equality
             modulo stamp / G4 schema parity vs the Wave-L reference /
             G5 provenance stamp+paths+source-sha+blob parity /
             G6 prestate zero-image / G7 INDEX==tree / G8 projections
             vs the probe staging summary / G9 chains complete 1..N /
             G10 k4 marks reconciliation three-way fresh recompute)
  phaseB     place r1 images/ into the repo worktree, stage exactly the
             78 files, family commit 4hb0 (append-only) + push
  addendum42 docs addendum-42 append + executor/verify tools sync
             commit + push
  verify     final verify on the pushed state (see
             task46_41_k4_final_verify.py)

Usage: task46_41_k4_exec.py <step>
"""
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/wave_m_k4/stage"
PROBE = f"{ROOT}/wave_m_k4/probe/renders"
WORKER = f"{REPO}/scripts/task46_36_worker.py"
LIB = "scripts/pp_2121_trim_lib.py"
LIB_BLOB = "d717a4cc0a26f986dbfd561f9cfbf12c9f00dbdb"
BASE_TIP = "e33629a08e1409ae471d400317cfa79079290f73"

QUEUE = {
    "2012-06/4HB0-01": {
        "full": ("past-papers/pearson-edexcel/international-gcse/"
                 "human-biology/4hb0/past-papers/2012-06/4HB0-01"),
        "sides": ("qp", "ms"),
        "probe_tree": f"{PROBE}/ocr_default_2012-06_4HB0-01",
    },
    "2012-06/4HB0-02": {
        "full": ("past-papers/pearson-edexcel/international-gcse/"
                 "human-biology/4hb0/past-papers/2012-06/4HB0-02"),
        "sides": ("qp", "ms"),
        "probe_tree": f"{PROBE}/ocr_default_2012-06_4HB0-02",
    },
}
ROUTE = {"ref_check": "ratified", "qp_text_source": "ocr",
         "body_extent_mode": "modal", "qp_marker_mode": "task44",
         "ms_marker_mode": "task44"}

WANT_FILES = {"2012-06/4HB0-01": 48, "2012-06/4HB0-02": 28}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:400]}")
    return r.stdout


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def tree_state(images_dir):
    out = {}
    for root, _dirs, files in os.walk(images_dir):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, images_dir).replace(os.sep, "/")] = \
                sha256_file(p)
    return out


def rows_of(out):
    return [json.loads(l) for l in open(f"{out}/images/INDEX.jsonl")]


def norm_row(r):
    r = json.loads(json.dumps(r))
    r.pop("src", None)
    return r


def ensure_blobs(dirkey):
    full = QUEUE[dirkey]["full"]
    files = [n for n in git("ls-tree", "--name-only", f"HEAD:{full}")
             .splitlines() if n.strip() and n != "images"]
    os.makedirs(f"{STAGE}/blobs/{full}", exist_ok=True)
    for f in files:
        if f in ("qp.pdf", "ms.pdf", "manifest.yaml"):
            dst = f"{STAGE}/blobs/{full}/{f}"
            if os.path.exists(dst):
                continue
            data = subprocess.run(
                ["git", "cat-file", "blob", f"HEAD:{full}/{f}"],
                cwd=REPO, capture_output=True, check=True).stdout
            with open(dst, "wb") as fh:
                fh.write(data)
    return full


def render(dirkey, tag):
    full = ensure_blobs(dirkey)
    sides = QUEUE[dirkey]["sides"]
    out = f"{STAGE}/render/{dirkey.replace('/', '_')}/{tag}"
    os.makedirs(out, exist_ok=True)
    a = {
        "lib_dir": f"{REPO}/scripts",
        "qp": f"{STAGE}/blobs/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{STAGE}/blobs/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{STAGE}/blobs/{full}/manifest.yaml",
        "out": out, "sides": list(sides),
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": BASE_TIP[:10],
    }
    a.update(ROUTE)
    a_path, r_path = f"{out}/_args.json", f"{out}/_result.json"
    json.dump(a, open(a_path, "w"), indent=1)
    t0 = time.time()
    p = subprocess.run([sys.executable, WORKER, a_path, r_path],
                       capture_output=True, text=True, timeout=1200)
    dt = round(time.time() - t0, 1)
    assert os.path.exists(r_path), \
        f"{dirkey}/{tag}: worker crashed\n{p.stderr[-800:]}"
    r = json.load(open(r_path))
    r["sec"] = dt
    return r


def k4_reconciliation(dirkey, marks_per_q_ms_side_unused=None):
    """G10: fresh three-way recompute at execution — (a) QP numbered
    footer marks from the stage blobs under the pinned lib's OCR route,
    (b) MS 'Total N marks' sequence from the clean MS text layer,
    (c) the placed rows' marks_per_q — all per-question EXACT."""
    sys.path.insert(0, f"{REPO}/scripts")
    import fitz
    import pp_2121_trim_lib as L
    full = QUEUE[dirkey]["full"]
    code = dirkey.split("/")[1]
    # (a) QP footers under OCR
    doc = fitz.open(f"{STAGE}/blobs/{full}/qp.pdf")
    L.attach_ocr_text(doc, L.ocr_doc_text(doc))
    qp_marks = {}
    for p in range(len(doc)):
        for (y0, q, m) in L.qp_footer_events(L.page_view(doc[p])):
            if q is not None:
                qp_marks[q] = m
    L.detach_ocr_text(doc)
    doc.close()
    # (b) MS totals from the clean text layer
    msd = fitz.open(f"{STAGE}/blobs/{full}/ms.pdf")
    txt = "\n".join(msd[i].get_text("text") for i in range(len(msd)))
    msd.close()
    import re
    ms_seq = [int(t) for t in re.findall(r"Total (\d+) marks", txt)]
    # (c) placed rows
    rows = rows_of(f"{STAGE}/render/{dirkey.replace('/', '_')}/r1")
    row_marks = {}
    for r in rows:
        if r["kind"] != "qp":
            continue
        for qe in r["render"]["questions"]:
            if qe.get("marks") is not None and qe["q"] not in row_marks:
                row_marks[qe["q"]] = qe["marks"]
    ok = ([v for _, v in sorted(qp_marks.items())] == ms_seq
          and row_marks == qp_marks)
    msg = (f"qp{qp_marks} == ms{ms_seq} == rows{row_marks}"
           if ok else f"qp{qp_marks} vs ms{ms_seq} vs rows{row_marks}")
    return ok, msg


def qa(dirkey, r1_out):
    full = QUEUE[dirkey]["full"]
    sides = QUEUE[dirkey]["sides"]
    stamp = f"syllabai-pastpapers@{BASE_TIP[:10]}"
    g = {}

    # G4 schema parity vs the Wave-L reference (4IT1-02 first-row keys)
    ref = subprocess.run(
        ["git", "show",
         "HEAD:past-papers/pearson-edexcel/international-gcse/ict/4it1/"
         "past-papers/2019-06/4IT1-02/images/INDEX.jsonl"],
        cwd=REPO, capture_output=True, text=True, check=True).stdout
    ref_keys = sorted(json.loads(ref.splitlines()[0]).keys())
    erows = rows_of(r1_out)
    g["G4_schema"] = all(sorted(r.keys()) == ref_keys for r in erows)

    # G5 provenance stamp + paths + source pdf sha (stage blob AND repo blob)
    ok_stamp, ok_path, ok_sha, ok_blob = True, True, True, True
    for r in erows:
        if r["src"]["repo"] != stamp:
            ok_stamp = False
        tag = r["kind"]
        if r["src"]["path"] != f"{full}/{tag}.pdf":
            ok_path = False
        sp = r["render"]["source_pdf"]["sha256"]
        if sp != sha256_file(f"{STAGE}/blobs/{full}/{tag}.pdf"):
            ok_sha = False
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{full}/{tag}.pdf"],
            cwd=REPO, capture_output=True, check=True).stdout
        if hashlib.sha256(blob).hexdigest() != sp:
            ok_blob = False
    g["G5_stamp"] = ok_stamp
    g["G5_path"] = ok_path
    g["G5_source_sha"] = ok_sha
    g["G5_blob_parity"] = ok_blob

    # G6 prestate zero-image at HEAD
    pre = subprocess.run(["git", "cat-file", "-e",
                          f"HEAD:{full}/images/INDEX.jsonl"],
                         cwd=REPO, capture_output=True)
    g["G6_prestate"] = pre.returncode != 0

    # G7 INDEX==tree
    files_in_idx = {r["file"] for r in erows}
    ts = tree_state(f"{r1_out}/images")
    files_on_disk = {k for k in ts if k != "INDEX.jsonl"}
    g["G7_index_tree"] = files_in_idx == files_on_disk
    g["G7_pngs"] = len(files_on_disk)

    # G8 projections vs the probe staging summary (the addendum-41 trees)
    probe_tree = QUEUE[dirkey]["probe_tree"]
    psum = json.load(open(f"{probe_tree}/_probe_summary.json"))
    checks = {
        "rows": len(erows) == psum["rows"],
        "rows_per_kind": ({k: sum(1 for r in erows if r["kind"] == k)
                           for k in psum["rows_per_kind"]}
                          == psum["rows_per_kind"]),
        "page_rows": sum(1 for r in erows
                         if r["render"]["render_kind"] == "page")
                   == psum["page_rows"],
        "cont_rows": sum(1 for r in erows
                         if r["render"]["render_kind"] == "cont")
                   == psum["cont_rows"],
        "pngs": len(files_on_disk) == psum["pngs"],
        "marks_sum": True,
    }
    marks = {}
    for r in erows:
        for qe in r["render"]["questions"]:
            if qe.get("marks") is not None and qe["q"] not in marks:
                marks[qe["q"]] = qe["marks"]
    if sum(marks.values()) != psum["marks_sum"]["qp"]:
        checks["marks_sum"] = False
    g["G8_projections"] = all(checks.values())
    g["G8_detail"] = checks

    # G9 chains complete 1..N per side
    ok_chain = True
    for tag in sides:
        qs = sorted({qe["q"] for r in erows if r["kind"] == tag
                     for qe in r["render"]["questions"] if not qe["cont"]})
        ok_chain = ok_chain and bool(qs) and \
            qs == list(range(1, qs[-1] + 1))
    g["G9_chain_complete"] = ok_chain

    # G10 k4 reconciliation (fresh three-way recompute)
    ok, msg = k4_reconciliation(dirkey)
    g["G10_k4_reconciliation"] = ok
    g["G10_k4_detail"] = msg

    # G3 probe-tree equality modulo stamp (rows + PNG digests)
    prows = [norm_row(json.loads(l))
             for l in open(f"{probe_tree}/images/INDEX.jsonl")]
    g["G3_rows_mod_stamp"] = prows == [norm_row(r) for r in erows]
    pts = tree_state(f"{probe_tree}/images")
    g["G3_png_digests"] = all(ts[k] == v for k, v in pts.items()
                              if k != "INDEX.jsonl")
    return g


def step_preflight():
    head = git("rev-parse", "HEAD").strip()
    remote = git("ls-remote", "origin", "main").split()[0]
    assert head == remote == BASE_TIP, \
        f"HEAD {head[:10]} / remote {remote[:10]} != base {BASE_TIP[:10]}"
    blob = git("rev-parse", f"HEAD:{LIB}").strip()
    assert blob == LIB_BLOB, f"lib blob drift: {blob}"
    st = subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                        capture_output=True, text=True).stdout.splitlines()
    # the executor itself is committed with the addendum-42 tools sync —
    # its untracked path is the one whitelisted dirty entry
    other = [l for l in st if not l.startswith(" D")
             and l != "?? scripts/task46_41_k4_exec.py"]
    assert not other, f"worktree dirty: {other[:5]}"
    for dirkey in QUEUE:
        assert os.path.isfile(f"{QUEUE[dirkey]['probe_tree']}"
                              "/images/INDEX.jsonl"), \
            f"probe staging missing: {dirkey}"
    log(f"preflight GREEN (HEAD {head[:10]}, lib blob {blob[:12]}, "
        "probe staging present)")


def step_phaseA():
    os.makedirs(f"{STAGE}/reports", exist_ok=True)
    rep_path = f"{STAGE}/reports/phaseA.json"
    rep = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
    allok = True
    for dirkey in sorted(QUEUE):
        if rep.get(dirkey, {}).get("phaseA_done"):
            log(f"{dirkey}: cached")
            allok = allok and rep[dirkey]["all_gates"]
            continue
        r1 = render(dirkey, "r1")
        if not r1.get("ok"):
            rep[dirkey] = {"phaseA_done": False, "error": r1.get("error")}
            json.dump(rep, open(rep_path, "w"), indent=1)
            raise RuntimeError(f"{dirkey} render1 refused: "
                               f"{r1.get('error')}")
        r2 = render(dirkey, "r2")
        t1 = tree_state(f"{STAGE}/render/{dirkey.replace('/', '_')}"
                        "/r1/images")
        t2 = tree_state(f"{STAGE}/render/{dirkey.replace('/', '_')}"
                        "/r2/images")
        det2 = (t1 == t2) and r2.get("ok")
        gates = qa(dirkey, f"{STAGE}/render/{dirkey.replace('/', '_')}"
                           "/r1")
        gates["G1_ok"] = True
        gates["G2_det2"] = det2
        gate_bools = {k: v for k, v in gates.items()
                      if k.startswith("G") and isinstance(v, bool)}
        ok = all(gate_bools.values())
        rep[dirkey] = {"phaseA_done": True, "all_gates": ok,
                       "gates": gates, "sec": r1["sec"],
                       "head": BASE_TIP[:10]}
        json.dump(rep, open(rep_path, "w"), indent=1)
        bad = [k for k, v in gate_bools.items() if v is False]
        log(f"{dirkey}: {'PASS' if ok else 'FAIL'} "
            f"({r1['sec']}s){' FAIL:' + ','.join(bad) if bad else ''}")
        allok = allok and ok
    assert allok, "Phase A gates FAILED"
    log("Phase A: 10/10 ALL GATES GREEN on both dirs")


def step_phaseB():
    rep = json.load(open(f"{STAGE}/reports/phaseA.json"))
    assert all(v.get("all_gates") for v in rep.values()), \
        "Phase B refused: Phase A gates not all green"
    staged = []
    for dirkey, full in ((d, QUEUE[d]["full"]) for d in sorted(QUEUE)):
        r1 = f"{STAGE}/render/{dirkey.replace('/', '_')}/r1/images"
        dst = f"{REPO}/{full}/images"
        if not os.path.isdir(dst):
            os.makedirs(dst)
            for sub in ("qp", "ms"):
                os.makedirs(f"{dst}/{sub}", exist_ok=True)
                for f in sorted(os.listdir(f"{r1}/{sub}")):
                    data = open(f"{r1}/{sub}/{f}", "rb").read()
                    with open(f"{dst}/{sub}/{f}", "wb") as fh:
                        fh.write(data)
            data = open(f"{r1}/INDEX.jsonl", "rb").read()
            with open(f"{dst}/INDEX.jsonl", "wb") as fh:
                fh.write(data)
        else:
            # resume-safe: an interrupted earlier pass placed the tree;
            # assert it equals the r1 render before staging
            t_dst = tree_state(dst)
            t_r1 = tree_state(r1)
            assert t_dst == t_r1, \
                f"resume mismatch {dst}: placed tree != r1 render"
        staged.append(f"{full}/images")
    git("add", "--", *staged)
    st = git("status", "--porcelain").splitlines()
    adds = [l for l in st if l.startswith("A ")]
    other = [l for l in st if not l.startswith("A ")
             and not l.startswith(" D")
             and l != "?? scripts/task46_41_k4_exec.py"]
    want = sum(WANT_FILES.values()) + len(QUEUE)  # pngs + 2 INDEX
    assert len(adds) == want, f"staged {len(adds)} != {want}"
    assert not other, f"unexpected status outside the adds: {other[:5]}"
    msg = (
        "images(4HB0): place 76 question renders beside pdfs (2 dirs) - "
        "addendum-41 Wave M (2 dir(s) the ratified broken-CMap OCR route "
        "(qp_text_source='ocr', ref_check='ratified', zero lib change), "
        "re-identified from the addendum-36/39 mixed-geometry flag: the "
        "raw text layer is wholesale CID-garbled and the true labels sit "
        "in a single standard gutter column inside every default gate); "
        "Phase A 10/10 ALL GATES GREEN x2 dirs at HEAD "
        f"{BASE_TIP[:10]} (det2 byte-identical, probe-staging equality "
        "modulo src.repo head, INDEX==tree, schema parity vs 4IT1-02, "
        "provenance stamp/path/source-sha/blob-parity, prestate "
        "zero-image, chains qp 1..12 + ms 1..12 / qp 1..6 + ms 1..6 "
        "complete, G10 marks reconciliation PER-QUESTION EXACT three-way "
        "fresh recompute (QP OCR footers == MS totals == row marks, sums "
        "120/60), blank pages dropped by the recorded discipline); "
        "append-only (+78/-0): 4HB0-01 49 = 1 qp page + 23 qp crops + "
        "2 ms pages + 22 ms crops + INDEX, 4HB0-02 29 = 1 + 13 + 2 + 12 "
        "+ INDEX; the 4hb0 lane completes 26/26. Base e33629a0 "
        "(addendum-41 tip)")
    git("commit", "-m", msg)
    sha = git("rev-parse", "HEAD").strip()
    git("push", "origin", "main")
    remote = git("ls-remote", "origin", "main").split()[0]
    assert remote == sha, f"ls-remote {remote[:10]} != local {sha[:10]}"
    json.dump({"family_commit": sha},
              open(f"{STAGE}/reports/phaseB.json", "w"), indent=1)
    log(f"Phase B: family commit {sha[:10]} pushed (4hb0, +78/-0)")


STEPS = {
    "preflight": step_preflight,
    "phaseA": step_phaseA,
    "phaseB": step_phaseB,
}


def main():
    step = sys.argv[1]
    assert step in STEPS, f"unknown step {step}"
    STEPS[step]()
    log(f"step {step}: DONE")


if __name__ == "__main__":
    main()
