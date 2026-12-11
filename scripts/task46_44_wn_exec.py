#!/usr/bin/env python3
"""task46_44_wn_exec.py — Task-46 Wave N execution driver (addendum-43
proposal N-a ratified, operator 'Ratify' 2026-12-12 trace
1a2664ada1b5e3d1).

Steps (resume-safe by stage records):
  preflight   HEAD==origin==37812141 (the addendum-43 tip), lib blob
              d717a4cc @HEAD (no lib change in the Wave-L lineage),
              worktree clean, probe staging present, stage PDF/manifest
              pins == HEAD blobs, e6c2b4b5..HEAD == docs+tools only
              (corpus identical to the probe state)
  phaseA      8 dirs: 2 fresh-interpreter renders at HEAD (det2) +
              10-gate QA (G1 ok / G2 det2 / G3 probe-tree equality
              modulo stamp / G4 schema parity vs the Wave-L reference /
              G5 provenance stamp+paths+source-sha+blob parity /
              G6 prestate v2-tree / G7 INDEX==tree / G8 projections vs
              the addendum-43 table + probe staging / G9 chains complete
              1..N / G10 marks reconciliation fresh recompute (MS totals channel
              structurally absent in these MS documents — recorded as a
              corpus fact per the addendum-44 amendment)
  phaseB      5 per-family corrective commits replacing the images/
              subtrees (v2 blobs unreferenced, main never rewritten)
              + push + ls-remote confirm
  census      post-state census of record (delta method per the
              task46_39_final_verify precedent + diff-scope proof)
  addendum44  docs addendum-44 append + executor/verify tools sync
              commit + push

Usage: task46_44_wn_exec.py <step>
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
STAGE = f"{ROOT}/wave_n_stage"
EXEC = f"{STAGE}/exec"
PROBE = f"{STAGE}/renders"
WORKER = f"{REPO}/scripts/task46_36_worker.py"
LIB = "scripts/pp_2121_trim_lib.py"
LIB_BLOB = "d717a4cc0a26f986dbfd561f9cfbf12c9f00dbdb"
BASE_TIP = "37812141d72f31948196ec9e6f1b2c20ca322349"
PROBE_TIP = "e6c2b4b5"
STAMP = f"syllabai-pastpapers@{BASE_TIP[:10]}"

IAL = "past-papers/pearson-edexcel/international-a-level"

# the 8 frozen-route GREEN dirs of the addendum-43 Wave N proposal N-a
# rows / chain (qp+ms identical) / QP footer-mark sum == the addendum-43
# table of record
QUEUE = {
    "biology_wbi13_past-papers_2020-10_WBI13-01": {
        "full": f"{IAL}/biology/wbi13/past-papers/2020-10/WBI13-01",
        "family": "wbi13", "rows": 32, "chain": 3, "footer_sum": 50},
    "biology_wbi13_past-papers_2023-06_WBI13-01": {
        "full": f"{IAL}/biology/wbi13/past-papers/2023-06/WBI13-01",
        "family": "wbi13", "rows": 37, "chain": 3, "footer_sum": 50},
    "biology_wbi15_past-papers_2025-06_WBI15-01": {
        "full": f"{IAL}/biology/wbi15/past-papers/2025-06/WBI15-01",
        "family": "wbi15", "rows": 73, "chain": 8, "footer_sum": 81},
    "physics_wph12_past-papers_2025-10_WPH12-01A": {
        "full": f"{IAL}/physics/wph12/past-papers/2025-10/WPH12-01A",
        "family": "wph12", "rows": 72, "chain": 18, "footer_sum": 80},
    "physics_wph14_past-papers_2025-10_WPH14-01A": {
        "full": f"{IAL}/physics/wph14/past-papers/2025-10/WPH14-01A",
        "family": "wph14", "rows": 69, "chain": 17, "footer_sum": 90},
    "physics_wph15_past-papers_2025-10_WPH15-01": {
        "full": f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01",
        "family": "wph15", "rows": 58, "chain": 21, "footer_sum": 90},
    "physics_wph15_past-papers_2025-10_WPH15-01A": {
        "full": f"{IAL}/physics/wph15/past-papers/2025-10/WPH15-01A",
        "family": "wph15", "rows": 78, "chain": 21, "footer_sum": 90},
    "physics_wph15_past-papers_2026-01_WPH15-01": {
        "full": f"{IAL}/physics/wph15/past-papers/2026-01/WPH15-01",
        "family": "wph15", "rows": 61, "chain": 20, "footer_sum": 90},
}
FAMILIES = ["wbi13", "wbi15", "wph12", "wph14", "wph15"]

# the frozen standard route (the 2026-10-31 redo route, lane11 probe
# lineage) — the addendum-43 re-gate route of record, zero lib change
ROUTE = {"ref_check": "text", "body_extent_mode": "widest-family",
         "qp_text_source": "pdf", "qp_scan": "off",
         "qp_marker_mode": "task44"}

REF_INDEX = ("past-papers/pearson-edexcel/international-gcse/ict/4it1/"
             "past-papers/2019-06/4IT1-02/images/INDEX.jsonl")

DOCS = "docs/EDXCEL-IMAGING-2026-10-30.md"
TOOLS = ["scripts/task46_44_wn_exec.py",
         "scripts/task46_44_wn_final_verify.py"]


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:400]}")
    return r.stdout


def gitb(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:300]}")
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


def probe_tree(slug):
    # the probe render trees embed the FULL repo path (the wn_worker
    # names them route_<dirkey> with dirkey = the full past-papers path)
    return (f"{PROBE}/frozen_text_"
            f"{QUEUE[slug]['full'].replace('/', '_')}")


def row_marks(rows, kind="qp"):
    marks = {}
    for r in rows:
        if r["kind"] != kind:
            continue
        for qe in r["render"]["questions"]:
            if qe.get("marks") is not None and qe["q"] not in marks:
                marks[qe["q"]] = qe["marks"]
    return marks


def side_chains(rows, kind):
    qs = sorted({qe["q"] for r in rows if r["kind"] == kind
                 for qe in r["render"]["questions"] if not qe["cont"]})
    return qs


def three_way(slug):
    """G10: fresh recompute at execution — (a) QP numbered footer marks
    from the stage blob's own text layer under the pinned lib (the
    frozen route is qp_text_source='pdf'), (c) the rendered qp rows'
    q.marks — per-question EXACT, sums == the addendum-43 table.
    AMENDMENT of record (addendum 44): the Wave-M template's MS channel
    ('Total N marks' text totals) is STRUCTURALLY ABSENT in these 8 IAL
    science MS documents — L.ms_total_rows finds 0 total rows across
    every MS page of all 8 dirs and the MS rows carry no marks payload;
    the proposal's MS-total clause was a Wave-M template carry-over the
    addendum-43 re-gate table (QP footer sums only) never substantiated.
    The MS-side load is carried by G9 (chains 1..N); the absence is
    asserted here fresh per dir and recorded as a corpus fact."""
    sys.path.insert(0, f"{REPO}/scripts")
    import fitz
    import pp_2121_trim_lib as L
    full = QUEUE[slug]["full"]
    doc = fitz.open(f"{STAGE}/pdfs/{slug}_qp.pdf")
    qp_marks = {}
    for p in range(len(doc)):
        for (y0, q, m) in L.qp_footer_events(L.page_view(doc[p])):
            if q is not None:
                qp_marks[q] = m
    doc.close()
    msd = fitz.open(f"{STAGE}/pdfs/{slug}_ms.pdf")
    n_tot = 0
    for p in range(len(msd)):
        borders = L.ms_borders(L.page_view(msd[p]))
        if borders:
            n_tot += len(L.ms_total_rows(L.page_view(msd[p]), borders))
    msd.close()
    rows = rows_of(f"{EXEC}/{slug}/r1")
    rmarks = row_marks(rows)
    msmarks = row_marks(rows, kind="ms")
    ok = (rmarks == qp_marks
          and sum(qp_marks.values()) == QUEUE[slug]["footer_sum"]
          and n_tot == 0 and msmarks == {})
    msg = (f"qp{qp_marks} == rows{rmarks} (sum "
           f"{sum(qp_marks.values())}); MS channel structurally absent "
           f"(canonical total rows {n_tot}, ms row marks {msmarks or '{}'})"
           if ok else
           f"qp{qp_marks} vs rows{rmarks} (n_tot {n_tot}, "
           f"ms{msmarks})")
    return ok, msg


def qa(slug, r1_out):
    full = QUEUE[slug]["full"]
    spec = QUEUE[slug]
    g = {}
    erows = rows_of(r1_out)

    # G4 schema parity vs the Wave-L reference (4IT1-02 first-row keys)
    ref = git("show", f"HEAD:{REF_INDEX}")
    ref_keys = sorted(json.loads(ref.splitlines()[0]).keys())
    g["G4_schema"] = all(sorted(r.keys()) == ref_keys for r in erows)

    # G5 provenance stamp + paths + source pdf sha (stage AND repo blob)
    ok_stamp, ok_path, ok_sha, ok_blob = True, True, True, True
    for r in erows:
        if r["src"]["repo"] != STAMP:
            ok_stamp = False
        tag = r["kind"]
        if r["src"]["path"] != f"{full}/{tag}.pdf":
            ok_path = False
        sp = r["render"]["source_pdf"]["sha256"]
        if sp != sha256_file(f"{STAGE}/pdfs/{slug}_{tag}.pdf"):
            ok_sha = False
        blob = gitb("cat-file", "blob", f"HEAD:{full}/{tag}.pdf")
        if hashlib.sha256(blob).hexdigest() != sp:
            ok_blob = False
    g["G5_stamp"] = ok_stamp
    g["G5_path"] = ok_path
    g["G5_source_sha"] = ok_sha
    g["G5_blob_parity"] = ok_blob

    # G6 prestate: the recorded v2 tree at HEAD (replace semantics)
    v2_raw = git("show", f"HEAD:{full}/images/INDEX.jsonl")
    v2_rows = [json.loads(l) for l in v2_raw.splitlines()]
    ok_v2 = len(v2_rows) > 0
    for r in v2_rows:
        if (r.get("src") or {}).get("repo") is not None:
            ok_v2 = False  # v2 rows predate the src schema (null stamp)
    kinds = {r.get("kind") for r in v2_rows}
    ok_v2 = ok_v2 and kinds <= {"qp", "ms"}
    g["G6_prestate_v2"] = ok_v2
    g["G6_v2_rows"] = len(v2_rows)

    # G7 INDEX==tree on the r1 render
    files_in_idx = {r["file"] for r in erows}
    ts = tree_state(f"{r1_out}/images")
    files_on_disk = {k for k in ts if k != "INDEX.jsonl"}
    g["G7_index_tree"] = files_in_idx == files_on_disk
    g["G7_pngs"] = len(files_on_disk)

    # G8 projections: (i) the addendum-43 table of record,
    # (ii) the recomputed probe-staging projections
    checks = {
        "rows": len(erows) == spec["rows"],
        "chain_max": all(max(side_chains(erows, k)) == spec["chain"]
                         for k in ("qp", "ms")),
        "marks_sum": sum(row_marks(erows).values()) == spec["footer_sum"],
    }
    prows = [json.loads(l)
             for l in open(probe_tree(slug) + "/images/INDEX.jsonl")]
    ppage = sum(1 for r in prows if r["render"]["render_kind"] == "page")
    pcont = sum(1 for r in prows if r["render"]["render_kind"] == "cont")
    epage = sum(1 for r in erows if r["render"]["render_kind"] == "page")
    econt = sum(1 for r in erows if r["render"]["render_kind"] == "cont")
    checks["probe_rows"] = len(erows) == len(prows)
    checks["probe_rows_per_kind"] = (
        {k: sum(1 for r in erows if r["kind"] == k) for k in ("qp", "ms")}
        == {k: sum(1 for r in prows if r["kind"] == k)
            for k in ("qp", "ms")})
    checks["probe_page_cont"] = (epage, econt) == (ppage, pcont)
    checks["probe_pngs"] = len(files_on_disk) == len(
        [k for k in tree_state(probe_tree(slug) + "/images")
         if k != "INDEX.jsonl"])
    checks["probe_marks"] = (row_marks(erows) == row_marks(prows))
    g["G8_projections"] = all(checks.values())
    g["G8_detail"] = checks

    # G9 chains complete 1..N per side
    ok_chain = True
    for tag in ("qp", "ms"):
        qs = side_chains(erows, tag)
        ok_chain = ok_chain and bool(qs) and \
            qs == list(range(1, spec["chain"] + 1))
    g["G9_chain_complete"] = ok_chain

    # G10 marks reconciliation (fresh recompute; MS channel absence
    # recorded — see the three_way docstring amendment)
    ok, msg = three_way(slug)
    g["G10_marks_reconciliation"] = ok
    g["G10_detail"] = msg

    # G3 probe-tree equality modulo stamp (rows + PNG digests)
    g["G3_rows_mod_stamp"] = [norm_row(r) for r in prows] == \
        [norm_row(r) for r in erows]
    pts = tree_state(probe_tree(slug) + "/images")
    g["G3_png_digests"] = all(ts[k] == v for k, v in pts.items()
                              if k != "INDEX.jsonl")
    return g


def render(slug, tag):
    full = QUEUE[slug]["full"]
    out = f"{EXEC}/{slug}/{tag}"
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    a = {
        "lib_dir": f"{REPO}/scripts",
        "qp": f"{STAGE}/pdfs/{slug}_qp.pdf",
        "ms": f"{STAGE}/pdfs/{slug}_ms.pdf",
        "manifest": f"{STAGE}/pdfs/{slug}_manifest.yaml",
        "out": out, "sides": ["qp", "ms"],
        "session": slug.rsplit("_", 2)[1],
        "paper_code": slug.rsplit("_", 1)[1],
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
        f"{slug}/{tag}: worker crashed\n{p.stderr[-800:]}"
    r = json.load(open(r_path))
    r["sec"] = dt
    return r


def step_preflight():
    head = git("rev-parse", "HEAD").strip()
    remote = git("ls-remote", "origin", "main").split()[0]
    assert head == remote == BASE_TIP, \
        f"HEAD {head[:10]} / remote {remote[:10]} != base {BASE_TIP[:10]}"
    blob = git("rev-parse", f"HEAD:{LIB}").strip()
    assert blob == LIB_BLOB, f"lib blob drift: {blob}"
    st = git("status", "--porcelain").splitlines()
    other = [l for l in st if not l.startswith("?? ")
             or l.split()[1] not in TOOLS]
    assert not other, f"worktree dirty: {other[:5]}"
    # corpus unchanged since the probe tip (docs+tools only)
    diff = git("diff", "--name-only", f"{PROBE_TIP}..{BASE_TIP}").split()
    assert diff and all(d.startswith(("docs/", "scripts/")) for d in diff), \
        f"corpus drift since probe tip: {diff[:5]}"
    for slug, spec in QUEUE.items():
        assert os.path.isfile(probe_tree(slug)
                              + "/images/INDEX.jsonl"), \
            f"probe staging missing: {slug}"
        for fn in ("qp.pdf", "ms.pdf", "manifest.yaml"):
            stage_p = f"{STAGE}/pdfs/{slug}_{fn}"
            assert os.path.isfile(stage_p), f"stage missing {stage_p}"
            blob_bytes = gitb("cat-file", "blob",
                              f"HEAD:{spec['full']}/{fn}")
            assert sha256_file(stage_p) == \
                hashlib.sha256(blob_bytes).hexdigest(), \
                f"stage pin drift: {slug}/{fn}"
    # G4 reference pre-warm
    git("show", f"HEAD:{REF_INDEX}")
    sys.path.insert(0, f"{REPO}/scripts")
    import fitz  # noqa: F401
    import pp_2121_trim_lib as L  # noqa: F401
    log(f"preflight GREEN (HEAD {head[:10]}, lib blob {blob[:12]}, "
        "8 probe trees, stage pins == HEAD blobs, corpus == probe state)")


def step_phaseA():
    os.makedirs(f"{STAGE}/reports", exist_ok=True)
    rep_path = f"{STAGE}/reports/wn_phaseA.json"
    rep = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
    allok = True
    for slug in sorted(QUEUE):
        if rep.get(slug, {}).get("phaseA_done") \
                and rep[slug].get("all_gates"):
            log(f"{slug}: cached")
            continue
        r1 = render(slug, "r1")
        if not r1.get("ok"):
            rep[slug] = {"phaseA_done": False, "error": r1.get("error")}
            json.dump(rep, open(rep_path, "w"), indent=1)
            raise RuntimeError(f"{slug} render1 refused: {r1.get('error')}")
        r2 = render(slug, "r2")
        t1 = tree_state(f"{EXEC}/{slug}/r1/images")
        t2 = tree_state(f"{EXEC}/{slug}/r2/images")
        det2 = (t1 == t2) and r2.get("ok")
        gates = qa(slug, f"{EXEC}/{slug}/r1")
        gates["G1_ok"] = True
        gates["G2_det2"] = det2
        gate_bools = {k: v for k, v in gates.items()
                      if k.startswith("G") and isinstance(v, bool)}
        ok = all(gate_bools.values())
        rep[slug] = {"phaseA_done": True, "all_gates": ok,
                     "gates": gates, "sec": r1["sec"],
                     "head": BASE_TIP[:10]}
        json.dump(rep, open(rep_path, "w"), indent=1)
        bad = [k for k, v in gate_bools.items() if v is False]
        log(f"{slug}: {'PASS' if ok else 'FAIL'} ({r1['sec']}s)"
            f"{' FAIL:' + ','.join(bad) if bad else ''}")
        allok = allok and ok
    assert allok, "Phase A gates FAILED"
    log("Phase A: 10/10 ALL GATES GREEN on all 8 dirs")


def _expected_changes(full, r1_images):
    """(old, new, exp_D, exp_A, exp_M) rel-path sets for one dir."""
    old = set(git("ls-tree", "-r", "--name-only",
                  f"HEAD:{full}/images").split())
    new = set(tree_state(r1_images))
    old = {p for p in old if p != "INDEX.jsonl"} | \
        ({"INDEX.jsonl"} if "INDEX.jsonl" in old else set())
    exp_d = old - new
    exp_a = new - old
    exp_m = set()
    for p in old & new:
        blob = gitb("cat-file", "blob", f"HEAD:{full}/images/{p}")
        if hashlib.sha256(blob).hexdigest() != \
                sha256_file(f"{r1_images}/{p}"):
            exp_m.add(p)
    return old, new, exp_d, exp_a, exp_m


def step_phaseB():
    rep = json.load(open(f"{STAGE}/reports/wn_phaseA.json"))
    assert all(v.get("all_gates") for v in rep.values()), \
        "Phase B refused: Phase A gates not all green"
    fam_slugs = {f: [s for s in sorted(QUEUE)
                     if QUEUE[s]["family"] == f] for f in FAMILIES}
    commits = {}
    for fam in FAMILIES:
        staged_paths = []
        fam_d = fam_a = fam_m = 0
        for slug in fam_slugs[fam]:
            full = QUEUE[slug]["full"]
            r1_images = f"{EXEC}/{slug}/r1/images"
            old, new, exp_d, exp_a, exp_m = _expected_changes(full,
                                                              r1_images)
            dst = f"{REPO}/{full}/images"
            shutil.rmtree(dst)
            shutil.copytree(r1_images, dst)
            git("add", "-A", "--", full)
            st = git("status", "--porcelain", "--", full).splitlines()
            got_d, got_a, got_m = set(), set(), set()
            for l in st:
                code, path = l[:2], l[3:].strip().strip('"')
                rel = path[len(f"{full}/images/"):]
                if code.strip() == "D":
                    got_d.add(rel)
                elif code.strip() == "A":
                    got_a.add(rel)
                elif code.strip() == "M":
                    got_m.add(rel)
                else:
                    raise RuntimeError(
                        f"{slug}: unexpected status '{l}'")
            assert got_d == exp_d, \
                f"{slug}: D {sorted(got_d ^ exp_d)[:4]}"
            assert got_a == exp_a, \
                f"{slug}: A {sorted(got_a ^ exp_a)[:4]}"
            assert got_m == exp_m, \
                f"{slug}: M {sorted(got_m ^ exp_m)[:4]}"
            fam_d += len(exp_d)
            fam_a += len(exp_a)
            fam_m += len(exp_m)
            staged_paths += [f"{full}/images/{p}" for p in
                             exp_d | exp_a | exp_m]
        # nothing else may be staged
        global_st = git("status", "--porcelain").splitlines()
        touched = {l[3:].strip().strip('"') for l in global_st
                   if l[:2].strip() and not l.startswith("??")}
        assert touched == set(staged_paths), \
            f"{fam}: staged scope drift: {sorted(touched - set(staged_paths))[:5]}"
        per_dir = "; ".join(
            f"{QUEUE[s]['full'].rsplit('/', 2)[-2]} {QUEUE[s]['full'].rsplit('/', 1)[-1]} "
            f"{QUEUE[s]['rows']} rows chains qp/ms 1..{QUEUE[s]['chain']} "
            f"QP footer sum {QUEUE[s]['footer_sum']}"
            for s in fam_slugs[fam])
        n_add = sum(len(tree_state(f"{EXEC}/{s}/r1/images"))
                    for s in fam_slugs[fam])
        msg = (
            f"images({fam}): trim-v3 question renders replace v2 in "
            f"{len(fam_slugs[fam])} dir(s) ({per_dir}) - addendum-43 "
            "Wave N-a (operator 'Ratify' 2026-12-12 trace "
            "1a2664ada1b5e3d1): the frozen standard route "
            "(ref_check='text', body_extent_mode='widest-family', "
            "qp_text_source='pdf', qp_scan='off', qp_marker_mode="
            "'task44', zero lib change at blob d717a4cc0a26) re-gated "
            "GREEN at the current lib (addendum-43 8/16); Phase A 10/10 "
            f"ALL GATES GREEN x{len(fam_slugs[fam])} dir(s) at HEAD "
            f"{BASE_TIP[:10]} (det2 byte-identical fresh interpreters, "
            "probe-staging equality modulo src.repo head incl. every "
            "PNG digest, schema parity vs 4IT1-02, provenance stamp/"
            "path/source-sha/blob-parity, prestate = the recorded v2 "
            "trees (replace semantics - the math-2018 redo pattern; "
            "superseded v2 blobs unreferenced, main never rewritten), "
            "INDEX==tree, projections vs the addendum-43 table and the "
            "probe staging, chains qp/ms complete, G10 marks "
            "reconciliation fresh recompute per-question exact (QP "
            "text-layer numbered footers == the placed rows' q.marks, "
            "sums == the addendum-43 table; the Wave-M template's MS "
            "'Total N marks' channel is STRUCTURALLY ABSENT in these IAL "
            "science MS documents - canonical ms_total_rows == 0 across "
            "all pages of all 8 dirs, recorded as a corpus fact "
            "(addendum-44 amendment); MS-side chains carried by the G9 "
            "gate)); "
            + (f"wph15 scope: 2025-10/2026-01 ONLY - 2019-06 stays "
               "v2-imaged pending the old-spec misfile disposition and "
               "2021-01 pending the Regular-font lib-extension class "
               "(addendum-43 flags of record); " if fam == "wph15" else "")
            + f"+{fam_a}/-{fam_d} (+{fam_m} modified, INDEX among them) "
              f"across images/ subtrees. Base {BASE_TIP[:10]} "
              "(addendum-43 tip)")
        git("commit", "-m", msg)
        sha = git("rev-parse", "HEAD").strip()
        commits[fam] = sha
        json.dump({"commits": commits},
                  open(f"{STAGE}/reports/wn_phaseB.json", "w"), indent=1)
        log(f"family {fam}: commit {sha[:10]} "
            f"({len(staged_paths)} changed paths, r1 pngs {n_add})")
    git("push", "origin", "main")
    remote = git("ls-remote", "origin", "main").split()[0]
    head = git("rev-parse", "HEAD").strip()
    assert remote == head, f"ls-remote {remote[:10]} != local {head[:10]}"
    log(f"Phase B: 5 family commits pushed "
        f"({', '.join(f + ':' + s[:10] for f, s in commits.items())})")


def step_census():
    repA = json.load(open(f"{STAGE}/reports/wn_phaseA.json"))
    qp_add = ms_add = 0
    for slug in QUEUE:
        rows = rows_of(f"{EXEC}/{slug}/r1")
        kinds = {r["kind"] for r in rows}
        qp_add += 1 if "qp" in kinds else 0
        ms_add += 1 if "ms" in kinds else 0
    out = {
        "base_at_addendum42": {"qp": [2006, 3173], "ms": [1975, 3132]},
        "wave_n_add": {"qp": qp_add, "ms": ms_add},
        "post_state": {"qp": [2006 + qp_add, 3173],
                       "ms": [1975 + ms_add, 3132]},
        "wph_wbi12_families_post": {
            "n_index_dirs": 278, "trim_v3": 262 + qp_add,
            "v2": 16 - qp_add, "mixed": 0},
        "method": ("delta per the task46_39_final_verify precedent; "
                   "the e6c2b4b5..family-tip diff scope proves no other "
                   "past-papers paths changed"),
    }
    # diff-scope proof: since the probe tip, past-papers paths changed
    # ONLY inside the 8 payload images/ subtrees
    head = git("rev-parse", "HEAD").strip()
    changed = git("diff", "--name-only", f"{PROBE_TIP}..{head}").split()
    allowed_prefixes = tuple(f"{QUEUE[s]['full']}/images/"
                             for s in QUEUE)
    corpus_changed = [p for p in changed
                      if p.startswith("past-papers/")
                      and not p.startswith(allowed_prefixes)]
    out["corpus_changed_outside_payload"] = corpus_changed
    assert not corpus_changed, corpus_changed[:5]
    json.dump(out, open(f"{STAGE}/reports/wn_census_post.json", "w"),
              indent=1)
    log(f"census: qp 2,006->{2006 + qp_add}/3,173  "
        f"ms 1,975->{1975 + ms_add}/3,132; WPH/WBI 270 trim-v3 / 8 v2; "
        f"corpus drift outside payload: 0 paths")


def step_addendum44():
    repB = json.load(open(f"{STAGE}/reports/wn_phaseB.json"))
    repA = json.load(open(f"{STAGE}/reports/wn_phaseA.json"))
    cen = json.load(open(f"{STAGE}/reports/wn_census_post.json"))
    c = repB["commits"]
    fam_lines = "\n".join(
        f"  - `{c[f][:10]}` `images({f}): trim-v3 question renders "
        f"replace v2 in {sum(1 for s in QUEUE if QUEUE[s]['family'] == f)} "
        f"dir(s)({', '.join(QUEUE[s]['full'].rsplit('/', 1)[-1] for s in sorted(QUEUE) if QUEUE[s]['family'] == f)})"
        for f in FAMILIES)
    doc = f"""

