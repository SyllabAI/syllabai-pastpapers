#!/usr/bin/env python3
"""task46_39_run.py — Task-46 Wave L execution driver (addendum-39 proposal
ratified, operator 'Ratify' 2026-12-04 trace 1a24092708dce07d).

Steps (resume-safe, each idempotent given its stage records):
  preflight   HEAD==origin==be315a53, lib blob 27c403c941cf == the b016e603
              amendment blob, probe report 13 green entries + probe trees,
              queue 15/15, sparse patterns armed for the 13 dirs
  lib_a       build patched lib A (taskheader) -> repo worktree -> commit
              (ONLY the lib file) + push; record pin lib_a
  battery_a   pre-commit inertness battery vs lib_a (B1 x3 / B2 x12 +
              verbatim / B3 x3) — ALL GREEN required
  phaseA_a    L-a Phase A: 10 dirs det2 x2 + 10-gate QA at HEAD==lib_a
  phaseB_a    L-a Phase B: family 4it1 render3 + adds-only commit + push
  lib_b       build patched lib B (msocr, on the post-A blob) -> commit
              (ONLY the lib file) + push; record pin lib_b
  battery_b   battery vs lib_b — ALL GREEN required
  phaseA_b    L-b Phase A: 1 dir (4WM2H-01) at HEAD==lib_b
  phaseB_b    L-b Phase B: family 4wm2h commit + push
  phaseA_c    L-c Phase A: 2 dirs (4CP0-2B/2C, ratified route, no lib
              change; lib blob @HEAD == lib_b blob asserted)
  phaseB_c    L-c Phase B: family 4cp0 commit + push
  addendum40  docs addendum 40 append-only + the task46_39 tools committed
              + push
  verify      final verify ALL GREEN on the pushed state

Usage: task46_39_run.py <step>
"""
import json
import os
import subprocess
import sys
import time

ROOT = "/home/z/my-project"
REPO = f"{ROOT}/syllabai-pastpapers"
LIB = "scripts/pp_2121_trim_lib.py"
PINS_PATH = f"{ROOT}/waveL_stage/l_render/pins.json"

LIB_A_MSG = (
    "lib: qp_markers mode 'taskheader' + render_ms taskheader "
    "total-row-driven MS block plan behind the mode gates (Task-46 Wave L "
    "L-a, addendum-39 proposal ratified, operator 'Ratify' 2026-12-04 "
    "trace 1a24092708dce07d) - the 4IT1-02 task-structured practical "
    "class (addendum-36 K2, chain-empty x10): QP word-paired bold "
    "Task+code headers (first-occurrence doc-order chain, collector "
    "reset per render) + MS blocks identified by their Total-for-Task "
    "rows (ground truth that survives the 2021-11 official-MS mislabeled "
    "A2 header, the 2023-06 B3a+B3b split, the 2019-06 'Total mark(s) "
    "for' variants and the 2024-06 QP header-skip class) served via a "
    "render_ms wrapper with expected_runs=None - the QP-derived cap "
    "would filter the 2024-06 7th MS block; single-mode behavior "
    "bit-for-bit unchanged (default task44 paths untouched); pre-commit "
    "inertness battery ALL GREEN (gold A/B x3 whole-tree byte-identical "
    "2020-06/4MA1-1H + 2023-06/4CP0-02A, shipped A/B x12 across the "
    "trim-v3 stamp classes + STRICT shipped-verbatim on the current-lib "
    "stamps, task44 refusal classes error-identical x3)")

LIB_B_MSG = (
    "lib: render_ms 'msocr' synthetic-label mode behind the mode gates "
    "(Task-46 Wave L L-b, addendum-39 proposal ratified, operator "
    "'Ratify' 2026-12-04 trace 1a24092708dce07d) - the 2025-06/4WM2H-01 "
    "q19 label-cell-empty defect (addendum-38 investigation + "
    "addendum-39 forensics correction: the label CELL IS EMPTY in the "
    "official export's text layer, no images on p19): the ascending "
    "missing labels are injected via attach_ocr_text at the label-column "
    "position (modal offset vs the page's own Question anchor, first "
    "content row below the header) and exist in the word map only, never "
    "as ink - the frozen markers/borders/block machinery runs unchanged "
    "on the merged word map; default paths bit-for-bit unchanged; "
    "pre-commit inertness battery ALL GREEN (gold A/B x3 tree "
    "byte-identical, shipped A/B x12 + STRICT shipped-verbatim, refusal "
    "classes error-identical x3)")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def git(*args, **kw):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                       text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:400]}")
    return r.stdout


def load_pins():
    if os.path.exists(PINS_PATH):
        return json.load(open(PINS_PATH))
    return {}


def save_pins(pins):
    os.makedirs(os.path.dirname(PINS_PATH), exist_ok=True)
    json.dump(pins, open(PINS_PATH, "w"), indent=1)


