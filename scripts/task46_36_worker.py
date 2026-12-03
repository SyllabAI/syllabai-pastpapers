#!/usr/bin/env python3
"""task46_36_worker.py — Task-46 Wave K execution-phase render worker
(fresh interpreter per render; the LIB VARIANT is chosen by lib_dir: the
frozen repo scripts/ vs the patched stage waveJ_stage/lib_k/scripts/).
Zero repo mutation: output to a stage out_dir outside the repo.

Invoked as: task46_36_worker.py <args.json> <result.json>
"""
import hashlib
import json
import os
import sys


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def summarize(out_dir, sides):
    idx_path = f"{out_dir}/images/INDEX.jsonl"
    n_pngs = 0
    for root, _dirs, files in os.walk(f"{out_dir}/images"):
        n_pngs += sum(1 for f in files if f.endswith(".png"))
    rows = []
    with open(idx_path) as f:
        for line in f:
            rows.append(json.loads(line))
    per_kind, marks, cont_rows, page_rows = {}, {}, 0, 0
    for r in rows:
        k = r["kind"]
        per_kind[k] = per_kind.get(k, 0) + 1
        rk = r["render"]["render_kind"]
        if rk == "page":
            page_rows += 1
        elif rk == "cont":
            cont_rows += 1
        for qe in r["render"]["questions"]:
            q = qe["q"]
            if qe.get("marks") is not None and q not in marks.get(k, {}):
                marks.setdefault(k, {})[q] = qe["marks"]
    chain = {}
    for k in per_kind:
        qs = sorted({qe["q"] for r in rows if r["kind"] == k
                     for qe in r["render"]["questions"] if not qe["cont"]})
        chain[k] = {"min": qs[0] if qs else None, "max": qs[-1] if qs else None,
                    "n": len(qs)}
    return {
        "rows": len(rows),
        "rows_per_kind": per_kind,
        "pngs": n_pngs,
        "page_rows": page_rows,
        "cont_rows": cont_rows,
        "chain": chain,
        "marks_sum": {k: sum(v.values()) for k, v in marks.items()},
        "marks_per_q": {k: {str(q): v for q, v in sorted(v.items())}
                        for k, v in marks.items()},
        "index_sha256": sha256_file(idx_path),
    }


def main():
    args = json.load(open(sys.argv[1]))
    res = {"ok": False, "error": None, "error_type": None, "summary": None}
    try:
        lib_dir = os.path.abspath(args["lib_dir"])
        assert os.path.isfile(f"{lib_dir}/pp_2121_trim_lib.py"), \
            f"lib_dir lacks pp_2121_trim_lib.py: {lib_dir}"
        sys.path.insert(0, lib_dir)
        import pp_2121_trim_lib as lib  # noqa: E402
        assert os.path.abspath(lib.__file__).startswith(lib_dir), \
            f"imported stale lib copy: {lib.__file__}"
        import yaml  # noqa: E402
        manifest = yaml.safe_load(open(args["manifest"]))
        sides = tuple(args["sides"])
        rows = lib.render_session(
            qp_path=args.get("qp"), ms_path=args.get("ms"),
            manifest=manifest, session=args["session"],
            paper_code=args["paper_code"], repo_dir=args["repo_dir"],
            head_sha=args["head_sha"], out_dir=args["out"], sides=sides,
            ref_check=args.get("ref_check", "text"),
            body_extent_mode=args.get("body_extent_mode", "widest-family"),
            ms_marker_mode=args.get("ms_marker_mode", "task44"),
            qp_text_source=args.get("qp_text_source", "pdf"),
            qp_scan=args.get("qp_scan", "off"),
            qp_marker_mode=args.get("qp_marker_mode", "task44"))
        res["ok"] = True
        res["summary"] = summarize(args["out"], sides)
        res["n_rows"] = len(rows)
    except lib.TrimError as e:  # noqa: F821
        res["error"] = str(e)
        res["error_type"] = "TrimError"
    except Exception as e:  # noqa: BLE001
        res["error"] = f"{type(e).__name__}: {e}"
        res["error_type"] = type(e).__name__
    json.dump(res, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