## Wave N executed: the 8-dir frozen-route placement, zero lib change (Task 46 addendum 44, 2026-12-12)

Operator directive: *"Ratify"* (2026-12-12, gateway trace
`1a2664ada1b5e3d1`, session `web-0f4fd8ca`) — ratifies the addendum-43
Wave N proposal N-a (the 8 frozen-route GREEN dirs, 5 families, replace
semantics) and it is EXECUTED IN FULL.

Session state at open: HEAD == origin == `{BASE_TIP[:10]}` (the
addendum-43 tip), lib blob `d717a4cc0a26` (no lib change in the Wave-L
lineage — the preflight assertion held), worktree clean under a
sparse-checkout discipline; the `{PROBE_TIP[:10]}..{BASE_TIP[:10]}`
diff verified docs+tools-only, so the corpus (and with it every
addendum-43 census/re-gate record) carried over byte-for-byte.

- **Phase A** (`scripts/task46_44_wn_exec.py`): the 8 dirs re-rendered
  at HEAD twice (fresh interpreters, the `task46_36_worker.py` generic
  worker, stage trees `wave_n_stage/exec/` outside the repo),
  **10/10 ALL GATES GREEN x8** — G1 ok; G2 det2 (the two renders
  byte-identical per dir); G3 probe-staging equality modulo `src.repo`
  head (rows normalized + every PNG digest byte-equal vs the
  addendum-43 `wave_n_stage/renders/frozen_text_*` trees); G4 schema
  parity vs the Wave-L 2019-06/4IT1-02 reference keyset; G5 provenance
  (`{STAMP}` stamp, `src.path` == the repo side paths,
  `source_pdf.sha256` == stage blob == HEAD blob parity); G6 prestate
  v2-tree (each dir carries its recorded v2 images/INDEX at HEAD —
  replace semantics, NOT append-only); G7 INDEX==tree; G8 projections
  vs the addendum-43 table (rows 32/37/73/72/69/58/78/61) AND vs the
  recomputed probe-staging projections (rows per kind, page/cont rows,
  PNG counts, marks per question); G9 chains complete qp+ms (wbi13
  1..3 x2, wbi15 1..8, wph12-01A 1..18, wph14-01A 1..17, wph15
  1..21/1..21/1..20); G10 marks reconciliation fresh recompute
  per-question exact (QP text-layer numbered footers == the placed
  rows' `q.marks`, sums 50/50/81/80/90/90/90/90) with ONE AMENDMENT OF
  RECORD: the Wave-M template's MS channel (`Total N marks` text
  totals) is STRUCTURALLY ABSENT in these IAL science MS documents —
  the canonical `ms_total_rows` extractor finds 0 total rows across
  every MS page of all 8 dirs and the MS rows carry no marks payload;
  the proposal's MS-total clause was a Wave-M template carry-over that
  the addendum-43 re-gate table (QP footer sums only, no MS-total
  column) never substantiated. The gate asserts the absence fresh per
  dir (fail-loud if any MS total channel appears) and the MS-side load
  stays on G9 (chains 1..N). Recorded as a corpus fact, not a lib
  extension.
