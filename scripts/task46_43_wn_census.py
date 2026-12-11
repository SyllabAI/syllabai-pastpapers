#!/usr/bin/env python3
"""task46_43_wn_census.py — Wave N probe, step 1: row-level format census
of the 12 WPH/WBI11-16 families against origin/main (read-only).

Resolves the conflict between:
  - the 2026-10-31 redo record ("262 dirs placed, 16 gate-refused left
    v2-imaged", base 2f97e4621a -> tip 38824fed5) and
  - the addendum-31 stamp census ("250 dirs still on the v2-wave stamp
    @2f97e4621a, never redone to trim-v3").

Classification per INDEX row (format forensic, not stamp-based):
  v2      : render.render_kind == "question" (240 dpi number-strip)
  trim-v3 : render_kind in {"page", "question-crop"} (150 dpi slices)
  other   : no render key (placement-original CDN rows)
Report: per-family per-dir format bucket, stamps, row counts, PDF
inventory (qp.pdf / ms.pdf at dir level), dirs with PDFs but no INDEX.
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict

REPO = "/home/z/my-project/syllabai-pastpapers"
PREFIX = "past-papers/pearson-edexcel/international-a-level"
FAMS = [("physics", f"wph{i}") for i in range(11, 17)] + \
       [("biology", f"wbi{i}") for i in range(11, 17)]
REF = "origin/main"


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args[:2]}: {r.stderr[:300]}")
    return r.stdout


def classify_row(r):
    rk = (r.get("render") or {}).get("render_kind")
    if r.get("render") is None:
        return "cdn"
    if rk == "question":
        return "v2"
    if rk in ("page", "question-crop"):
        return "trimv3"
    return f"other:{rk}"


def fam_of(dirp):
    for part in dirp.split("/"):
        if part.startswith(("wph", "wbi")) and len(part) == 5:
            return part
    raise ValueError(f"no family in {dirp}")


def main():
    fam_dirs = defaultdict(set)   # family -> set of dir paths
    index_paths = []
    pdf_paths = set()
    for subj, fam in FAMS:
        out = git("ls-tree", "-r", "--name-only", REF,
                  f"{PREFIX}/{subj}/{fam}/")
        for line in out.splitlines():
            p = line.strip()
            if not p:
                continue
            if p.endswith("INDEX.jsonl"):
                index_paths.append(p)
                fam_dirs[fam].add(p.rsplit("/images/", 1)[0])
            elif p.endswith(".pdf"):
                pdf_paths.add(p)
    report = {"ref": REF, "n_index": len(index_paths), "families": {}}
    fmt_counter = Counter()
    stamp_counter = Counter()
    v2_dirs, tv3_dirs, mixed_dirs = [], [], []
    for fam_ in fam_dirs:
        report["families"][fam_] = {"dirs": len(fam_dirs[fam_])}
    for ip in sorted(index_paths):
        dirp = ip.rsplit("/images/", 1)[0]
        fam = fam_of(dirp)
        txt = git("show", f"{REF}:{ip}")
        fmts, stamps, nrows, kinds = Counter(), Counter(), 0, Counter()
        for line in txt.splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            nrows += 1
            fmts[classify_row(r)] += 1
            kinds[r.get("kind")] += 1
            stamps[(r.get("src") or {}).get("repo")] += 1
        fmt_counter.update(fmts)
        stamp_counter.update(dict.fromkeys(stamps, 0) or {})
        for s in stamps:
            stamp_counter[s] += 1
        fmt_set = set(fmts)
        entry = {"dir": dirp, "rows": nrows, "fmt": dict(fmts),
                 "kinds": dict(kinds), "stamps": dict(stamps)}
        if fmt_set == {"trimv3"}:
            tv3_dirs.append(entry)
        elif fmt_set <= {"v2", "cdn"} and "v2" in fmt_set:
            v2_dirs.append(entry)
        elif "trimv3" in fmt_set and ("v2" in fmt_set or "cdn" in fmt_set):
            mixed_dirs.append(entry)
        else:
            v2_dirs.append(entry)  # cdn-only etc.
        report["families"][fam].setdefault("fmt", Counter())
        # accumulate per family
    # per-family aggregates
    for fam_ in fam_dirs:
        sub = [e for e in tv3_dirs + v2_dirs + mixed_dirs
               if fam_of(e["dir"]) == fam_]
        report["families"][fam_] = {
            "dirs": len(fam_dirs[fam_]),
            "trimv3_dirs": sum(1 for e in sub if set(e["fmt"]) == {"trimv3"}),
            "v2_dirs": sum(1 for e in sub if "v2" in e["fmt"]
                           and "trimv3" not in e["fmt"]),
            "mixed_dirs": sum(1 for e in sub if "trimv3" in e["fmt"]
                              and "v2" in e["fmt"]),
            "rows": sum(e["rows"] for e in sub),
        }
    # dirs with PDFs but no INDEX
    pdf_dirs = defaultdict(set)
    for p in pdf_paths:
        d = p.rsplit("/", 1)[0]
        try:
            pdf_dirs[fam_of(d)].add(d)
        except ValueError:
            continue
    ghost = {}
    for fam_ in fam_dirs:
        g = sorted(pdf_dirs[fam_] - fam_dirs[fam_])
        if g:
            ghost[fam_] = g
    # side-level pdf presence for the v2/mixed dirs
    for e in v2_dirs + mixed_dirs:
        d = e["dir"]
        e["has_qp_pdf"] = f"{d}/qp.pdf" in pdf_paths
        e["has_ms_pdf"] = f"{d}/ms.pdf" in pdf_paths
    report["row_formats"] = dict(fmt_counter)
    report["dir_stamps"] = dict(stamp_counter)
    report["n_trimv3_dirs"] = len(tv3_dirs)
    report["n_v2_dirs"] = len(v2_dirs)
    report["n_mixed_dirs"] = len(mixed_dirs)
    report["v2_dirs"] = [e["dir"] for e in v2_dirs]
    report["mixed_dirs"] = [e["dir"] for e in mixed_dirs]
    report["v2_dir_details"] = v2_dirs
    report["pdf_no_index"] = ghost
    out = "/home/z/my-project/wave_n_stage/wn_census.json"
    import os
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(report, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("v2_dir_details",)}, indent=1))
    print(f"\nreport -> {out}")


if __name__ == "__main__":
    sys.exit(main())
