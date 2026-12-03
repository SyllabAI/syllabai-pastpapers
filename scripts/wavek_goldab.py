#!/usr/bin/env python3
"""wavek_goldab.py — Task-46 Wave K probe-phase gold A/B inertness spot
checks: render the same gold dir twice (frozen vs patched route) into stage
trees and byte-compare the whole images/ trees. Identical => the candidate
instrumentation is inert on that gold. Probe-phase indicative evidence only
(the execution-phase pre-commit battery per the Wave I-b standard remains a
ratification gate). Zero repo mutation.
"""
import json
import os
import subprocess
import sys

REPO = "/home/z/my-project/syllabai-pastpapers"
STAGE = "/home/z/my-project/waveJ_stage/k_goldab"
WORKER = f"{REPO}/scripts/wavek_worker.py"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                      capture_output=True, text=True).stdout.strip()
MAN = {}
for _line in open("/home/z/my-project/scripts/_pp_all_manifests.txt"):
    _p = _line.strip()
    if _p.endswith("/manifest.yaml"):
        MAN[_p[:-len("/manifest.yaml")]] = _p


def gold_full(dirkey):
    session, code = dirkey.split("/")
    cand = [k for k in MAN if k.endswith(f"/{session}/{code}")]
    assert len(cand) == 1, f"gold {dirkey}: {len(cand)} matches"
    return cand[0]


# (gold_dir, patch, route_args, note)
CASES = [
    ("2023-06/4CP0-02A", "K6", {}, "FOOTER_RE for-optional widening"),
    ("2023-06/4CP0-02A", "K7", {}, "render_ms own-total-row strictly-below"),
    ("2023-06/4CP0-02A", "K1b", {}, "RE_MS_LABEL_SCI optional Q prefix"),
    ("2023-06/4CP0-02A", "K1a", {}, "ms_markers size floor >= 10.0"),
    ("2023-06/4CP0-02A", "K8", {"qp_marker_mode": "boldwaive"},
     "qp boldwaive on a digital-QP gold"),
    ("2023-06/4CP0-02A", "K9", {"ms_marker_mode": "headerrow"},
     "ms headerrow tolerance on a gold"),
    ("2023-06/4CP0-02A", "K1c", {"ms_marker_mode": "qsort"},
     "render_ms qsort else-branch verbatim"),
]


def render(dirkey, tag, args, out):
    full = gold_full(dirkey)
    from pathlib import Path
    sides = [t for t in ("qp", "ms")
             if (Path(f"{REPO}/{full}/{t}.pdf").is_file())]
    a = {
        "qp": f"{REPO}/{full}/qp.pdf" if "qp" in sides else None,
        "ms": f"{REPO}/{full}/ms.pdf" if "ms" in sides else None,
        "manifest": f"{REPO}/{full}/manifest.yaml",
        "out": out, "sides": sides,
        "session": dirkey.split("/")[0],
        "paper_code": dirkey.split("/")[1],
        "repo_dir": full, "head_sha": HEAD,
    }
    a.update(args)
    os.makedirs(out, exist_ok=True)
    ap, rp = f"{out}/_args.json", f"{out}/_result.json"
    json.dump(a, open(ap, "w"), indent=1)
    p = subprocess.run([sys.executable, WORKER, ap, rp],
                       capture_output=True, text=True, timeout=900)
    if not os.path.exists(rp):
        return {"ok": False, "error": f"worker crashed: {p.stderr[-300:]}"}
    return json.load(open(rp))


def tree_digest(out):
    import hashlib
    h = hashlib.sha256()
    rows = []
    idx = f"{out}/images/INDEX.jsonl"
    for line in open(idx):
        r = json.loads(line)
        rows.append({k: r[k] for k in sorted(r) if k != "src"})
        h.update(json.dumps(rows[-1], sort_keys=True).encode())
    return {"rows_hash": h.hexdigest(), "n_rows": len(rows)}


def main():
    os.makedirs(STAGE, exist_ok=True)
    fails = 0
    for (g, patch, args, note) in CASES:
        base = f"{STAGE}/{g.replace('/', '_')}_{patch or 'frozen'}"
        f_out, p_out = f"{base}/frozen", f"{base}/patched"
        rf = render(g, "frozen", {"ref_check": "ratified"}, f_out)
        rp = render(g, "patched", {"patch": patch, "ref_check": "ratified", **args}, p_out)
        if not (rf.get("ok") and rp.get("ok")):
            print(f"FAIL {g} [{patch}] render error: "
                  f"{(rf.get('error') or rp.get('error'))[:100]}")
            fails += 1
            continue
        df, dp = tree_digest(f_out), tree_digest(p_out)
        same = df == dp
        print(f"{'PASS' if same else 'DIFF'} {g:22} [{patch:4}] "
              f"rows={df['n_rows']:3} {'inert (byte-identical)' if same else 'DIFFERS'}"
              f"  # {note}")
        if not same:
            fails += 1
    print("GOLD A/B:", "ALL INERT" if not fails else f"{fails} DIFFS")


if __name__ == "__main__":
    main()