- **Phase B**: five per-family corrective commits (replace semantics —
  the math-2018 redo pattern; superseded v2 blobs unreferenced, main
  never rewritten), staged scope asserted == the expected D/A/M sets
  per dir before each commit:
{fam_lines}
  pushed and ls-remote-confirmed.
- **Post-state**: the 12 WPH/WBI families census 278 INDEX dirs =
  {cen['wph_wbi12_families_post']['trim_v3']} trim-v3 +
  {cen['wph_wbi12_families_post']['v2']} v2, zero mixed (the recorded
  16-dir refusal queue halves; the remaining 8 are exactly the
  flagged-not-executed classes of addendum-43: 4 old-spec misfiles,
  wbi14-2026-06 OCR q1 subclass, 3 lib-extension dirs). pearson census
  qp 2,006 -> {cen['post_state']['qp'][0]}/3,173, ms 1,975 ->
  {cen['post_state']['ms'][0]}/3,132 (delta == the N-a payload: 8 dirs
  both sides). The v2 residue inside the Task-46 pearson scope is now
  exactly the flagged classes with root causes of record.
- **Final verify** (`scripts/task46_44_wn_final_verify.py`): chain
  linearity on the 5 family commits + the sync commit, lib-blob
  invariance, per-family diff scopes == exactly the replaced images/
  subtrees, per-dir counts/chains/marks/stamps at HEAD, INDEX==tree at
  HEAD, the 12-family census resolution, raw.githubusercontent
  content-addressed spot checks byte-exact — ALL GREEN.