def step_preflight():
    head = git("rev-parse", "HEAD").strip()
    remote = git("ls-remote", "origin", "main").split()[0]
    assert head == remote, f"HEAD {head[:10]} != origin {remote[:10]}"
    assert head.startswith("be315a53"), \
        f"HEAD {head[:10]} != the addendum-39 tip be315a53"
    blob = git("rev-parse", f"HEAD:{LIB}").strip()
    assert blob == "27c403c941cf29009dea6df8c30ac6720a42b3c1", blob
    st = subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
    assert not st, f"worktree dirty: {st[:300]}"
    # probe report: the 13 green candidate entries
    probe = json.load(open(f"{ROOT}/waveL_stage/l_probe/report.json"))
    want = ([f"{s}/4IT1-02::k2_taskheader" for s in
             ("2019-06", "2020-06", "2021-06", "2021-11", "2022-06",
              "2023-06", "2023-11", "2024-06", "2025-06", "2025-11")]
            + ["2025-06/4WM2H-01::k10_msocr",
               "2023-06/4CP0-2B::ratified", "2023-06/4CP0-2C::ratified"])
    for k in want:
        assert probe.get(k, {}).get("ok"), f"probe entry not green: {k}"
    # probe render trees exist
    queue = json.load(open(f"{ROOT}/waveL_stage/queue_l.json"))
    assert len(queue) == 15
    kcls_map = {"k2_taskheader": "K2", "k10_msocr": "K10", "ratified": "K11b"}
    for k in want:
        d, route = k.split("::")
        p = (f"{ROOT}/waveL_stage/l_probe/render/"
             f"{kcls_map[route]}_{d.replace('/', '_')}/{route}/images")
        assert os.path.isfile(f"{p}/INDEX.jsonl"), f"probe tree missing: {p}"
    # sparse patterns armed for the 13 Wave L dirs
    sp = open(f"{REPO}/.git/info/sparse-checkout").read()
    for s in ("4cp0/past-papers/2023-06/4CP0-2B",
              "4cp0/past-papers/2023-06/4CP0-2C",
              "4hb0/past-papers/2012-06",
              "4it1/past-papers/2019-06", "4it1/past-papers/2025-11",
              "4xmaf-4xmah/past-papers/2025-06"):
        assert s in sp, f"sparse pattern missing: {s}"
    log(f"preflight GREEN (HEAD {head[:10]}, lib blob {blob[:12]}, "
        f"13 probe entries green, trees + sparse + queue verified)")


def step_lib(mode, msg):
    """Build the patched lib, place it in the repo worktree, commit ONLY
    the lib file, push."""
    out = subprocess.run([sys.executable,
                          f"{ROOT}/scripts/task46_39_lib_patch.py", mode],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout[-500:] + out.stderr[-500:]
    log(out.stdout.strip().replace("\n", " | "))
    stage_lib = f"{ROOT}/waveL_stage/lib_{mode.lower()}/scripts/pp_2121_trim_lib.py"
    patched = open(stage_lib).read()
    cur = git("show", f"HEAD:{LIB}")
    assert patched != cur, "patched lib == HEAD lib (nothing to commit)"
    with open(f"{REPO}/{LIB}", "w") as f:
        f.write(patched)
    git("add", "--", LIB)
    staged = git("diff", "--cached", "--name-only").split()
    assert staged == [LIB], f"staged set != lib file: {staged}"
    st = subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                        capture_output=True, text=True).stdout.splitlines()
    other = [l for l in st if not l.endswith(LIB)]
    assert not other, f"worktree dirty outside the lib: {other[:5]}"
    git("commit", "-m", msg)
    sha = git("rev-parse", "HEAD").strip()
    git("push", "origin", "main")
    remote = git("ls-remote", "origin", "main").split()[0]
    assert remote == sha, f"ls-remote {remote[:10]} != local {sha[:10]}"
    pins = load_pins()
    pins["lib_a" if mode == "A" else "lib_b"] = sha
    save_pins(pins)
    log(f"lib commit {mode}: {sha[:10]} committed + pushed + pin recorded")


def step_battery(variant):
    out = subprocess.run([sys.executable, f"{ROOT}/scripts/task46_39_battery.py",
                          "all", variant,
                          f"{ROOT}/waveL_stage/lib_{variant[-1]}/scripts"],
                         capture_output=True, text=True)
    tail = "\n".join(out.stdout.strip().splitlines()[-8:])
    log(f"battery [{variant}] rc={out.returncode}\n{tail}")
    assert out.returncode == 0, out.stdout[-2000:] + out.stderr[-800:]


def step_phaseA(lane):
    out = subprocess.run([sys.executable,
                          f"{ROOT}/scripts/task46_39_waveL_exec.py", lane],
                         capture_output=True, text=True)
    log(f"phaseA [{lane}] rc={out.returncode}\n" +
        "\n".join(out.stdout.strip().splitlines()[-14:]))
    assert out.returncode == 0, out.stdout[-2500:] + out.stderr[-800:]


def step_phaseB(family):
    out = subprocess.run([sys.executable,
                          f"{ROOT}/scripts/task46_39_waveL_phaseB.py", family],
                         capture_output=True, text=True)
    log(f"phaseB [{family}] rc={out.returncode}\n" +
        "\n".join(out.stdout.strip().splitlines()[-16:]))
    assert out.returncode == 0, out.stdout[-2500:] + out.stderr[-800:]


STEPS = {
    "preflight": lambda: step_preflight(),
    "lib_a": lambda: step_lib("A", LIB_A_MSG),
    "battery_a": lambda: step_battery("l_a"),
    "phaseA_a": lambda: step_phaseA("l_a"),
    "phaseB_a": lambda: step_phaseB("4it1"),
    "lib_b": lambda: step_lib("B", LIB_B_MSG),
    "battery_b": lambda: step_battery("l_b"),
    "phaseA_b": lambda: step_phaseA("l_b"),
    "phaseB_b": lambda: step_phaseB("4wm2h"),
    "phaseA_c": lambda: step_phaseA("l_c"),
    "phaseB_c": lambda: step_phaseB("4cp0"),
    "addendum40": lambda: subprocess.run(
        [sys.executable, f"{ROOT}/scripts/task46_39_addendum40.py"],
        check=True).returncode,
    "verify": lambda: subprocess.run(
        [sys.executable, f"{ROOT}/scripts/task46_39_final_verify.py"],
        check=True).returncode,
}


def main():
    step = sys.argv[1]
    assert step in STEPS, f"unknown step {step}"
    STEPS[step]()
    log(f"step {step}: DONE")


if __name__ == "__main__":
    main()