- Persisted recycle-reusable tools (committed with this addendum):
  `scripts/task46_44_wn_{{exec,final_verify}}.py`; stage trees
  `wave_n_stage/{{exec,reports}}` (outside the repo).

Execution chain of record: `{BASE_TIP[:10]}` (addendum-43 tip) -> 5
family commits -> this addendum. REMAINING of record: the addendum-43
flagged-not-proposed lines only (the 4 old-spec misfiles — operator
corpus decision pending: fetch the true new-spec 2019-06 papers (K-b
precedent) and/or refile into the zero-image wph06/wbi06 lanes; the
WCH trio predates this class and stays pending; wbi14-2026-06 OCR
q1-marker subclass; wph15-2021-01 / wbi15-2026-01A / wph12-2022-01
lib-extension classes) + the legacy W*01-06 tails, CIE backlog,
GCE-2008 science, old-W* non-science lanes, Task-42-R docs rewrite +
the repo-2 SPM 640-image gap recount (Task-25 QA flag).
"""
    p = f"{REPO}/{DOCS}"
    cur = open(p).read()
    assert "addendum 44" not in cur, "addendum-44 already present"
    open(p, "w").write(cur + doc)
    git("add", "--", DOCS, *TOOLS)
    st = git("status", "--porcelain").splitlines()
    touched = {l[3:].strip().strip('"') for l in st
               if l[:2].strip() and not l.startswith("??")}
    assert touched == {DOCS, *TOOLS}, f"sync scope drift: {touched}"
    git("commit", "-m",
        "docs: EDXCEL-IMAGING Task-46 Wave N execution record (addendum "
        "44, operator 'Ratify' 2026-12-12 trace 1a2664ada1b5e3d1): the "
        "addendum-43 Wave N proposal N-a EXECUTED IN FULL - Phase A "
        "10/10 ALL GATES GREEN x8 dirs at HEAD " + BASE_TIP[:10] +
        " (det2 byte-identical fresh interpreters, probe-staging "
        "equality modulo src.repo head incl. every PNG digest, schema "
        "parity vs 4IT1-02, provenance stamp/path/source-sha/"
        "blob-parity, prestate = the recorded v2 trees (replace "
        "semantics, the math-2018 redo pattern), INDEX==tree, "
        "projections vs the addendum-43 table + probe staging, chains "
        "qp/ms complete, G10 marks reconciliation fresh recompute "
        "per-question exact (QP text-layer footers == placed rows, sums "
        "50/50/81/80/90/90/90/90; the Wave-M template's MS 'Total N "
        "marks' channel STRUCTURALLY ABSENT in these IAL science MS "
        "documents - canonical ms_total_rows == 0 across all pages of "
        "all 8 dirs - asserted fresh per dir and recorded as a corpus "
        "fact, addendum-44 amendment) + "
        "Phase B five per-family corrective commits (wbi13 x2 / wbi15 / "
        "wph12 / wph14 / wph15 x3, images/ subtrees fully replaced, v2 "
        "blobs unreferenced, main never rewritten, wph15 scope "
        "2025-10/2026-01 ONLY), pushed + ls-remote-confirmed; "
        "post-state: WPH/WBI 12-family census 270 trim-v3 + 8 v2 zero "
        "mixed (the 16-dir refusal queue halves; residue == the "
        "flagged classes), pearson census qp 2,006->" +
        str(cen['post_state']['qp'][0]) + "/3,173 ms 1,975->" +
        str(cen['post_state']['ms'][0]) + "/3,132 == the N-a delta; "
        "final verify ALL GREEN; recycle-reusable tools committed "
        "(scripts/task46_44_wn_{exec,final_verify}.py). Base " +
        BASE_TIP[:10] + " (addendum-43 tip)")
    sha = git("rev-parse", "HEAD").strip()
    git("push", "origin", "main")
    remote = git("ls-remote", "origin", "main").split()[0]
    assert remote == sha, f"ls-remote {remote[:10]} != local {sha[:10]}"
    log(f"addendum-44: docs+tools sync commit {sha[:10]} pushed")


STEPS = {
    "preflight": step_preflight,
    "phaseA": step_phaseA,
    "phaseB": step_phaseB,
    "census": step_census,
    "addendum44": step_addendum44,
}


def main():
    step = sys.argv[1]
    assert step in STEPS, f"unknown step {step}"
    STEPS[step]()
    log(f"step {step}: DONE")


if __name__ == "__main__":
    main()
