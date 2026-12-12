# Edexcel imaging pipeline — format of record: **trim v3** (updated 2026-10-31)

Operator directive (2026-10-31): *"Save the pipeline in the syllabai-pastpapers
repo this time."* — the trim stage is committed as a repo artifact so it can
never again be lost with a recycled session workspace.

> **SUPERSESSION NOTICE.** The v2 format documented in the historical sections
> below is **no longer the format of record**. Forensic review of the trim-v3
> gold images (4MA1 sessions 2020-01/2020-06/2020-11/2021-01/2021-06/2021-11/
> 2023-11, produced by the lost original `pp_2121_trim_lib.py` and operator-
> ratified on 2026-10-28) showed v2 deviated from the ratified format on six
> points: v2 kept the `(Total for Question N ...)` footers (v3 excludes them),
> rendered at 240 dpi (v3: 150 dpi), emitted no page rows (v3 keeps QP cover +
> formula sheet and MS front matter as full-page rows), white-outed the MS
> Q-number cell at char level (v3 keeps the cell — masking it broke the table
> border), padded 8px (v3: ink bbox + 10px), and used a different INDEX schema
> (`render_kind:"question"` + `bbox_pt/masks_pt` vs v3
> `render_kind:"question-crop"` + `questions[{q, cont, trim, bbox, marks}]`).
> The original trim library was lost; it has been **rebuilt from the operator-
> ratified rule set** and validated pixel-level against the gold corpus
> (acceptance below). All past and future imaging waves now use trim v3.

## The trim-v3 crop stage (11 rules, gold-verified)

1. **Slice unit = whole question** (`qp_qNN_pMM.png`); `(a)/(b)/(i)` part
   markers stay inside the crop; `(1)/(2)` marks labels on answer lines stay.
2. **Question numbers never appear in QP crops** — the number word rect is
   white-out; the masked gutter column then naturally drops out of the ink bbox.
3. **`(Total for Question N is X marks)` footers are excluded** — and used as
   region ends, so the shared rough-working banner after each footer belongs to
   no slice.
4. **Page furniture is excluded by geometry, not white-out**: PMT watermark,
   DO-NOT-WRITE strips, page numbers, Turn over, barcode and the grey page
   frame fall outside the content sweep + body x-clip; the frame stroke
   legitimately appears only where a region reaches it.
5. **Crop = ink bbox tight + 10px white pad** (not full width; QP crops are
   ~600–1100px wide), clamped to the region.
6. **Cross-page questions continue as `_cont` slices** only where real ink
   continues; blank segments are dropped (a `BLANK PAGE` stamp page emits no
   row).
7. **Non-question pages stay as full-page rows** (`render_kind:"page"`,
   1241×1754 @150 dpi): QP cover + formula sheet (`qp_p01/p02`), MS front
   matter (`ms_p01..p04`; Q1 opens at `ms_p05`).
8. **MS crops keep the Q-number cell** (white-out would break the table
   border — deliberate reversal of v2) and snap to the mark-scheme table row
   borders; MS content pages are landscape (842×595 pt, crops up to ~1750px),
   front matter portrait — visual-space normalization for rotated pages.
9. **150 dpi** everywhere.
10. **Render source = the canonical in-repo PDF blob**, sha256-verified against
    `manifest.yaml` + a page-1 paper-reference text check; marker detection is
    a DP longest-increasing chain over candidate gutter integers (bold, size
    gate) with word-level recovery of numbers fused into text spans, so
    coordinate-axis digits cannot poison the chain; the gate requires the chain
    to be exactly `1..N`.
11. **INDEX contract**: one row per file; `render.kind` qp/ms;
    `render_kind:"page"|"question-crop"`; crop rows carry
    `questions:[{q, cont, trim:"v3", bbox:[y0,y1] (PDF points), marks}]`;
    `source_pdf` carries the canonical blob sha256 + provenance note; every row
    self-describes its tool string; INDEX file-set must equal the committed
    tree (INDEX==tree QA).

## Repo artifact

- `scripts/pp_2121_trim_lib.py` — the trim-v3 renderer (rebuilt 2026-10-31;
  lane-agnostic: unit code, season and paper variant are taken from each dir's
  `manifest.yaml`).

## Acceptance (rebuild vs the gold corpus)

Fixture: 4MA1 2020-06 1H (60 gold PNGs + INDEX on main, session re-rendered
from the canonical in-repo PDFs): **50/58 name-matched files byte-identical**;
2 within antialiasing noise (2 pixels, Δ=1 gray level); 6 differ by exactly
one blank edge row (an irrecoverable two-path snap inconsistency inside the
lost original; the rebuild uses the majority path everywhere); 0 unexplained
diffs. Both known gold defects are fixed by design: the swallowed Q20 now gets
its own `qp_q20_p22.png` (number white-out, footer excluded, `q:20` INDEX row;
the empty q19 cont segment is dropped) and the `BLANK PAGE` page emits no row.

---

# HISTORICAL — WCH11–16 imaging wave, 2026-10-30 (v2 format; SUPERSEDED by trim v3 above)

Operator direction: **"an imaging wave opened"** — releases the #2 finding of
[EDXCEL-COVERAGE-AUDIT-2026-10-30.md](EDXCEL-COVERAGE-AUDIT-2026-10-30.md). Wave scope:
the six reformed-IAL chemistry unit lanes `wch11..wch16` (the `ial-chemistry-17` course,
code YCH11). Base for the original wave: `5d3a6641`; base for the v2 redo: `be8ec7c2`.

> **CORRECTION (same day, operator directive).** The original wave commits
> `02651ec1..c51361e9` rendered **full-page PNGs plus old-style question crops that kept
> the printed question number inside the crop** — not the ratified exam-mate format.
> Root cause: `pp_laneb_render_lib` had never been upgraded to the strip-number
> specification, and the wave reused it as-is. On the operator's instruction
> **"Build v2 crop stage / Redo WCH11–16 / and drop the full-page renders entirely"**
> the whole 142-dir wave was re-rendered with a new v2 crop stage and replaced by six
> corrective commits `8891e889..f7d870be1` (main never rewritten; superseded blobs fall
> out of the trees). **Everything below supersedes the original wave description.**

## Scope (recomputed at base, unchanged by the redo)

148 paper dirs at base; 3 already imaged with exam-mate ORIGINALS during the placement
phase (wch11 2019-01, wch11 2019-06, wch12 2019-06 — CDN-named files, untouched by the
redo, verified byte-identical after it); 3 excluded (wch14/15/16 2019-06 old-spec
misfiles, ratification pending); **142 renderer-wave dirs** = the v2 redo set.

## v2 crop stage (the format of record)

`scripts/wave_wch_v2/render_v2.py` (session workspace; committed here only as doc —
the repo carries the artifacts, not the tool). Per-question sequential slices:

- **question number OUT of every crop** — QP crops start right of the printed number
  glyph (or the whole `"2:"`/`"*18"` label span); MS number-cell labels are whited out
  at char level; `"1a"`/`"4(a)"`-style row labels are grouped under their leading
  number and masked whole;
- **part markers kept** — `(a)`, `(i)`, `(iii)` survive in QP crops and MS answer cells;
- **`(Total for Question N ...)` footers kept** — and used as region ends, so the
  shared rough-working banner after each footer belongs to no slice;
- **cross-page continuation** — long questions continue as `_cont` slices, page-top
  furniture excluded via the printed frame geometry;
- **page furniture excluded** — the printed content frame's rounded-corner rules, the
  PMT watermark column (text + logo images at 567–625pt), the rotated left-margin
  "DO NOT WRITE IN THIS AREA" band, and the full-height crosshatch strips (which exist
  as raster images, not drawings) are all capped/masked out; exam-mate's own 4MA1 crops
  exclude the frame rule although it exists in the source — matched;
- **240 dpi RGB**, pixel-trimmed to content (8px pad); ~2000–2600px wide slices;
- rotated pages (2019-era MS tables, `rotation=90` with unrotated text coordinates)
  normalized via `remove_rotation()` before any coordinate work;
- **completeness gate**: accepted markers must form exactly `1..N` (no gap-swallowing);
- **no full-page renders anywhere** — `render_kind` is `question` in 100% of rows;
  PDFs remain beside the images (pages are derivable from them; the page renders were
  redundant weight).

Per-dir `images/INDEX.jsonl` rows carry sha256, bytes, width/height, `bbox_pt`
(content anchors in source-PDF points), strip/mask provenance (`strip_x0_pt`,
`number_mode`, `masks_pt`), `questions_detected`, and the canonical source-PDF
blob sha256 (manifest-verified, re-verified on fetch).

## v2 redo placement (6 corrective commits, base `be8ec7c2` → tip `f7d870be1`)

| lane | dirs | v2 slices | commit |
|---|---:|---:|---|
| wch11 | 24 | 1,536 | `8891e8898` |
| wch12 | 25 | 1,654 | `4a69c8457` |
| wch13 | 26 | 741 | `229927385` |
| wch14 | 23 | 1,589 | `b37cf257e` |
| wch15 | 22 | 1,520 | `26c695e69` |
| wch16 | 22 | 632 | `f7d870be1` |
| **total** | **142** | **8,072** | |

Pure tree surgery (`mktree --missing` + bottom-up splice + `commit-tree`, no
index/checkout); each dir's `images/` subtree fully replaced — old full-page PNGs and
old crops are no longer referenced by any tree.

## QA (all green, on pushed bytes)

- Placement gate per dir: every kind `ok`; INDEX rows == PNG fileset; every PNG
  sha256 re-hashed from disk == its INDEX row; **footer cross-check** — max
  `Total for Question N` in the QP must not exceed the max detected question
  (under-detection fails the dir; `detected > footer` is benign: Section-C papers
  print section totals instead of per-question footers).
- Format variants found and handled during the wave: `2:` colon numbers (2025+ QPs),
  `1a`/`4(a)` part-row MS labels (2026+ "A" papers), `*18` asterisk-typo markers
  (wch14 2021-10, wch15 2022–2026 papers), rotated MS pages (2019), section-total
  footers (wch14 2021-01 Section C).
- Post-placement, from the pushed tip: 7,994 image files under the six lanes;
  `render_kind:"page"` rows = **0**; no files outside `images/{INDEX.jsonl,qp/,ms/}`;
  142/142 dirs' tree blobs byte-identical to the session render output; the three
  placement-original dirs byte-identical to base.
- raw.githubusercontent probes at the tip: pushed PNG sha256 == session sha256; the
  old full-page `qp_p01.png` returns 404; INDEX row carries `render_kind:"question"`.
- Visual: number stripped / parts kept / footer kept / no furniture, verified on
  2024 (standard), 2019 (rotated MS), 2025 (colon), 2026-A (part rows), and 2021
  (asterisk) formats.

## Pre-push QA (original wave — superseded, kept for the record)

Diff scope `5d3a6641..c51361e9d` was verified images-only and INDEX-consistent, but
the **format** was wrong (pages + number-bearing crops) — the v2 redo above replaces
those trees in full.

## Finding: wch14/wch15/wch16 2019-06 dirs hold OLD-spec papers (unchanged, ratification pending)

The three 2019-06 dirs in the new-spec lanes print **old-spec codes on every cover**:
`WCH14-01 2019-06` → covers print `WCH04/01`; `WCH15-01 2019-06` → `WCH05/01`;
`WCH16-01 2019-06` → `WCH06/01`. They are **excluded from the wave and unmutated**
(also untouched by the v2 redo — no images exist for them). Proposed dispositions
stand: (a) delete the three misfiled dirs (content canonical in wch04/05/06 2019-06),
or (b) keep with a manifest identification note.

## Post-wave lane state (after the v2 redo)

wch11 26/26, wch12 26/26, wch13 26/26, wch14 24/25, wch15 23/25, wch16 23/25 dirs
imaged (the residual in each of wch14/15/16 is the ratification-pending 2019-06
misfile) — the `ial-chemistry-17` course lanes stand at **145/148 (98%)**, all of it
now in the ratified exam-mate slice format.

## Queue (unchanged, from the coverage audit)

`wbi11–16` (134 dirs), `wph11–16` (144), `mathematics-2018` (291), `4sd0` (72),
`4ec1/4ac1/4bs1/4cp0/4cm1/4it1/4ea1/4et1/4ge1/4hb0/4hb1` and the `4x*` modular lanes —
now to be run on the **v2 crop stage**, PDFs all in-repo.

---

# mathematics-2018 imaging wave — 2026-10-30 (v2 crop stage, first imaging wave)

Operator directive (same day): the wave queue from the coverage audit —
`wph11–16` (144 dirs), `wbi11–16` (134), `mathematics-2018` (291) — to run on the
**v2 crop stage**. WPH and WBI shipped first (14 commits, `37cd8f63..ace317a7`,
`4d8b4bb2..8003727c`); this section covers the `mathematics-2018` lane.

## The v2 renderer had to be rebuilt — and is now a repo artifact

The original session-workspace renderer (`scripts/wave_wch_v2/render_v2.py`, per the
WCH section above) produced the WCH redo + WPH + WBI waves but was never committed
("the repo carries the artifacts, not the tool") and was lost with the recycled
session sandbox. For this wave it was **rebuilt from the ratified spec and the pushed
WBI artifacts**, validated against the committed `WBI11-01 2019-01` slices before use
(52/52 file-list parity, all dims within ±5 px, `bbox_pt` median max-delta 1.05 pt,
max 1.5 pt; number-out/parts-kept/footer-kept verified visually), and — breaking with
the old policy — **committed to the repo** so the crop stage can never be lost again:

- `scripts/pp_v2_render_lib.py` — the renderer (frame/marker/label/footer detection,
  band splitting, cross-page cont, masking, 240 dpi trim)
- `scripts/pp_v2_render.py` — per-dir driver (manifest verification, INDEX rows)
- `scripts/pp_v2_render_all.py` — batch driver (resume/shard, per-dir error capture)
- `scripts/pp_v2_qa.py` — pre-push QA gates

Template variants handled (all found empirically in the lane): WBI-style continuous
tables (mode A) vs math boxed-table+notes mark schemes (mode B, chosen by
higher-question-count arbitration); QP numbers as margin glyphs, in-frame `1.`,
fused `2. Answer this question...` spans (word-level marker detection); MS labels
`1.`, `1.(a)`, `5. (a)`, `8 (a)`, `8 (a) (i)`, `12.(a)`, bare `10`, letter rows
`4a`, part-only rows `(b)` (kept visible), `Q`-header tables, rotated 2019 pages;
footers `(Total for Question N is X marks)` and the math form `(Total N marks)`;
inner answer-area rules and rounded-corner arcs capped out; PMT watermark, margin
hatch, running headers and page numbers excluded via frame geometry.

## Wave numbers (229 paper dirs / 10,015 slices, 14 unit-family commits)

| family | dirs | slices | commit |
|---|---:|---:|---|
| wdm11 | 9 | 253 | `c536c6bc6` |
| wfm01 | 15 | 697 | `7f7d6bd1d` |
| wfm02 | 15 | 646 | `35b0c7ae7` |
| wfm03 | 13 | 638 | `311a188f2` |
| wma11 | 25 | 1,329 | `db986a25a` |
| wma12 | 19 | 1,041 | `8b3b362d6` |
| wma13 | 16 | 824 | `bf7e07b9b` |
| wma14 | 16 | 843 | `73fd0e4e1` |
| wme01 | 24 | 979 | `2ac29645f` |
| wme02 | 15 | 597 | `b8e3b9379` |
| wme03 | 10 | 398 | `61e12d8b4` |
| wst01 | 22 | 761 | `a09f9931b` |
| wst02 | 19 | 648 | `d65eff92a` |
| wst03 | 11 | 361 | `66f720d44` |
| **total** | **229** | **10,015** | base `8003727c` → tip `66f720d44` |

Pure tree surgery (`hash-object --stdin-paths` + Python-built tree objects +
bottom-up splice + `commit-tree`); each dir's `images/` subtree created fresh
(first imaging wave — no prior images existed in this lane); no manifest/pdf
mutations; main never rewritten.

## QA (all green, pre-push)

Per dir: INDEX rows == PNG fileset (both directions); every PNG sha256 re-hashed
from disk == its INDEX row; bytes and width/height verified against the actual
files; `render_kind:"question"` in 100 % of rows (zero page rows); naming
`{qp,ms}/{qp,ms}_qNN_pMM[_cont].png` with exactly one non-cont first slice per
question and conts strictly after it; qp/ms question-count cross-check per dir.
Diff scope `8003727c..66f720d44` = 10,244 paths, all inside
`mathematics-2018/past-papers/*/DIR/images/`; excluded dirs and the `wbi11` lane
byte-identical to base.

## Exclusion queue: 62 dirs left unmutated, pending operator ratification

The v2 gates refuse to place a dir whose question detection is not provably
complete (markers must form exactly 1..N with no gap-swallowing; QP and MS must
agree on the question count) — the same principle as the wch14/15/16 2019-06
old-spec hold. 61 dirs hit template variants the rebuilt renderer does not yet
parse (mostly 2020–2026 mechanics/decision mark schemes with scattered or fused
label columns, and the 2025–2026 `01A` variant papers); 1 dir
(`2020-10/WME03-01`) is empty in the repo (no qp.pdf, no ms.pdf — nothing to
render). The full list (61 gate-refused): 2019-06/WMA12-01, 2019-10/WST01-01, 2020-01/WMA11-01, 2020-01/WMA12-01, 2020-06/WMA13-01, 2020-10/WMA13-01, 2021-01/WMA11-01, 2021-01/WST01-01, 2021-06/WMA14-01, 2021-06/WME01-01, 2021-06/WME02-01, 2021-06/WST02-01, 2021-10/WMA14-01, 2021-10/WME02-01, 2022-01/WDM11-01, 2022-01/WFM01-01, 2022-01/WMA12-01, 2022-01/WMA13-01, 2022-01/WME02-01, 2022-01/WST02-01, 2022-06/WFM02-01, 2022-06/WME02-01, 2022-06/WST03-01, 2022-10/WMA14-01, 2022-10/WME02-01, 2023-01/WME02-01, 2023-01/WST03-01, 2023-06/WMA13-01, 2023-06/WME02-01, 2024-01/WME02-01, 2024-01/WME03-01, 2024-06/WFM02-01, 2024-06/WMA12-01, 2024-06/WMA12-01R, 2024-06/WMA13-01, 2024-06/WST01-01, 2024-10/WMA13-01, 2024-10/WST01-01, 2024-10/WST02-01, 2025-01/WFM02-01, 2025-01/WFM03-01, 2025-01/WME02-01, 2025-06/WFM01-01, 2025-06/WFM02-01, 2025-06/WMA12-01, 2025-06/WME01-01, 2025-10/WMA12-01, 2025-10/WMA12-01A, 2025-10/WMA14-01, 2025-10/WMA14-01A, 2025-10/WST02-01, 2026-01/WDM11-01, 2026-01/WMA11-01, 2026-01/WMA12-01A, 2026-01/WMA13-01, 2026-01/WMA14-01, 2026-01/WMA14-01A, 2026-06/WFM03-01, 2026-06/WFM03-01A, 2026-06/WMA13-01, 2026-06/WME02-01.
Plus the empty dir 2020-10/WME03-01 (no qp.pdf, no ms.pdf — nothing to render). Proposed dispositions:
(a) extend the v2 label grammar per class and re-run the gate, or (b) ratify
manual slicing. Until then the 61 dirs stay unimaged and unmutated; the lane
stands at 229/291 (78.7 %) imaged in the ratified format.

## Post-wave queue

`4sd0` (72 dirs), `4ec1/4ac1/4bs1/4cp0/4cm1/4it1/4ea1/4et1/4ge1/4hb0/4hb1` and the
`4x*` modular lanes — all on the committed v2 crop stage.

## WCH11–16 trim-v3 redo — executed 2026-10-31

Operator directives: *"Save the pipeline in the syllabai-pastpapers repo this
time. And fire the WCH11–16 redo."* All 142 renderer-wave dirs re-rendered from the canonical in-repo PDFs by
`scripts/pp_2121_trim_lib.py` (trim v3, gold-accepted) and each dir's
`images/` subtree replaced by six corrective per-unit commits
(base `a31b7022` → tip `b8646788`; main never rewritten; superseded v2 blobs
unreferenced). The 3 placement-original dirs (exam-mate CDN images) and the
3 ratification-pending 2019-06 old-spec misfiles were not touched.

| lane | dirs | files | INDEX rows | commit |
|---|---:|---:|---:|---|
| wch11 | 24 | 1,998 | 1,974 | `539031487` |
| wch12 | 25 | 1,964 | 1,939 | `1713e30ac` |
| wch13 | 26 | 971 | 945 | `0dc922189` |
| wch14 | 23 | 1,934 | 1,911 | `8ec40fffb` |
| wch15 | 22 | 1,899 | 1,877 | `d92ff8f0e` |
| wch16 | 22 | 812 | 790 | `b8646788b` |
| **total** | **142** | **9,578** | **9,436** | |

Rows: 665 `render_kind:"page"` (QP cover + formula sheet, MS front matter —
restored; v2 had zero) + 8,771 `render_kind:"question-crop"` at 150 dpi.

### IAL template generalizations added to the lib (4MA1 gold parity re-proven
### after each change: 50/58 byte-identical, 8 known-benign pixel deviations)

- per-page rotation normalization (2019-era MS pages carry `rotation=90` with
  either visual or unrotated coordinates, decided per page, never per rect);
- QP markers: `*N` asterisk-typo family (wch12/14/15), `N:`/`N.` colon/dot
  numbers (2025+), covering-span chosen by max horizontal overlap with Bold
  preference (`*17` = Regular asterisk span + Bold digits span), size window
  10.5–12.6, gutter x1 ≤ 80;
- footers: `(Total for Question N = M marks)` (2019 IAL uses `=`), singular
  `1 mark`, region closes at the footer line;
- frameless QP pages (mid-paper instruction covers, 2026 `01A` inserts):
  sweep falls back to header/footer word bands;
- section-restart numbering (2026 `01A` variants number both sections 1..4):
  DP run decomposition, every run must be exactly 1..n, unmatched candidates
  refuse the dir;
- MS label column drift (x0 58/54/48/32 across templates) + leading-number
  labels (`4(a)`, `1(a)(ii)`, `*20`);
- qp-only rendering for the six cancelled 2020-06 dirs (real QP, no MS exists;
  paper_ref falls back to the printed `Paper Reference WCH14/01` where the
  manifest variant field omits the leading zero, `WCH14/1`).

### Post-push QA (on live bytes)

- every staged dir: INDEX file-set == tree, every PNG sha256 re-hashed from
  disk == its INDEX row, 142/142 dirs (9,436 rows);
- live probes at tip `b8646788`: pushed PNG sha256 == INDEX sha256, rows carry
  the trim-v3 tool string, placement-original dirs still byte-identical CDN
  rows with no `render` key.

---

# WPH11–16 + WBI11–16 trim-v3 redo — executed 2026-10-31 (decision A)

Operator decision **"A (trim-v3 everywhere)"** (2026-10-31): the ratified
trim-v3 format becomes the family standard, superseding the v2-format WPH and
WBI waves. All 278 v2 dirs (wph11..wph16 144, wbi11..wbi16 134; census:
100 % `render_kind:"question"` @240 dpi) were re-rendered from the canonical
in-repo PDFs by `scripts/pp_2121_trim_lib.py`; 262 dirs placed by twelve
per-unit corrective commits (base `2f97e4621a` → tip `38824fed5`;
main never rewritten; superseded v2 blobs unreferenced). 16 dirs hit template
variants the gates refuse — the same principle as the mathematics-2018
62-dir exclusion queue — and are listed below, unmutated.

| lane | dirs | INDEX rows | commit |
|---|---:|---:|---|
| wbi11 | 24 | 1536 | `3610ad7a9` |
| wbi12 | 23 | 1554 | `1ec74785f` |
| wbi13 | 21 | 730 | `d60bf4db4` |
| wbi14 | 21 | 1337 | `500321329` |
| wbi15 | 19 | 1265 | `7552fb95a` |
| wbi16 | 20 | 777 | `880447c83` |
| wph11 | 26 | 1567 | `8b7fd00f3` |
| wph12 | 23 | 1355 | `60818ded4` |
| wph13 | 25 | 676 | `299c8056b` |
| wph14 | 22 | 1423 | `7b17d76bb` |
| wph15 | 17 | 1135 | `45e35a270` |
| wph16 | 21 | 615 | `38824fed5` |
| **total** | **262** | **13,970** | 12 commits |

Rows: 1,271 `render_kind:"page"` (QP covers + formula/data sheets, MS front
matter) + 12,699 `render_kind:"question-crop"` at 150 dpi; 4 cancelled/no-MS
sessions (wph12/wph13 2020-06, wbi14 2025-10/2026-01) shipped qp-only.

## IAL generalizations added to the lib (4MA1 gold parity re-proven after
## every change: 50/58 byte-identical, 8 known-benign deviations, 0 real)

- **rotation normalization** now via `page.remove_rotation()` (the v2-proven
  approach; pixmap byte-identity verified on the 2019 rotated pages),
  decided per page — rotated pages whose coordinates are already visual are
  left untouched;
- **QP marker zone frame-relative** (v2 rule: `[frame.x0-14, frame.x0+20]`,
  `x1 <= frame.x0+34`, frame y-span) — excludes bold list digits on
  DO-NOT-WRITE pages; plus a frame sanity guard rejecting strokes whose bbox
  extends off-page (a wbi12 2025-10 01A graph rule at x0=-189 hijacked the
  zone); absolute-window fallback for frameless 01A inserts;
- **footers generalized**: `(Total for Question N = M marks)` (IAL uses `=`)
  and singular `1 mark`;
- **MS labels anchored per page** at the table's left edge (capital
  `Question` header word, else the leftmost wide rule, else the paper-level
  modal label x0 for headerless continuation pages) — label columns drift
  from x0=32 (WCH) to 139 (wbi13 2022 tables); window `[anchor-10,
  anchor+45]`; fused part-group labels (`1(a)(i)`, `2(a)`, `13(a)`, `*14`)
  accepted unconditionally, bare/dot labels (`1`, `10`, `14*`) only on
  table-hosting pages (wide rules or the `Question`+`number` header pair),
  leftmost-on-baseline — this kills cover list digits (`1:`), Level-table
  numbers, and answer values sharing the label column x (`29 000 to 30 000`);
- **section-restart DP runs** (2026 `01A` variants number both sections
  1..8) with the run structure arbitrated against the OTHER side's
  footer-derived section structure as a PREFIX (some 01A MS PDFs cover only
  section A — v2 shipped the same scope); leftover same-q repeats,
  off-column strays and answer-column ghosts are absorbed; under-detection
  fails via the run-max check;
- paper-reference check extended to pages 1–3 (cover-sheet QPs and 2025-06
  wph15 carry the reference on a later page);
- qp-only rendering for the cancelled/no-MS sessions (driver level).

## Gate-refusal queue: 16 dirs left unmutated, pending operator ratification

| dir | gate refusal |
|---|---|
| wbi13 2020-10 WBI13-01 | TrimError |
| wbi13 2023-06 WBI13-01 | TrimError |
| wbi14 2026-06 WBI14-01 | TrimError |
| wbi15 2025-06 WBI15-01 | TrimError |
| wbi15 2026-06 WBI15-01A | TrimError |
| wbi16 2019-06 WBI16-01 | TrimError |
| wph12 2022-01 WPH12-01 | TrimError |
| wph12 2025-10 WPH12-01A | TrimError |
| wph14 2019-06 WPH14-01 | TrimError |
| wph14 2025-10 WPH14-01A | TrimError |
| wph15 2019-06 WPH15-01 | TrimError |
| wph15 2021-01 WPH15-01 | TrimError |
| wph15 2025-10 WPH15-01 | TrimError |
| wph15 2025-10 WPH15-01A | TrimError |
| wph15 2026-01 WPH15-01 | TrimError |
| wph16 2019-06 WPH16-01 | TrimError |

3 of the 16 are **scanned QPs with no text layer** (wbi14 2026-06,
wph15/wph16 2019-06) — not processable by the text-geometry pipeline (OCR
route would need an operator decision). The 13 template-variant refusals are
dominated by 2025-10/2026 01A MS tables and wbi13/wbi15/wph16 multi-section
mark schemes whose label grammar still escapes the anchored-window rules.
Proposed dispositions: (a) extend the label grammar per class and re-run the
gates, or (b) ratify manual slicing; until then the dirs stay v2-imaged and
untouched.

## Queue (updated)

`mathematics-2018` v2→trim-v3 redo (229 dirs + the 61-dir gate-refused set,
now to be re-gated on the trim-v3 rules), `4sd0` (72), and the remaining
`4ec1/4ac1/4bs1/4cp0/4cm1/4it1/4ea1/4et1/4ge1/4hb0/4hb1` + `4x*` modular
lanes — all on the committed trim-v3 stage.


---

# mathematics-2018 trim-v3 redo — executed 2026-11-02 (decision A)

Operator directive: *"Proceed with the mathematics-2018 v2→trim-v3 redo
(229 dirs + re-gating the 61 previously refused)."* All 290 renderable
lane dirs (229 v2-imaged + 61 previously gate-refused + the empty
2020-10/WME03-01 excluded) were re-gated on the trim-v3 rules; **269 dirs
placed** by fourteen per-family corrective commits (base `06cec7981a` →
family tip `3726e5841`; docs + lib commit on top; main never rewritten;
superseded v2 blobs unreferenced).

| family | dirs | files | INDEX rows | commit |
|---|---:|---:|---:|---|
| wdm11 | 10 | 498 | 488 | `e4c7408689` |
| wfm01 | 14 | 796 | 782 | `241c5437d6` |
| wfm02 | 16 | 871 | 855 | `84ce676d4e` |
| wfm03 | 15 | 800 | 785 | `cae9ae9485` |
| wma11 | 27 | 1,674 | 1,647 | `82a8922a76` |
| wma12 | 26 | 1,653 | 1,627 | `d60b53cf98` |
| wma13 | 22 | 1,339 | 1,317 | `d473a7a34d` |
| wma14 | 21 | 1,282 | 1,261 | `751ceae2f8` |
| wme01 | 25 | 1,286 | 1,261 | `7b733e686b` |
| wme02 | 21 | 1,067 | 1,046 | `53d9517ec1` |
| wme03 | 11 | 549 | 538 | `ea67eb8a4b` |
| wst01 | 26 | 1,110 | 1,084 | `73190b52f8` |
| wst02 | 22 | 931 | 909 | `38c573ef7a` |
| wst03 | 13 | 526 | 513 | `3726e58413` |
| **total** | **269** | **14,382** | **14,113** | |

Rows: 1,783 `render_kind:"page"` (QP covers + formula sheets, MS front
matter) + 12,330 `render_kind:"question-crop"` at 150 dpi. 5 qp-only
(2020-06 WFM01/02/03, WST02/03 — no MS exists) and 4 ms-only (2019-06
WME01-01, 2020-10 WFM02/03-01 + WST03-01 — no QP exists) sessions render
the existing side, mirroring the v2 wave scope.

## Re-gate of the 61 previously refused dirs

- **51 pass** the trim-v3 gates and are imaged for the first time (placed
  inside their family commits above).
- **10 still refuse** (listed in the queue below) — stay unimaged.
- **11 v2-imaged dirs newly refuse** under the trim-v3 gates (strictly
  stronger than the v2 gates: footer cross-checks, run-max arbitration,
  the under-render guard) — per the established principle they stay
  v2-imaged and untouched, queued for operator ratification.

## mathematics-2018 generalizations added to `scripts/pp_2121_trim_lib.py`

4MA1 gold parity re-proven byte-identical after every change (50/58
byte-identical, 2 antialias-noise, 6 one-blank-edge-row, 0 real diffs):

1. **anonymous math footers** `(Total N marks)` (90 of 290 lane QPs carry
   no question number): the line closes the currently-open question
   positionally — event-scan per page in y order; numbered-footer papers
   are byte-identical to the pre-anon logic;
2. **MS expected run structure from the QP's own validated DP marker
   runs** when the footers are anonymous (footer-derived structure is
   used when numbered) — same run-max arbitration as numbered papers;
3. QP gutter x-cap `frame.x0+36` (was +34): TimesNewRoman `10.` gutters
   reach `frame.x0+34.5` (wma11 2021-10 p30 q10);
4. double-dot gutters `N..` (2020 COVID-session QPs: wma12 2020-01,
   wma13 2020-06/2020-10 print `3..`, `6..`);
5. **trailing-stray trim**: the DP maximizes chain length, so one
   on-column stray above the last real marker (wdm11 2023-01 `11` on
   p17, wma11 2025-10 `12` on p30) invalidated whole chains — the chain
   is cut to its longest `1..k` prefix; strays flow to the leftover
   absorber and the run-max check still catches under-detection;
6. **contiguous-extension prefix merge** of leftover chains (expected
   and no-expected modes): a leftover chain led by k+1, k+2, ... merges
   into the last run, trailing strays stay pooled;
7. MS label window low side `-14` (was `-10`): mathematics-2018
   templates draw the label column LEFT of the table's leftmost rule on
   some continuation pages (wme01 2025-06 p12: labels x0=85.1, rules
   x0=96.4 — the -10 window missed the bare `5` by 1.3pt);
8. **stacked-label same-band cut**: two chain markers inside one border
   band (the row separator between them narrower than the border gate;
   wme02 2019-01 p8 `3`@139.7 and `4`@156.6) — the earlier question's
   block is cut at the next marker's label top;
9. **above-first-rule clamp**: a marker poking over the header row's
   bottom rule (wme02 2023-01 `1`@71.2 vs rule@72.0) maps to the
   table's first row band;
10. **under-render guard**: any chain question that emits zero rows
    refuses the dir — silent partial-question output is impossible
    (wma13 2025-06 01A tail: labels below the last table rule would
    need a borderless-tail renderer; queued, not improvised);
11. qp-only / ms-only session driver mode (`sides` parameter).

## QA (all green, pre-push)

Per dir: INDEX file-set == tree file-set; every PNG sha256 re-hashed
from disk == its INDEX row (+bytes+dims); slice naming and cont
ordering; per-side question sets == 1..N; QP footer cross-checks
(numbered max-q and math-form footer-line count vs detected max);
qp/ms question-count agreement; INDEX schema (trim v3 qentries,
source sha == canonical manifest sha, tool string); diff scope =
exactly the 269 placed dirs' `images/` paths; all 22 unplaced dirs'
subtrees byte-identical to base. 2,133 checks, 0 failures.

## Gate-refusal queue: 21 dirs unmutated, pending operator ratification

| dir | v2 state | refusal |
|---|---|---|
| 2019-06/WMA12-01 | refused | paper-ref check: QP pages 1-3 do not carry `WMA12/01` (old-spec cover — same class as the wch14/15/16 2019-06 holds) |
| 2020-10/WFM01-01 | v2-imaged (ms-only) | MS marker chain not 1..N (q8 label undetected) |
| 2021-01/WMA11-01 | refused | MS run max 10 vs QP expected 9 (QP q10 marker undetected) |
| 2021-10/WFM03-01 | v2-imaged | MS run max 7 vs QP expected 8 |
| 2022-01/WDM11-01 | refused | MS run max 8 vs QP expected 7 (MS ghost q8) |
| 2022-01/WFM01-01 | refused | MS run max 8 vs QP expected 9 |
| 2022-01/WME02-01 | refused | MS run max 6 vs QP expected 7 |
| 2022-06/WFM02-02 | v2-imaged (ms-only) | paper-ref check on MS pages 1-3 |
| 2022-06/WME02-01 | refused | MS run max 6 vs QP expected 8 |
| 2023-10/WMA12-01 | v2-imaged | MS run max 8 vs QP expected 10 |
| 2024-10/WMA13-01 | refused | MS run max 8 vs QP expected 9 |
| 2024-10/WME01-01 | v2-imaged | MS run max 8 vs QP expected 7 (MS ghost q8) |
| 2024-10/WST02-01 | refused | MS run max 3 vs QP expected 7 |
| 2025-01/WFM02-01 | refused | MS run max 6 vs QP expected 8 |
| 2025-01/WMA14-01 | v2-imaged | MS run max 10 vs QP expected 9 |
| 2025-01/WME02-01 | refused | MS run max 6 vs QP expected 8 |
| 2025-06/WFM02-01A | v2-imaged | MS run max 7 vs QP expected 8 |
| 2025-06/WMA13-01A | v2-imaged | under-render guard: q2/q3 labels sit below the last table rule (borderless-tail MS region) |
| 2025-06/WMA14-01A | v2-imaged | MS run max 9 vs QP expected 10 |
| 2026-01/WME02-01A | v2-imaged | MS run max 6 vs QP expected 7 |
| 2026-06/WFM01-01A | v2-imaged | under-render guard: q1 below the last table rule |

Proposed dispositions: (a) extend the pipeline per class — a
borderless-tail MS renderer for the below-last-rule label regions
(2025-06 WMA13-01A, 2026-06 WFM01-01A), per-template MS label grammars
for the run-max mismatches (dominated by WME02/WFM02 2021-2026 tables),
and manifest/identification review for the two paper-ref cases — then
re-run the gates; or (b) ratify manual slicing. Until then the dirs stay
exactly as they are (11 v2-imaged, 10 unimaged).

## Post-redo lane state

269/291 dirs in trim-v3 (92.4%); with the 11 v2-imaged queued dirs,
280/291 dirs are imaged (96.2%); 10 dirs remain unimaged (refusal
queue). Previously: 229/291 in v2 (78.7%).

## Queue (updated)

`4sd0` (72), and the remaining
`4ec1/4ac1/4bs1/4cp0/4cm1/4it1/4ea1/4et1/4ge1/4hb0/4hb1` + `4x*` modular
lanes — all on the committed trim-v3 stage.
---

# mathematics-2018 refusal-queue dispositions — RATIFIED and EXECUTED 2026-11-02 (Task 44)

Operator directive: *"ratify the refusal-queue dispositions (borderless-tail
MS renderer is the biggest recoverable class)."* Per the Task-37 precedent,
ratification = execution. All 21 queued dirs were re-gated on the frozen
trim-v3 lib (`scripts/pp_2121_trim_lib.py` @ `e84f7ed7`) with per-dir
instrumentation; every documented refusal reproduced exactly, and word-level
+ visual forensics assigned each dir a root cause. 20 of the 21 dirs now
image cleanly on the ratified rules; 1 dir is a **source defect** (not a
renderer problem) and stays unimaged pending a replacement MS.

## Per-dir dispositions (all executed)

| dir | refusal | root cause | disposition executed |
|---|---|---|---|
| 2019-06/WMA12-01 | paper-ref | QP is an 11-page pure scan (11 chars/page, no text layer, no vector geometry); cover visually prints `WMA12/01`, Tue 18 Jun 2019, Pure Mathematics P2, P62721A | **identification ratified on visual cover evidence**; QP side unprocessable by the text-geometry pipeline (OCR route remains an open operator decision, unchanged from the Task-43 queue note); MS side imaged trim-v3 (ref check skipped as `ratified`) |
| 2020-10/WFM01-01 | chain not 1..N (q8) | DP end-selection tie: work-digit ghost `9`@p18 tied with the real `8(i)`@p21 at chain length 8 and the first-max tie-break picked the ghost | ms-only run is now the real `1..8` (the MS genuinely ends at q8; the `9` is inside the q7 work) |
| 2021-01/WMA11-01 | run max 10 vs 9 | ghost `10`@p17 merged into the settled `1..9` run via the position-unchecked contiguous-extension merge (the QP is genuinely 9 questions — `Question 9` continuation pages + 9 anonymous footers) | merge position gate + expected cap |
| 2021-10/WFM03-01 | run max 7 vs 8 | DP tie: discriminant ghost `36`@p22 vs real `8(a)`@p23 | tie-break (smaller end-q) |
| 2022-01/WDM11-01 | run max 8 vs [7,7] | ghost `8`@p13 (table value) extended section A's chain past the QP's validated `1..7`+`1..7` structure (14 anonymous footers == 7+7) | expected cap `q <= max(expected)` |
| 2022-01/WFM01-01 | run max 8 vs 9 | **SOURCE DEFECT**: the archived MS ends at q8(e) Way 2 on p21 (of 21 pages); the QP is complete and has 9 real gutter markers + 9 anonymous footers — the MS's q9 rows are absent from the PDF | **not recoverable by rendering** — flagged for the operator: needs a replacement MS from another archive; the QP side COULD be imaged qp-only if desired (not executed — the dir stays fully unimaged) |
| 2022-01/WME02-01 | run max 6 vs 7 | ghost `24`/`25` (mass-ratio values) built a longer DP chain than the real `7a`@p14 | expected cap |
| 2022-06/WFM02-02 | paper-ref (ms-only) | MS cover reads "Further Pure Mathematics F2 (WFM02) Paper 02" — the literal ref is split across lines | **identification ratified on visual cover evidence**; ref check skipped as `ratified` |
| 2022-06/WME02-01 | run max 6 vs 8 | ghosts `10`/`18`/`59` vs real `7a`@p13, `8a`@p14 | expected cap |
| 2023-10/WMA12-01 | run max 8 vs 10 | DP tie at equal q: `S10`-subscript `10`@p17 (guidance text) vs real `10.(i)(a)`@p21 — first-max picked the earlier ghost | tie-break: smallest end-q, then LATEST position |
| 2024-10/WMA13-01 | run max 8 vs 9 | DP tie: table value `40`@p22 vs real `9`@p23 | tie-break |
| 2024-10/WME01-01 | run max 8 vs 7 | ghost `8` (marks column) inside the chain; numbered footers [7] authoritative | expected cap |
| 2024-10/WST02-01 | run not 1..N (q4) | label column at x0=15.4 with the `Question` header at x0=5 — the absolute sanity clamp `max(20, anchor-14)` killed the real `4` | clamp lowered 20 -> 10 (per-page anchor + leftmost + DP gates unchanged) |
| 2025-01/WFM02-01 | run max 6 vs 8 | fused part-row label `7(a)(i)+(ii)` rejected by the part grammars (`+` between part groups) | grammars normalize `)+(` -> `)(` before matching |
| 2025-01/WMA14-01 | run max 10 vs 9 | ghost `10`@p7 merged into the settled `1..9` run (numbered footers [9] authoritative) | merge position gate + expected cap |
| 2025-01/WME02-01 | run max 6 vs 8 | ghosts `26`/`56` vs real `7a`@p13 | expected cap |
| 2025-06/WFM02-01A | run max 7 vs 8 | ghosts `11`/`16` (a stacked fraction `11/16` in the label window) vs real `8(a)`@p18 | expected cap |
| 2025-06/WMA13-01A | under-render guard | q1's mark table renders from borders, but q2/q3/q4 guidance rows print BELOW the last table rule with `N.` labels | **borderless-tail MS renderer**: blocks = [label top-8, next label top-8 \| page bottom-2], ink-bbox +10px |
| 2025-06/WMA14-01A | run max 9 vs 10 | DP tie: `20` text ghost@p26 vs real `10`@p29 | tie-break |
| 2026-01/WME02-01A | run max 6 vs [7,7] | DP tie: ghost `23`@p13 vs real `7(a)`@p16 (section A); the 01A MS covers section A only (legitimate prefix per the existing rule) | tie-break |
| 2026-06/WFM01-01A | under-render guard | q1..q3 guidance rows below the last rule on p6 | borderless-tail MS renderer |

## Lib generalizations added to `scripts/pp_2121_trim_lib.py` (all gold-parity re-proven)

1. **MS DP end-selection tie-break**: among equal-length chain ends prefer
   the smallest question number, then the LATEST position (six dirs).
2. **Contiguous-extension position gate**: a leftover chain merges into the
   last run only if it starts AFTER the run's last marker (two dirs).
3. **Expected-structure cap**: with a QP-verified expected structure
   (numbered footers, or anonymous footers count == DP run maxima —
   cross-checked in QA), on-column candidates above the expected maximum
   are dropped before the DP (five dirs).
4. **Settled-run leftover absorption**: inside a settled `1..n` run's span,
   any non-chain leftover is strictly dominated and absorbed (ms-only
   strays: wfm01 2020-10 `9`@p18, wma12 2019-06 `27`@p16). This also fixes
   a latent original bug: the pool is marker-format (`q` at index 0), the
   old code read index 2 (x0/y1), so the beyond-window same-q absorb never
   fired.
5. **Label-window low clamp 20 -> 10** (wst02 2024-10 label column at
   x0=15.4).
6. **Fused part rows**: `)+(` normalized to `)(` before the part grammars
   (wfm02 2025-01 `7(a)(i)+(ii)`).
7. **Borderless-tail MS renderer**: chain markers printed BELOW the last
   table rule (never above the rule's bottom edge), CLEARLY ABOVE the first
   rule (>3pt; the established sub-2pt header-row pokes keep their
   first-band mapping), or on rule-less pages render as
   [label top-8, next label top-8 | page bottom-2] ink-bbox crops; the
   open question's cont zone caps at the first label's region top.
8. **Paper-ref `ref_check="ratified"` mode** for the two visually
   identified covers.
9. WMA11-01 2021-01's q9 main block: the marker sits 296pt above the only
   detected rule — resolved by the above-first-rule borderless path (was:
   empty row span, silently only conts).

**Gold parity re-proven after every change**: the patched lib's 4MA1
2020-06 1H output is byte-identical to the frozen gold-verified lib
(59/59 files), and matches the gold fixtures at the documented acceptance
(50/58 byte-identical incl. 6 page rows, 2 antialias-noise, 6
one-blank-edge-row, 0 real diffs, plus the two documented intentional
deviations: `qp_q20_p22.png` emitted, gold's `qp_q19_p22_cont.png` /
`qp_q25_p28_cont.png` not reproduced).

## QA (all green, pre-push)

Per dir: INDEX file-set == tree file-set; every PNG sha256+bytes+dims
re-hashed from disk; slice naming; per-side question sets == 1..N (with
the two-section wdm11 [7,7] double-numbering); cont/page ordering; QP
footer cross-checks (numbered max-q; anonymous footer-line count == sum of
QP DP run maxima); qp/ms qmax agreement; INDEX schema (trim v3 qentries,
source sha == canonical manifest sha, tool/note strings, src.repo/path);
diff scope == exactly the 20 dirs' `images/` paths + docs/lib. **13,611
checks, 0 failures.**

## Post-ratification lane state

289/291 mathematics-2018 dirs are trim-v3 (99.3%); 290/291 imaged
(99.7%). The single remaining gap is 2022-01/WFM01-01 (source defect —
the archived MS is missing its q9 rows; needs a replacement PDF, not a
renderer change). 2019-06/WMA12-01 is imaged MS-side only (QP is a pure
scan; the OCR route remains an open operator decision).

Family commits (base `06cec798..`-style chain on `9ee54268`): see the
eleven `images(<unit>): trim-v3 refusal-queue redo` commits plus this
docs+lib commit.

---

# 4SC0 legacy physics wave — 4ph0 1-series trim-v3 MS-side imaging — 2026-11-12 (Task 46)

Operator directive: *"4SC0 legacy physics wave suggested by the lane doc"* —
docs/4SD0-2026-09-27.md: "A 4SC0 legacy wave is the natural follow-up for the
physics course."

## Scope

Per the 4SC0-WAVE-2026-09-28.md structural finding, legacy 4SC0 (Science
Double Award, 2009 spec) was assessed via the single sciences' Paper 1s; no
4SC0-named question papers exist (a `4sc0` folder would be fabrication), and
the demo's double-award physics course wires `international-gcse/physics/4ph0`
with the 1-series filter (`1P`/`1PR`). Wave set: **22 dirs** = `4PH0-1P`
(16 sessions 2011-06..2019-01) + `4PH0-1PR` (6 R sessions 2013-06..2018-06).
The 2-series (`2P`/`2PR`) belongs to the single-physics course's legacy
archive and is out of scope here.

## Census (at base `814ad6307d`)

- Materials: 21 dirs qp+ms; `2015-06/4PH0-1PR` ms-only (the June-2015 1PR QP
  is absent from Pearson's DAM — 4SC0-wave-doc gap).
- `images/`: every dir holds exam-mate topical-bank rows only (925 rows;
  0 trim-v3, 0 legacy-renderer rows), so the wave-3 backfill convention
  applies: **existing rows preserved byte-verbatim, trim-v3 rows/files
  appended** (staging render + merge-append; the lib's rmtree self-clean is
  bypassed for the live dir).
- QP page-1/2 text probe: 18 dirs pass; 3 covers carry a broken ToUnicode
  CMap (`2013-06/4PH0-1P`, `2013-06/4PH0-1PR`, `2015-06/4PH0-1P` — the
  wave-8 / CORPUS-FIX broken-text-map class).

## Dispositions executed

1. **MS sides imaged trim-v3: 15 dirs, 488 rows** (41 `render_kind:"page"`
   front-matter rows + 447 question crops). `ref_check="ratified"` for all
   15: MS covers print the reference without the slash form, so the literal
   page-1/2 text gate cannot pass; identity = manifest
   `official_reference` + materials sha256 verified at render, plus visual
   cover/spot checks on both legacy template eras (2011 Verdana, 2016+
   Trebuchet — crops clean: Q-number cell kept, table borders intact).
2. **QP sides unmutated everywhere.**
   - `2013-06/4PH0-1P`, `2015-06/4PH0-1P`: QP gate refuses (broken CMap;
     marker runs `[6]` / `[9]`) → ms-only per the ratified Task-44
     WMA12-01 precedent (OCR route remains an open operator decision).
   - `2015-06/4PH0-1PR`: no QP exists (DAM gap).
   - **12 text-layer QPs deferred on a measured renderer-template defect:**
     `qp_body_extent_all` takes the **modal** x-extent of >300pt-wide line
     drawings as the body column — gold-derived on the 4MA1 template where
     answer rules dominate that population. On the legacy science QP
     template the vote is won by ~313pt-wide **fill bands** (type `'f'`;
     e.g. 2016-01: `(173.88, 486.82)` ×106 vs the true rule extent
     `(42.48, 552.72)` ×13), so every question crop is **x-amputated**
     (modal extent 313–409pt vs true 510pt in all 12 dirs; crops lose
     ~90–130pt left / ~60–70pt right: stems, part labels, answer-line
     prefixes). Per the frozen-standard protocol no lib change was
     improvised; the QP sides stay unrendered pending operator ratification
     of a body-extent generalization (proposal below).
3. **Refusal queue — 7 dirs left unmutated, MS marker-chain gaps:**
   `2013-06/4PH0-1PR` [missing 5, 10], `2014-01/4PH0-1P` [9],
   `2014-06/4PH0-1PR` [6], `2016-06/4PH0-1P` [10], `2017-01/4PH0-1P` [7],
   `2017-06/4PH0-1P` [3, 8, 9], `2018-01/4PH0-1P` [1, 10]. Forensics: every
   missing marker exists as a text token but sits at a page-top first-row
   position (y≈86–113) or page-bottom (y≈788) of a continued MS table — the
   Task-44 borderless/near-rule family. Needs the ratified-instrumentation
   route (per-dir root cause → generalization → 4MA1 gold re-proof).

## Proposal for operator ratification (body-extent generalization)

Candidates (each must re-prove 4MA1 2020-06 1H byte-identity before
execution, per the frozen-standard protocol):

1. Vote among the widest recurring extent family (width ≥ 0.9× the widest
   >300pt extent) instead of the pure mode;
2. Union of extents containing ≥50% of the DP marker tokens' x-positions;
3. Per-page body extent with a paper-level fallback.

Whichever is ratified re-opens the 12 deferred QP sides as an append wave
(deterministic re-render; merge-append leaves the shipped MS rows
untouched).

## QA (all green, pre-push)

Per dir: INDEX==tree (1,177 rows total = 689 topical preserved byte-verbatim
prefix + 488 v3 appended); every PNG sha256+bytes re-hashed (1,177 files) +
dims re-checked on all v3 rows; slice naming (side-prefixed, page-consistent
field); cont↔base integrity; per-side question chains == 1..N (ms side);
row page ordering per side; schema parity vs the 4SD0-1B ms-only reference
(field-set identity); provenance (src.repo `@814ad6307d`, src.path,
source_pdf sha256/bytes == manifest materials rows). **0 failures.** The 7
refused dirs verified git-clean (untouched).

Commits: 2 image commits (source-disposition dirs; QP-deferred dirs) + this
docs commit. Base `814ad6307d`.

## Ratification executed (Task 46 addendum, 2026-11-12)

Operator directive: *"ratify"*. Candidate 1 (widest recurring extent family,
width >= 0.9x the widest >300pt extent) ratified and executed; candidates 2/3
not needed.

- **Lib** (`500635eb`): `qp_body_extent_all` gains `mode='widest-family'`
  (default `'modal'` untouched — frozen standard, all shipped waves
  byte-stable). `render_qp`/`render_session` pass it through.
- **4MA1 2020-06 1H re-proof: PASS** — candidate render == frozen-standard
  render byte-for-byte (60 files = 59 PNGs + INDEX.jsonl, 0 diffs; extents
  coincide `(42.52, 552.76)`: modal == widest == family on the math
  template). Measurement context: the in-repo 4MA1-1H images dir is the
  Task-42 **trim-v2-era** render (`src.repo @41097cc15a`, rows self-identify
  "trim v2"); a control run shows the same pre-existing 59-row/8-PNG delta
  for the frozen `modal` standard against that dir, unchanged by the
  candidate (both modes identical) — so the re-proof is stated against the
  frozen standard's own output, the only well-defined gate for a v3 lib.
- **Corrective measurement (all 12 QP-deferred dirs)**: pure modal won by
  312–432pt fill bands in every dir vs the true 504–511pt body-rule family;
  family vote selects the rule extent in all 12. 2018-01/4PH0-1P (a refusal
  dir, out of scope) would resolve to a 460.5pt family — noted for the
  marker-chain route.
- **Append wave** (`6d5da107`): the 12 text-layer QP sides rendered
  `ref_check=text` (the literal gate PASSes in all 12) +
  `body_extent_mode='widest-family'`; **358 rows appended** (26 page +
  332 crops); existing topical + ms v3 rows byte-verbatim (git diff +358/−0);
  crop widths median/max 1087px = the full ~510pt body (amputation class
  would be 650–850px); visual spot checks on both legacy template eras
  clean. QA over 1,288 rows: **0 failures**. The broken-CMap 2013-06 /
  2015-06 1P QPs verified git-pristine (Task-44 precedent stands; OCR route
  still open).
- **Still queued (separate route, not covered by this ratification):** the
  7 MS marker-chain refusal dirs — per-dir root cause → instrumentation
  generalization → 4MA1 gold re-proof, then operator ratification.

Base `500635eb`.

## Marker-chain forensics route (Task 46 addendum 2, 2026-11-12)

Operator directive: *"start the marker-chain forensics route"*. Scope: the
7-dir MS marker-chain refusal queue. Route executed: per-dir root cause →
generalization (`d1453792`) → 4MA1 gold re-proof. **Execution of the 7-dir
append wave awaits operator ratification.**

### Per-dir root cause (every missing marker located and gate-classified)

All 10 missing markers are real, visible labels rejected by the candidate
gates — two families:

- **Family A — label left of the anchor window (9 of 10).** Continued-table
  first-row labels print 14.1–21.3pt LEFT of the page anchor (the
  'Question' header x0), so the ratified `anchor−14` low side misses them
  by 0.1–7.3pt: 2013-06/1PR q5 (0.1pt), 2016-06/1P q10 (0.3pt), 2018-01/1P
  q1 (1.6pt), 2017-06/1P q9 (2.0pt), q3 (2.2pt), 2017-01/1P q7 (4.3pt),
  2014-01/1P q9 (4.4pt), 2018-01/1P q10 (4.2pt), 2014-06/1PR q6 (7.3pt).
  Every token is page-top (y≈80–113), leftmost-on-line, hosts=True — the
  Task-44 borderless/near-rule family, deeper than the ratified wme01
  2025-06 −10→−14 widening. Visual check (2013-06 p11): the label cell has
  no left rule; the 'Question' header sits centered ~14pt right of the
  column text.
- **Family B — vertical multi-digit label (1 of 10).** 2013-06/1PR q10
  (p17): the narrow 2013-era cell wraps '10 (a)' ONE DIGIT PER LINE —
  '1'/'0' stacked, '(a'/')' stacked (visually verified) — so PyMuPDF yields
  no '10' token at all. The invisible phantom '10' on p18 (y≈64, x=28.9,
  in the text layer but NOT rendered) is correctly excluded and stays
  excluded under the generalization.

### Generalization (`d1453792`): `ms_markers` mode `'legacy24'`

Default `'task44'` untouched. `'legacy24'` = (a) window low side −14→−24;
(b) vertical digit-stack composition (near-equal x0 ≤3pt, adjacent
baselines 0.3–3× height, bbox union, read top-to-bottom). Both stay behind
the unchanged leftmost-on-line + hosts + regex + DP 1..N gates.

### Proof (all green)

- **Chains**: all 7 dirs flip refusal → COMPLETE 1..N — 2013-06/1PR 1..14,
  2014-01/1P 1..13, 2014-06/1PR 1..9, 2016-06/1P 1..12, 2017-01/1P 1..13,
  2017-06/1P 1..11, 2018-01/1P 1..14.
- **4MA1 2020-06 1H gold A/B**: `legacy24` render == `task44` render
  byte-for-byte (60 files, 0 diffs).
- **Shipped-dir inertness**: 2016-01/4PH0-1P (27 ms rows) + 2013-01/4PH0-1P
  (31 ms rows) MS sides re-render byte-identical vs shipped INDEX sha256
  under BOTH modes (also re-proves Task-46 wave reproducibility after the
  2026-11-20 sandbox rebuild; repo restored from origin @6e1d8a62).
- **Staging renders (no repo mutation)**: 215 projected rows (20 page +
  195 crops): 32/36/31/34/32/30/20 per dir.

### Proposed execution (on ratification)

7-dir MS append wave, `ref_check='ratified'` (same disposition as the 15
shipped Task-46 MS sides), `ms_marker_mode='legacy24'`, merge-append
byte-verbatim, full QA gate, then docs close-out. Base `d1453792`.

## Ratification executed (Task 46 addendum 3, 2026-11-20)

Operator directive: *"ratify"* — the 7-dir MS append wave proposed in
addendum 2 is executed.

- **Wave** (`4f65366a`): all 7 refusal dirs rendered `sides=('ms',)`,
  `ref_check='ratified'`, `ms_marker_mode='legacy24'` (lib `d1453792ee`);
  **215 rows appended** merge-append byte-verbatim (+215/−0): 20 page +
  195 crops — 2013-06/4PH0-1PR 32 = 3+29, 2014-01/4PH0-1P 36 = 3+33,
  2014-06/4PH0-1PR 31 = 2+29, 2016-06/4PH0-1P 34 = 3+31, 2017-01/4PH0-1P
  32 = 3+29, 2017-06/4PH0-1P 30 = 3+27, 2018-01/4PH0-1P 20 = 3+17 —
  row counts and chains 1..14/13/9/12/13/11/14 matching the pre-wave
  staging projection exactly. The 9 family-A first-row labels and the
  family-B vertical digit-stack '10' are now chain members; the refusal
  queue is **empty**.
- **Execution discipline**: two-phase executor (Phase A renders to /tmp
  staging + verifies every documented projection with zero repo mutation,
  aborts on any deviation; Phase B merge-appends + copies + cleans). Phase A
  correctly aborted once on an executor-side pre-flight bug (staging
  `INDEX.jsonl` counted as a filename collision) with the repo untouched;
  re-run clean end-to-end.
- **QA gate (10 checks, 0 failures)**: git census = exactly 7 INDEX
  modified + 215 new ms PNGs, nothing else; INDEX prefix byte-verbatim vs
  HEAD; INDEX==tree per dir; full sha256+bytes rehash of every row file in
  the 7 dirs (legacy topical + v3, 538 files) + PNG IHDR dims on all 215 v3
  rows; side-prefixed naming + page-field consistency + cont↔base
  integrity; per-dir chains 1..N; v3 block page order non-decreasing;
  schema field-set parity vs the shipped Task-46 4PH0 v3 ms rows
  (row/render/question keysets, `tool` inside `render`); provenance
  `src.repo @d1453792ee`, `src.path <dir>/ms.pdf`, `source_pdf`
  sha256/bytes == manifest ms.pdf row, parsed paper/year/season fields; and
  `qp/` sides, the broken-CMap preserved dirs (2013-06, 2015-06 4PH0-1P)
  and the 4MA1 gold dir all untouched.
- **Visual spot checks 3/3**: family-B digit-stack crop (2013-06/1PR q10
  p17 — '1'/'0' and '(a'/')' stacked, label column fully inside the crop);
  deepest family-A miss (2014-06/1PR q6 p18, 7.3pt — continued-table first
  row with the 'Question number' header and left rule intact); 2018-01/1P
  q1 p4 (continued-table first row, label complete).

QA scripts: `scripts/mc_wave_exec.py` (two-phase executor),
`scripts/mc_wave_qa.py` (gate). Base `d1453792`; image commit `4f65366a`.

## Broken-CMap OCR route (Task 46 addendum 4, 2026-11-20)

Operator directive: *"Proceed"* (following the marker-chain wave ratification).
Scope: the broken-CMap QP queue — `2013-06/4PH0-1P`, `2015-06/4PH0-1P` (the
Task-46 refusal dispositions) plus `2013-06/4PH0-1PR` whose QP carries the
same defect (census: 3 broken covers; its QP was never separately
dispositioned) — 3 QPs total; `2015-06/4PH0-1PR` has no QP at all (DAM gap).
Route: per-dir root cause → instrumentation generalization → 4MA1 gold
re-proof → staging projections. **The 3-dir QP append wave (93 projected
rows) awaits operator ratification.**

Environment note: the sandbox restore between sessions had re-cloned the
repo with HEAD walked back to an old Task-37 commit; GitHub `main` was
verified authoritative at `f9933af6` (ls-remote), the working tree
recovered by a fresh sparse re-clone, and the shipped state re-verified
(addendum-3 tail present, 215 wave rows present, lib at `d1453792`).

### Per-dir root cause (reproduced, not inherited)

Every extracted token on these QPs is mojibake — covers AND bodies (cover
samples: `/A;`, `D.`, `$*/`; body footers 0 hits on every page vs 12 on the
healthy 2016-01 calibration dir; `qp_footer_structure` None; lib
`qp_markers` finds 1–3 fake markers and the DP chains reproduce the
recorded Task-46 refusal exactly: `[6]`, `[9]`, `[9]` — the "marker runs
[6] / [9]"). The embedded fonts' ToUnicode CMaps are corrupt while the
vector geometry (frames, rules — `qp_frame_rect`, body extents) and the
rasters are clean, so the pixel pipeline is sound and only the text source
is dead. OCR reads the real content (cover: "Pearson Edexcel … Physics …
Paper: 1P", with a consistent stylized-font '4'→'K' misread — hence
`ref_check='ratified'` per the WMA12-01 precedent).

### Route evidence (tesseract 5.5.0, read-only probes)

- **Gutter markers**: left-strip + zone-gated full-page OCR recover exactly
  the 14 true markers per dir — x≈42.7–43.4, y≈63.6 (q1 87.4) page-top
  first-row, height 7.92–8.16pt, ink fraction 0.415–0.65 (bold) — and
  nothing else in the frame-relative zone. 1..14 matches the shipped MS
  chain max (14) in all 3 dirs.
- **Footers**: full-page OCR line reconstruction recovers 14/14 numbered
  footers for both 2013 dirs and 13/14 for 2015-06 at 300dpi; the missed
  q13 footer ('(Total for Question 13 = 13 marks)') recovers at 400dpi —
  the producer therefore runs at 400dpi. Marks sum to exactly **120 marks
  per paper in all 3 dirs** (the shipped MS rows carry no marks on this
  template, so the 120-sum is the marks cross-check).

### Generalization (lib): `render_session(..., qp_text_source='ocr')`

Default `'pdf'` untouched — with no attachment every override returns
exactly the pre-OCR behavior. `'ocr'` attaches tesseract-derived text per
page (`ocr_doc_text`: 400dpi grayscale raster → TSV words in PDF-pt coords
with per-word ink fractions → y-grouped, x-sorted line texts) keyed by
page.xref; `words_of`/`spans_of`/`qp_footers`/`qp_footer_events` serve it
transparently (synthetic spans: size = height×1.4 — gutter digits
7.92–8.16pt → ~11.1–11.4 inside the 10.5–12.6 gate; font `'OCR-Bold'` at
ink ≥ 0.30 — the bold-face proxy, calibrated on the route evidence).
`page_view`'s rotation check now routes through `words_of` (default-
identical). Everything else is unchanged: frame-relative zone gates,
QP_MARKER_RE, DP 1..N, footer-structure run-max validation, whiteouts,
region cuts, ink bbox. Two producer guards found by staging: line words
must x-sort within the y-group (baseline jitter scrambled footer reading
order at v1) and footers may split across OCR line pairs (pair-join
fallback in the footer overrides).

### Proofs (all green)

- **4MA1 2020-06 1H gold A/B**: candidate lib render == frozen `d1453792`
  lib render byte-for-byte (59 rows, 0 diffs).
- **Shipped-dir inertness**: 2016-01/4PH0-1P QP side re-rendered under the
  candidate lib (default path) — 27 shipped rows, 0 mismatches
  (sha256/bytes/dims/page/kind/questions + file bytes).
- **Body extent**: modal == widest-family == `(42.39, 552.63)` on all 3
  broken QPs (the true rule family wins both modes here; wave renders use
  the ratified `'widest-family'` for template-family consistency).

### Staging projections (no repo mutation)

`ref_check='ratified'`, `body_extent_mode='widest-family'`,
`qp_text_source='ocr'`: **93 rows = 6 page + 87 crops** — 2013-06/1P
32 (2+30), 2013-06/1PR 30 (2+28), 2015-06/1P 31 (2+29); chains COMPLETE
1..14 in all 3; footer marks carried on the closing windows, sums 120/120/
120; visual checks 2/2 (q1 crop: gutter digit white-out, part markers
kept, no footer; q2 p5 cont: bottom cut above the recovered footer line).

### Proposed execution (on ratification)

3-dir QP append wave (93 projected rows), merge-append byte-verbatim — the
shipped MS sides and topical rows stay untouched — full QA gate (census,
prefix byte-verbatim vs HEAD, INDEX==tree, rehash+dims, naming/cont↔base,
chains 1..14, page order, schema parity vs shipped QP v3 rows, provenance
at the lib head, preserved-side checks), then docs close-out.

Base `f9933af6`.

## Ratification executed (Task 46 addendum 5, 2026-11-20)

Operator directive `ratify` 2026-11-20: the 3-dir QP append wave proposed at
the end of addendum 4 was executed per that proposal, on the two-phase
executor discipline (abort-before-mutation, zero repo change on any Phase A
failure).

### Execution (commit recorded below as the images commit)

Protocol exactly as proposed: `sides=('qp',)`, `ref_check='ratified'`,
`body_extent_mode='widest-family'`, `qp_text_source='ocr'`, provenance head
`c18c35096d` (the lib commit). Merge-append byte-verbatim (+93/-0) of the
staging INDEX lines into each live `images/INDEX.jsonl`, staging `qp/` PNGs
copied into the live `images/qp/`, staging rmtree'd. Row distribution
matching the addendum-4 staging projection exactly:

- `2013-06/4PH0-1P`: +32 rows (2 page + 30 crops), chain COMPLETE 1..14,
  footer marks sum 120 over 14 questions;
- `2013-06/4PH0-1PR`: +30 rows (2 page + 28 crops), chain COMPLETE 1..14,
  marks 120/14;
- `2015-06/4PH0-1P`: +31 rows (2 page + 29 crops), chain COMPLETE 1..14,
  marks 120/14.

Total **93 rows = 6 page + 87 crops**. Phase A additionally re-verified the
renders byte-identical against the addendum-4 proposal staging
(`/tmp/ocr_route/stage_*`, rendered at head `0000000000`): row-for-row
equality modulo `src.repo`, i.e. the PNG bytes and every recorded field are
reproduction-stable across runs.

### QA (10 gates, 0 failures, pre-push)

1. git census: exactly 3 `images/INDEX.jsonl` modified + 93 new
   `images/qp/*.png`, nothing else; 2. INDEX prefix byte-verbatim vs HEAD
   (`git show`), appended block contiguous and re-serializable (32/30/31);
   3. INDEX == tree per dir over the whole images tree (legacy + v3 ms +
   v3 qp); 4. full rehash of EVERY row file in the 3 dirs (legacy + shipped
   v3 ms 43/32/35 + new v3 qp) + PNG IHDR dims on all v3 rows; 5. v3 qp
   naming (`qp/qp_pNN.png` pages, `qp/qp_qNN_pNN[_cont].png` crops,
   page-field and cont-flag consistency, cont page >= base page); 6. chains
   1..14 + marks 120/14 per dir; 7. v3 qp block page order non-decreasing;
   8. schema parity vs shipped QP v3 reference 2016-01/4PH0-1P (27 rows):
   row/render keyset identity, question keysets restricted to the two
   attested variants (with/without `marks`); 9. provenance: `src.repo`
   `@c18c35096d`, `src.path` `<rel>/qp.pdf`, `paper_json`,
   `source_pdf` sha256/bytes == manifest `qp.pdf`, tool-string parity,
   parsed season/year/paper; 10. isolation: changes confined to the 3
   target dirs' `images/`, every `ms/` file untouched, 4MA1 gold untouched,
   total 93 rows.

### Visual spot checks (3/3)

`2013-06/1P` q1 crop (`qp_q01_p03.png`): gutter digit `1` white-out clean,
(a)/(b) + (i)/(ii) part markers kept, right-margin marks `(1)` per part,
no footer. `2015-06/1P` q2 p5 cont (`qp_q02_p05_cont.png`): bottom cut above
the recovered footer line, part markers and marks `(1)/(3)/(1)/(2)/(2)`
intact. Parity control: shipped `2016-01/4PH0-1P` `qp_q02_p05_cont.png`
shows the identical top frame-corner arc remnant — the trim-v3 standard
form, confirming the OCR-route crops match the shipped healthy-text
convention.

### Disposition

The Task-44 broken-CMap refusal (2013-06/1P, 2013-06/1PR, 2015-06/1P QP
sides) is fully discharged: both QP sides of the two preserved dirs and the
QP side of the marker-chain wave dir now carry v3 rows produced from the
OCR text source, behind the unchanged zone/DP/footer-structure gates. The
4PH0 legacy refusal queue is now empty in full (marker-chain MS queue
cleared at addendum 3; broken-CMap QP queue cleared here). Remaining open
items: none under Task 46.

Base `c18c3509`.

## Scan-QP OCR route (Task 46 addendum 6, 2026-11-20)

Operator directive `option 2` 2026-11-20: extend the broken-CMap OCR
mechanism to the route the Task-44 disposition left open — the pure-scan
QP of `2019-06/WMA12-01` (MS side shipped trim-v3 at addendum 3's family;
QP refused). Same discipline as addendum 4: per-dir forensics, lib
generalization behind an opt-in, gold/shipped re-proofs, staging — wave
execution awaits operator ratification.

### Per-dir forensics (all reproduced on the frozen lib, no mutation)

The Task-44 characterization holds exactly: 11 pages, **zero vector
drawings on every page**, text layer = 3 words/page (`PMT` stamps; 33
total), one full-page raster per page (1190x1684 px on 595x842 pt ==
**~144 dpi native**). Page anatomy (raster-measured at 150 dpi, identical
on all 10 body pages p2..p11): the printed frame survives as raster ink —
vertical strokes at x 36.0-36.5 (left), 523.7-524.2 (the Leave-blank
separator, inside the frame), 558.2-558.7 (right); top edge y=36.0;
side strokes run to y=792.0; synthesized frame rect **(36.0, 36.0, 558.7,
792.0)**. The 'Leave blank' column sits between separator and right
stroke; the DO-NOT-WRITE hatch strip (OCR junk words at x~574) and the
PMT stamps live outside the frame. p2 carries the header 'Answer all
questions. Write your answers in the spaces provided.' (y 62.8-72); p3+
are headerless, content starting at y~62.6. Structure: one question per
page — gutter markers `1.`..`10.` on p2..p11 (OCR sizes 11.59-12.10,
inside the 10.5-12.6 gate; x0 54.4-55.8 inside the frame-relative zone).
**The paper is footerless**: visual band inspection (p2/p9/p11 at 2x)
shows no '(Total N marks)' lines — unlike the same-family text sibling
2021-10/WMA11-01, whose anonymous footers sit at y0=765.2, x 426-505.5
carrying marks 5,5,6,5,8,10,10,10,9,7. Marks print only as per-part
`(N)` annotations at x 493-506.5.

Refusal reproduction (frozen lib `b869f1bb`): `ref_check='text'` ->
`page-1/2 text does not carry the paper reference` (the Task-44 recorded
class; the OCR cover line recovers 'Paper Reference WMA12/01' — printed
on p1 y~189 — corroborating the ratified identification, but the check
reads the raw layer so `ref_check='ratified'` remains the mechanism);
`ref_check='ratified'` -> `body extent not derivable` (markers 0 under
the Bold gate: the scan's printed gutter digits are regular weight, OCR
ink 0.208-0.341 straddling the 4PH0-calibrated 0.30 proxy — only 2/10
pass; and the frameless sweep fallback would amputate the stems anyway:
its fixed 100 pt band starts below the question text, sweep_top
100.5-101.4 vs stem y0 62.6-90.7).

### Generalization (lib): `render_session(..., qp_scan='raster')`

Opt-in (with `qp_text_source='ocr'`, asserted; default `'off'`
byte-identical). `scan_frame_rect` synthesizes the page frame from the
raster (outermost vertical stroke pair, dark<200 runs >400 pt at 150 dpi,
cached per page.xref, detached after render) and threads through
`qp_sweep_bounds`/`qp_markers`/`qp_body_extent_all` wherever the vector
frame is absent: sweep takes the frame path (PMT above, barcode band
below -> regions start at marker-8, stems intact, barcode excluded);
body extent = the synthesized frames' x-span vote **(36.0, 558.7)** —
the shipped text-template semantics, matching the sibling's vector modal
**(36.37, 559.28)** within 0.6 pt (dotted answer rules are deliberately
not voted on rasters: their faint ink merges with the frame strokes in
per-row first/last measures); the marker Bold requirement is waived in
scan mode — zone/size/regex/DP gates unchanged (on the route dir they
admit exactly the 1..10 chain, zero false candidates; junk fails size or
window). Footerless open-question semantics: in scan mode a DIFFERENT
question's marker terminates the open question at the previous page's
end (route evidence: one question per page; the strip above every marker
carries only frame/'Leave blank' furniture) — without it, footerless
templates sprout furniture-only cont strips on every later page.

### Proofs (all green)

- **4MA1 2020-06 1H gold A/B**: candidate lib == frozen `b869f1bb` lib,
  default params, both sides — 60 files, 0 diffs (byte-for-byte).
- **Sibling 2021-10/WMA11-01 QP** (text QP, same template family):
  re-rendered at its shipped head `06cec79867` — 32 rows byte-identical
  (rows + PNG hashes).
- **WMA12-01 MS side**: re-rendered at its shipped head `9ee54268ba` —
  35 rows byte-identical.
- **4PH0 2013-06/4PH0-1P QP** (broken-CMap OCR route, scan flag off):
  re-rendered at its shipped head `c18c35096d` — 32 rows byte-identical.

### Staging projections (no repo mutation)

`ref_check='ratified'`, `qp_text_source='ocr'`, `qp_scan='raster'`,
default `modal` extent: **11 rows = 1 page + 10 crops** — `qp_p01.png`
(cover) + `qp_q01_p02.png`..`qp_q10_p11.png` (one question per page);
chain COMPLETE 1..10; no cont rows; no marks (footerless template —
nothing to recover; the printed per-part marks are inside the crops).
Crop dims 1112 px wide (the sibling's 1114 px class; ink bbox between
the frame strokes) x 1490-1563 px tall. Visual checks 3/3: q1 (gutter
white-out, header excluded, stem intact from the first line, part
markers + `(2)` marks kept, frame strokes as shipped); q2 (stem intact,
'blank' top-right sliver == the shipped sibling crop's own form);
sibling crop parity control.

### Proposed execution (on ratification)

1-dir QP append wave (11 projected rows), merge-append byte-verbatim —
the shipped MS side stays untouched — full QA gate (census 1 INDEX + 11
PNG, prefix byte-verbatim vs HEAD, INDEX==tree, rehash+dims, naming,
chain 1..10 + page=q+1 mapping, v3 block page order, schema parity vs
shipped QP v3 rows — the no-marks keyset is attested in the shipped
reference, provenance at the lib head, isolation: MS side + gold + all
other dirs untouched), then docs close-out.

Quality disclosure: the scan's native resolution is ~144 dpi, so the
150 dpi crops are ~1:1 with the scan — softer than the vector-rendered
sibling crops; accepted as the only recoverable signal for this dir.
Sandbox note: a mid-session rebuild wiped /tmp and the clone; the repo
was re-fetched to `b869f1bb` (blob:none, tree-only delta) and the needed
cones re-materialized before forensics resumed.

Base `b869f1bb`.

## Ratification executed (Task 46 addendum 6, 2026-11-20)

Operator directive: *"ratify"*. The 1-dir QP append wave of the pure-scan
2019-06/WMA12-01 route executed exactly per the proposed execution above
(`ref_check='ratified'`, `body_extent_mode='modal'`, `qp_text_source='ocr'`,
`qp_scan='raster'` at the lib head `86e49759e2`, `sides=('qp',)`): 11 rows
appended merge-append byte-verbatim (+11/-0) at the images commit
`36b67aff` — 1 page (`qp_p01` cover) + 10 crops (q1..q10 on p2..p11, one
question per page); chain COMPLETE 1..10; footerless 2019 template — no
conts, no marks, question keyset {bbox,cont,q,trim}; crop dims
1112x1490-1563 exactly as staged.

Phase A re-verified the execution renders byte-identical vs the ratified
staging (row-for-row equality modulo `src.repo`, PNG bytes
reproduction-stable). QA gate 10 checks, 0 failures: git census (1 INDEX
+ 11 PNG, confined to the dir), INDEX prefix byte-verbatim vs HEAD,
INDEX==tree (46 rows), full rehash of the shipped v3 ms 35 rows + the new
v3 qp rows incl. PNG dims, naming/page-field (page == q+1), chain 1..10,
qp block page order, schema parity vs the shipped ms rows + the sibling
2021-10/WMA11-01 qp attestation (31 crops; the no-marks keyset attested),
provenance (src.repo @86e49759e2, src.path, paper_json, source_pdf
sha256/bytes vs the on-disk qp.pdf, tool/paper_ref/parsed parity),
isolation (ms/ byte-verbatim, gold untouched, no changes outside the
target dir).

Visual checks on the fresh staging: the cover re-confirms every Task-44
identification field (WMA12/01, Tue 18 Jun 2019, Pure Mathematics P2,
P62721A) and prints "There are 10 questions in this question paper.
The total mark for this paper is 75" — independent corroboration of the
1..10 chain; the printed gutter markers '1.'..'10.' were rendered
straight from the source pages at the OCR-detected coordinates (real
ink, regular weight — the scan-mode Bold waiver) and the emitted crops
carry the shipped convention's question-number white-out (the sibling
crop's left-strip structure is identical: frame stroke + body text, no
gutter digit); the edge strips contain only the 2 px frame strokes
(cols 11-12 / 1099-1100, pixel-stable across all 10 crops).

Executor notes: (1) a second mid-session sandbox rebuild restored the
clone stale (2026-10-25 state); the repo was re-fetched to `86e49759`
(blob:none) and the needed cones re-materialized, and all five route
proofs plus the staging render were re-run green on the restored tree
before execution. (2) The two-phase executor aborted once at a Phase B
checker bug (the post-append tree expectation omitted the 35 shipped ms
files) — the append and PNG copies themselves verified byte-exact in
the same run; the check was fixed and the authoritative 10-gate QA then
validated the full post-condition from scratch.

Disposition: the Task-44 WMA12-01 QP refusal (pure scan, paper-ref
class) is fully discharged; the OCR-route operator decision is closed;
2019-06/WMA12-01 is fully imaged on both sides. The 2026-11-02 lane
counts stand (289/291 dirs trim-v3, 290/291 imaged) — the single
remaining gap stays 2022-01/WFM01-01 (source defect: the archived MS is
missing its q9 rows; needs a replacement PDF, not a renderer change).

Base `86e49759`.

## MS replacement: wrong-unit root cause + official swap (Task 46 addendum 7, 2026-11-20)

Operator directives: *"Serach online for 2022-01/WFM01-01 MS PDF"* then
*"ratify"* (same day, the swap + forensics scope; the images append wave
stays a separate decision).

### The deeper finding (forensics, frozen lib untouched)

The Task-46 record ("the archived MS ends at q8(e) Way 2 on p21 of 21;
the MS's q9 rows are absent") was a symptom, not the disease. Re-forensics
against the swap candidates proved the wave-8 Paperlords MS (sha
5a568d17..., 607,465 B, 21 pp, DocTitle "January 2008", Author "yilmaz_c",
Acrobat PDFMaker 21 for Word, created 2022-02-14) is the WRONG UNIT's
mark scheme:

- its body is the January 2022 WFM03 (F3) MS: plain-English page
  signatures on p4/p7/p9/p14/p15/p18 are identical to the healthy
  sibling 2022-01/WFM03-01/ms.pdf (q1 cosh 4x expansion, q3 arsech,
  q6 e^x sin^n reduction, q8 conic/polar x = 12cos(theta)/(4+5sin(theta))),
  behind a cover page that prints "Further Pure Mathematics F1 (WFM01)"
  (p1 replaced / Word re-export; p20-21 pagination drifts vs the WFM03
  copy while p2/p3/p7/p11/p15-p18 extract identically);
- WFM03-01 itself is healthy: its QP prints 8 questions totalling 75,
  matching its own F3-cover MS q1..q8 — no action needed there;
- the dir's QP is genuine WFM01/01: the cover PRINTS "Paper reference
  WFM01/01 — Further Pure Mathematics F1" and pdftotext recovers it
  (contradicting the manifest identification note "no text layer / CMap
  issue" — the rank-3 identification can be upgraded on this printed
  evidence; the ratified attribution itself stands, being
  content-independent of the MS defect); 9 questions, per-question
  totals 5+8+5+8+8+8+9+10+14 = 75, F1 content (q1 det M, q2 |z1| and
  z1/z2, q4 roots 4±3i, q5 rotation 60 deg, q6 alpha+beta, q7 normal
  4x-9y+65=0, q8 f(x) interpolation table, q9 induction
  sum r^3 = n^2(n+1)^2/4).

### The replacement (search + verification)

Official Pearson CDN, same 2022-03-03 publishing batch as the
already-ratified ER: `WFM01_01_rms_20220303.pdf` — sha256
`a7848d9304cd2bc51f2bbde0f5ed2e7320fbe93595dc42ff60b7fbab97ee03a6`,
511,421 B, 22 pp, DocTitle "Mark Scheme - Unit 1 (WFM01) - January 2022",
created 2022-03-08. Mirrors: SaveMyExams CDN byte-identical (same
sha256); PMT recompressed (same content, same creation date/producer).
Content parity vs the dir QP verified on q1/q2/q4/q6/q7/q8/q9 (det M,
complex division, roots 4±3i, alpha+beta = -5/A and -12/A, the normal
4x-9y+65=0, the f(x) table, the induction scheme ending "(14 marks)");
the guidance page states "The total number of marks for the paper is 75".

### Swap executed (operator "ratify", 2026-11-20)

`2022-01/WFM01-01/ms.pdf` replaced with the official PDF; the manifest
mark-scheme entry re-sourced `official-board-site` (new sha256/size/
original_filename + a full-provenance note recording the wrong-unit root
cause and the mirrors); YAML re-parsed; manifest<->disk sha/bytes
equality asserted; qp.pdf/er.pdf/identification/operator_ratification
untouched.

### Staging projection (render forensics, lib 86e49759e2 frozen)

`render_session(sides=('ms',), ref_check='text')` — the official cover
carries the paper reference in its text layer, so the frozen-standard
text check passes with no 'ratified' bypass. 30 rows = 7 page (p1 cover,
p2-3 board boilerplate, p4-7 general marking instructions) + 23
question-crop = 9 base (q1 p8, q2 p9, q3 p11, q4 p12, q5 p14, q6 p16,
q7 p17, q8 p18, q9 p20 — the official template restarts its
"Question | Scheme | Marks" table per question) + 14 cont: 8 are the
~60 px header strips above each new question's first block (the same
strip class the shipped dirs carry, e.g. WMA12-01 `q2_p10_cont`
bbox [0.0, 73.4]); 5 are real mid-question tails q2_p10 / q4_p13 /
q5_p15 / q8_p19 / q9_p21 bbox [0.0, 839.9]; 1 trailing `q9_p22_cont`
594x60 = the p22 Pearson copyright line (the shipped trailing-cont
precedent: WMA12-01 `q10_p26_cont`, 2023-01 WFM01-01 `q9_p25_cont`).
Chain COMPLETE 1..9 (fused part labels '9(a)' etc. via the ratified
grammar); question keyset {bbox,cont,q,trim} (no marks — the shipped MS
keysets); this template prints its totals as "(Total N marks)" so
ms_total_rows' bare-word x>600 anchor does not fire — block bottoms
still resolve by the last-inked-row rule; crop widths 1056 on
1241x1754 pages; under-render guard green (9/9 emitted).

Inertness proofs at the same head: re-render 2019-06/WMA12-01 ms = 35
rows byte-identical vs shipped (file/page/sha256/bytes/width/height/
kind); 2021-10/WMA11-01 qp = 32 rows byte-identical. Reproduction:
rendering the swapped repo ms.pdf re-emits the staging INDEX
byte-identical.

Visual checks (4 crops read): cover identification fields clean
("Mark Scheme (Results) January 2022 ... F1 (WFM01/01)"); the q1 base
crop = full table + Notes rows with the Q-number cell and marks column
kept; the q9 base crop = the complete recovered induction scheme 9(a)
B1/M1/M1/A1/A1 (5), 9(b) B1/M1/M1/A1 (4), 9(c) start; the q1_p09 cont =
the "Question | Scheme | Marks" header strip (shipped-strip parity).

### Proposed append-wave execution (awaits operator ratify)

1-dir MS placement wave into the imageless dir: create
`images/INDEX.jsonl` (30 rows, staging INDEX byte-verbatim) +
`images/ms/` (30 PNGs) from the staging tree at head `86e49759e2`
(src.repo `syllabai-pastpapers@86e49759e2`; source_pdf sha256
`a7848d93...`/511421 B vs the on-disk ms.pdf), single images commit,
then the 10-gate QA (census, INDEX==tree, full rehash + dims,
naming/page-field, chain 1..9, page order, schema parity vs the shipped
WMA12-01 ms rows (no-marks keyset) + the shipped 2023-01 WFM01-01 ms
attestation, provenance, isolation vs qp.pdf/er.pdf/manifest/other
dirs). The QP side remains a separate candidate wave (its own per-dir
forensics pending; the docs qp-only option stands).

Base `86e49759`.

## MS append wave executed: 2022-01/WFM01-01 images (Task 46 addendum 8, 2026-11-20)

Operator directive: *"Execute"* (2026-11-20, ratifying the addendum-7
proposed 1-dir MS append wave; the QP side stays a separate candidate).

### Placement (two-phase executor, mutation confined to the lane)

Created `2022-01/WFM01-01/images/INDEX.jsonl` (30 rows, staging INDEX
byte-verbatim, sha-equal to the staging tree) + `images/ms/` (30 PNGs)
from the staging tree at lib head `86e49759e2`; single images commit
(`e61d25d1`); source_pdf provenance chain manifest == disk ms.pdf ==
INDEX `a7848d93...`/511,421 B (the `b8dba8ba` official swap). 30 rows =
7 page + 23 question-crops = 9 base + 8 header-strip conts + 5 real
conts + 1 trailing copyright cont (`q9_p22_cont` 594x60); chain COMPLETE
1..9 (bases q1 p8, q2 p9, q3 p11, q4 p12, q5 p14, q6 p16, q7 p17, q8
p18, q9 p20); no-marks keyset {bbox,cont,q,trim}; crop widths 1056 on
1241x1754 pages; render_kind 'question-crop' / 'page', parsed.question
str digits / null — all per the shipped conventions.

### QA (gate-by-gate, 0 failures)

Two-phase executor aborted-on-first-bug with zero mutation on 4
probe-gate fixes (render_kind convention, parsed.question str type, two
probe-script typos, zero-padded attestation pattern), then re-ran clean;
the 10-gate QA passed with 0 failures: git census (1 INDEX + 30 png
confined to the dir), INDEX byte-verbatim vs staging + INDEX==tree (30
rows), full rehash + dims (30/30 sha256+bytes+width+height),
naming/page-field + cont/base integrity, chain 1..9 (base pages
8/9/11/12/14/16/17/18/20), ms block page order monotonic, schema parity
vs shipped WMA12-01 ms rows (no-marks keyset) + shipped 2023-01
WFM01-01 `q9_p25_cont` trailing-cont attestation, provenance
(src.repo `syllabai-pastpapers@86e49759e2`; source_pdf sha256/bytes ==
disk == manifest), isolation (qp.pdf/er.pdf/manifest.yaml
byte-identical vs HEAD; reference INDEXes untouched; untracked set =
31 lane-images files only).

Visual spot checks 3/3: the cover identification fields ("Mark Scheme
(Results) January 2022 — Further Pure Mathematics F1 (WFM01/01)"), the
q1 base crop (det M table + Notes rows, Q-number cell and marks column
kept), the q9 base crop (the complete recovered induction scheme 9(a)
B1/M1/M1/A1/A1 (5) + 9(b) B1/M1/M1/A1 (4) + 9(c) start).

### Status

2022-01/WFM01-01 MS side is now imaged — the lane wave-8 defect (q9
rows absent / MS run max 8 vs QP expected 9) is fully discharged.
Remaining candidates: the dir's QP side (separate candidate wave; its
own per-dir forensics pending) and the lane-wide QP-only option.

Base `86e49759`.

## QP-side forensics + staging projection: 2022-01/WFM01-01 (Task 46 addendum 9, 2026-11-21)

Operator directive: *"proceed"* (2026-11-21, the addendum-8 next
candidate: the dir's QP side; the lane-wide QP-only option stays open).

### Forensics (frozen lib untouched)

The dir QP is the genuine InDesign-produced WFM01/01 (P71099A, created
2021-06-01, 36 pp): the cover PRINTS "Paper reference WFM01/01 —
Further Pure Mathematics F1" and pdftotext recovers it on p1 (the
addendum-7 upgrade note stands; the manifest identification note "no
text layer / CMap issue" is wrong for this source — every page
extracts, 298-word cover and 43-52-word continuation pages; the
identification-note upgrade belongs to a separate manifest decision).
Structure: 9 questions in per-question page blocks with "Leave blank /
Question N continued" continuation pages — q1 p2(+p3), q2 p4(+p5-7),
q3 p8(+p9-11), q4 p12(+p13-15), q5 p16(+p17-19), q6 p20(+p21-23),
q7 p24(+p25-27), q8 p28(+p29-31), q9 p32(+p33-36); per-question totals
"(Total for Question N is M marks)" print at each block end
(p3/p7/p11/p15/p19/p23/p27/p31/p36) — the footered 2022 template
(vs the footerless 2019 WMA12-01 template).

### Staging projection (render_session sides=('qp',), ref_check='text',
all other frozen defaults; lib 86e49759e2)

ref_check='text' passes on the printed cover reference (no 'ratified'
bypass). 36 rows = 1 page (qp_p01 cover 1241x1754) + 35 question-crops
= 9 base (q1 p2, q2 p4, q3 p8, q4 p12, q5 p16, q6 p20, q7 p24, q8 p28,
q9 p32) + 26 cont (1/3/3/3/3/3/3/3/4 per q); chain COMPLETE 1..9;
under-render guard green. Marks recorded on each block's last cont:
5/8/5/8/8/8/9/10/14, sum 75 == the cover's "total mark for this paper
is 75" == the MS-side 75. Keyset parity vs the shipped 2023-01/WFM01-01
qp rows (same footered template family): base {bbox,cont,q,trim},
total-carrying conts {bbox,cont,q,trim,marks}. Crop band 1113 px (this
source prints its 'Leave blank'/Q2 gutter INSIDE the ink band, vs the
2023-01 sibling's 1087 band — per-paper ink extents; the frozen lib
reproduces both byte-identically); heights 1472-1589. Reproduction: two
independent render runs emit the staging INDEX byte-identical.
Inertness proofs at the same head: re-render 2023-01/WFM01-01 qp = 32
rows byte-identical vs shipped; 2021-10/WMA11-01 qp = 32 rows
byte-identical; 2019-06/WMA12-01 ms = 35 rows byte-identical.
Visual checks (4 crops read): cover identification fields clean
(WFM01/01, Further Pure Mathematics F1, "There are 9 questions ... The
total mark for this paper is 75", P71099A); q1 base = matrix M + "(5)"
+ answer rules with the gutter-marker white-out; q2_p07_cont =
"Question 2 continued" + rules + the Leave-blank/Q2 gutter band
(marks=8 recorded, total-line pixels excluded per the shipped
convention); q9 base = the induction scheme (a) 5 + (b) 4 + (c) 5,
content-parity with the shipped MS q9 rows.

### Proposed append-wave execution (awaits operator ratify)

1-dir QP placement wave into the dir that now carries the shipped MS
images: merge-append 36 qp rows to `images/INDEX.jsonl` (byte-verbatim
after the 30 shipped ms rows) + `images/qp/` (36 PNGs) from the staging
tree at head `86e49759e2` (src.repo `syllabai-pastpapers@86e49759e2`;
source_pdf sha256 `b0f64505...`/1,028,971 B vs the on-disk qp.pdf),
single images commit, then the 10-gate QA (census, INDEX prefix
byte-verbatim vs HEAD + INDEX==tree 66 rows, full rehash + dims on the
36 new rows, naming/page-field, chain 1..9, qp block page order,
schema parity vs the shipped 2023-01/WFM01-01 qp rows + the 2021-10
WMA11-01 qp attestation, provenance, isolation vs ms/ + er.pdf/
manifest/other dirs). The manifest identification-note upgrade stays a
separate candidate.

Base `86e49759`.

## QP append-wave execution: 2022-01/WFM01-01 (Task 46 addendum 10, 2026-11-21)

Operator directive: *"ratify"* (2026-11-21) of the addendum-9 placement
proposal. Execution record — note the sandbox recycled between the
proposal and this ratify; recovery and full re-proof were performed
before any placement.

### Recovery and staging re-proof (pre-placement, zero repo mutation)

- Repo recovered to origin/main = `4fb19292` (addendum 9) after the
  recycle reset the checkout to a stale pre-Task-46 HEAD; sparse
  checkout re-armed (no-cone).
- The `/tmp` staging tree from the proposal session did not survive the
  recycle; staging was REBUILT from the frozen lib
  (`scripts/pp_2121_trim_lib.py` verified blob-identical between
  origin/main and `86e49759e2`) with sides=('qp',), ref_check='text'
  passing on the printed cover: staging QA 43 passes / 0 failures,
  reproducing every addendum-9 invariant (36 rows = 1 page + 35 crops;
  chain COMPLETE 1..9; bases p2/p4/p8/p12/p16/p20/p24/p28/p32 + 26
  conts; marks 5/8/5/8/8/8/9/10/14 sum 75 on the block-last conts;
  keyset parity vs the shipped 2023-01 qp rows; crop band 1113, heights
  1472-1589) and the three sibling inertness proofs (2023-01/WFM01-01
  qp 32 + 2021-10/WMA11-01 qp 32 + 2019-06/WMA12-01 ms 35 rows
  byte-identical vs shipped). The durable staging backup now lives
  outside the repo (`wfm01_qp_stage_backup/`) so a future recycle
  cannot lose it again. Visual spot checks on the rebuilt staging 3/3
  (cover identification fields incl. the printed "WFM01/01" paper
  reference + "total mark for this paper is 75" + P71099A; q1 base =
  matrix M + "(5)"; q9 block-end cont = "Question 9 continued" +
  Leave-blank gutter + Q9 footer).

### Placement (two-phase executor `wfm01_qp_append_wave.py`)

- Phase A (staging forensics, zero mutation): 0 failures first run —
  census 36 = 1 page + 9 base + 26 cont; INDEX==tree; full rehash+dims;
  naming/page-field qp_pNN/qp_qNN_pNN[_cont]; chain 1..9 with exact
  block pages; page order monotonic; marks once-per-question on each
  block's last cont; schema parity (top-level + base/cont entry
  keysets) vs the shipped 2023-01/WFM01-01 qp rows; provenance
  b0f64505/1,028,971 with manifest == disk qp.pdf == INDEX source_pdf,
  src.repo @86e49759e2, src.paper_json
  wave2121_trim/2022-01_WFM01-01/paper.json; repo invariants (HEAD
  4fb19292, lib-base ancestor, lane images/ = HEAD INDEX 30 rows +
  30 ms PNGs byte-identical).
- Phase B (placement): `images/INDEX.jsonl` merge-appended
  byte-verbatim (HEAD's 30 ms lines + 36 staging qp lines, diff +36/-0,
  66 rows, kinds 30 ms + 36 qp) + `images/qp/` 36 PNGs; placed-tree QA
  green (INDEX bytes == HEAD prefix + staging suffix; full rehash of
  the 36 placed PNGs; the 30 ms PNGs re-verified byte-identical vs
  HEAD blobs); isolation green (only tracked change =
  images/INDEX.jsonl; untracked confined to images/qp/ 36 files;
  qp.pdf/er.pdf/manifest.yaml and the 2019-06/WMA12-01 +
  2023-01/WFM01-01 reference INDEXes byte-identical vs HEAD); git add
  36 adds + 1 modify; images commit `afc21e6d` on top of `4fb19292`;
  QA gate 10 checks 0 failures.

Status: 2022-01/WFM01-01 QP side imaged — the dir is complete at 66
rows (qp 36 + ms 30), the wave-8 defect now discharged on both sides.
Remaining dir candidate: the manifest identification-note upgrade (the
"no text layer" claim is wrong for this InDesign source) — a separate
manifest-fix decision, not an images wave. Lane-wide QP-only option
unchanged.

Base `86e49759`.

## Manifest identification-note upgrade: proposal (Task 46 addendum 11, 2026-11-21)

Operator directive: *"Manifest identification-note upgrade"* (2026-11-21)
of the addendum-10 remaining candidate. Zero-mutation forensics plus an
exact two-line diff proposal, **awaiting operator ratify** — the lane
`manifest.yaml` is untouched in this phase; this docs addendum is the
only commit.

### Sandbox recovery (pre-forensics, third recycle)

- The checkout was rolled back to a stale pre-Task-46 HEAD (`ab92cee6`,
  Task-37 era) with sparse-checkout lost, ~55k ghost-staged deletions and
  the local `origin/main` ref rolled back with it — a deeper rollback than
  the addendum-10 recycle.
- Recovery per the established recipe: the six sparse patterns re-armed
  (no-cone), `git fetch` (`ab92cee6..2f508129 main`), `git reset --hard
  origin/main`. Post-recovery: HEAD == origin/main == `2f508129`, worktree
  clean, lane re-verified (INDEX 66 rows, images/qp 36 + images/ms 30
  PNGs, qp/ms/er PDFs present). Nothing was lost — the tip was pushed
  before the recycle.

### Forensics (script `scripts/wfm01_manifest_forensics.py` — reads only, 22 checks, 0 fail)

- Provenance gate: manifest sha256/size_bytes == disk for all three
  materials — qp.pdf `b0f64505...`/1,028,971 B, ms.pdf `a7848d93...`/
  511,421 B, er.pdf `4960b33f...`/332,943 B.
- QP cover text layer: `pdftotext` p1 recovers the printed **"Paper
  reference WFM01/01"**, the unit title **"Further Pure Mathematics F1"**,
  "are 9 questions in this question paper. The total mark for this paper
  is 75", and the InDesign product code **P71099**; `pdffonts` shows an
  embedded font table with ToUnicode maps (no CMap defect); all 36 pages
  extract (p2 = the q1 base, "Leave blank … 1. M = [3x 7; 4x+1 2−x] …
  determinant …").
- **VERDICT claim-A**: the wave-8 identification note "cover does not
  expose a readable paper reference (no text layer / CMap issue)" is
  **FALSE** for this source — identity (unit + paper number) is
  print-verifiable from the QP cover itself, consistent with
  `printed_references_seen: [WFM01/01]`.
- **VERDICT claim-B**: `series.printed` "(not printed on cover; session
  from source catalog)" is **TRUE** — "January" is absent from the cover
  text (the only 2022 on p1 is the copyright line "©2022 Pearson
  Education Ltd."), so `series.printed` / `series.source:
  catalog_fallback` stay unchanged.
- Official companions corroborate the session: ms.pdf p1 prints "Mark
  Scheme (Results) January 2022 … Further Pure Mathematics F1
  (WFM01/01)"; er.pdf p1 prints "January 2022 … (WFM01/01)".
- Rank-scale precedent (AUDIT-2026-09-12): rank 0 = full print
  verification including session (the lane's 2019-06/WMA12-01 and
  2021-10/WMA11-01 — both session-printed, both rank 0); **rank 1 =
  "printed ref via text layer"** (AUDIT wave-10/11 identity class list);
  rank 2/3 = scan covers / partner inference; rank 5 = date_rule. This
  dir (ref printed + extractable, session catalog-fallback) is the
  rank-1 class.
- Addendum-7 pre-authorization stands: "the rank-3 identification can be
  upgraded on this printed evidence; the ratified attribution itself
  stands, being content-independent of the MS defect".
- Sibling finding (evidence only, **out of scope**): 2023-01/WFM01-01
  carries the identical wave-8 note, and its QP cover likewise prints
  "WFM01/01" extractably ("January" absent there too, so its
  `series.printed` stays) — a separate sibling manifest-fix candidate
  for a future directive.

### Proposed diff (2022-01/WFM01-01/manifest.yaml — surgical, two lines)

1. `identification.confidence_rank: 3` → `identification.confidence_rank: 1`
2. `identification.notes[0]` replaced wholesale (old line preserved
   verbatim below and in git history; `operator_ratification` untouched
   — historical record):

   old:

   ```
   - no printed session; catalog session Jan 2022 cover does not expose a readable paper reference (no text layer / CMap issue); identity (unit + paper number) taken from the Paperlords source listing for this file; corroborated by the unit->code mapping established for 2019+ sessions (e.g. Paperlords U1..U6 == WBI11..16) and by sibling print-verified files in the same session; rank 3
   ```

   new:

   ```
   - identification upgraded (Task-46 addendum 11, 2026-11-21, forensic re-read of the QP cover text layer; supersedes the wave-8 reading that this cover "does not expose a readable paper reference (no text layer / CMap issue)") — the QP cover PRINTS Paper reference WFM01/01 and unit title Further Pure Mathematics F1 in a fully extractable text layer (pdftotext p1 recovers both, embedded fonts carry ToUnicode maps, all 36 pages extract — no CMap defect in this InDesign source P71099A), so identity (unit + paper number) is print-verified from the QP cover itself and confidence_rank upgrades 3 -> 1 (printed ref via text layer, the AUDIT rank-1 class) on the addendum-7 pre-authorization; the operator ratification of 2026-09-15 stands unchanged as content-independent of the wave-8 MS defect; session remains NOT printed on the QP cover (the only 2022 on p1 is the copyright line 2022 Pearson Education Ltd.) so series.printed stays catalog-based, corroborated by the official companions ms.pdf and er.pdf (both covers print January 2022 with WFM01/01); methods unchanged
   ```

Everything else byte-verbatim: `materials[]` provenance (all three
sha256/size_bytes), `operator_ratification` (historical decision record),
`series`, `ingestion`, `identification.methods` (pdf_text +
partner_inference — both remain true statements; the note explains the
upgrade). Unique anchors verified: `confidence_rank: 3` ×1 and the full
old notes line ×1 — the "no text layer" substring also occurs in the
historical `operator_ratification.scope`, so the patch anchors the full
line and never the substring.

### Phase-B plan (executor `wfm01_manifest_note_fix.py`, on operator "ratify")

Surgical byte-level replacement (no YAML re-dump), then a QA gate adapted
from the 10-gate discipline:

1. pre-mutation repo invariants — HEAD == origin/main, worktree clean,
   expected base;
2. both anchors byte-exact and unique before edit;
3. post-edit `yaml.safe_load` parses; field-level semantic diff vs the
   pre-edit parse shows exactly the two intended changes and every other
   scalar equal;
4. provenance re-proof — manifest sha256/size_bytes == fresh disk rehash
   for all three PDFs;
5. the new note parses as a single plain-scalar list item (no ": "
   breakage);
6. isolation — `git status` shows `manifest.yaml` as the only tracked
   change; qp.pdf/er.pdf/images/** byte-identical vs HEAD;
7. lane INDEX still 66 rows, untouched;
8. single manifest-fix commit (house message) + docs addendum 12 record;
9. push, origin/main == new HEAD.

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (forensics reads only).

Base `2f508129`.

## Manifest identification-note upgrade: execution (Task 46 addendum 12, 2026-11-21)

Operator directive: *"ratify"* (2026-11-21) of the addendum-11 proposal.
Execution record.

### Phase B (executor `scripts/wfm01_manifest_note_fix.py`)

- First run aborted pre-mutation on one probe (first-fail-stop, tree
  untouched): the docs↔manifest cross-proof compared the addendum-11
  fenced block including its YAML "- " list-dash prefix while the
  manifest scalar excludes it. Stripped, the blocks cross-proof
  byte-exact — old block == `notes[0]` (382 chars), new block == the
  ratified 1,072-char note used as the single source of truth for the
  patch text.
- Second run: **16 checks, 0 fail** — pre-mutation invariants (HEAD ==
  origin/main == `d8b41678`, worktree clean); both anchors byte-exact ×1
  (the full notes line anchored, never the "no text layer" substring —
  the substring also occurs in the untouched historical
  `operator_ratification.scope`); surgical byte replacement (no YAML
  re-dump), `manifest.yaml` 4,971 → 5,665 bytes; field-level semantic
  diff vs the pre-edit parse == exactly {identification.confidence_rank,
  identification.notes} with every other scalar equal (materials
  provenance, series, ingestion, methods, operator_ratification all
  byte-verbatim); notes single plain scalar (no ": " breakage);
  provenance re-proof manifest sha/bytes == fresh disk rehash (qp
  `b0f64505`/1,028,971 + ms `a7848d93`/511,421 + er `4960b33f`/332,943);
  isolation `git status` == single " M manifest.yaml" and `diff
  --name-only HEAD` == manifest.yaml only; lane INDEX still 66 rows.
- Manifest-fix commit `9be9d6a2` on top of `d8b41678` (1 file changed,
  2 insertions, 2 deletions): `identification.confidence_rank: 3 → 1`
  (printed ref via text layer, the AUDIT rank-1 class) + `notes[0]`
  replaced wholesale with the print-verified upgrade note superseding
  the wave-8 "no text layer / CMap issue" reading; the 2026-09-15
  operator ratification stands unchanged as content-independent.

Status: 2022-01/WFM01-01 fully discharged — identification upgraded to
the print-verified rank-1 class, the wave-8 defect closed on every side
(QP imaged 36 rows, MS replaced + imaged 30 rows, identification note
upgraded); the dir is complete at 66 rows with no open images
candidates. Remaining candidates, both awaiting separate operator
directives: the sibling 2023-01/WFM01-01 manifest-fix (identical wave-8
note; its QP cover likewise prints "WFM01/01" extractably — evidence in
addendum 11) and the lane-wide QP-only option.

Base `9be9d6a2`.

## Sibling manifest identification-note upgrade: proposal (Task 46 addendum 13, 2026-11-21)

Operator directive: *"Sibling manifest-fix"* (2026-11-21) — the
addendum-12 remaining candidate applied to **2023-01/WFM01-01**, whose
manifest carries the identical wave-8 identification note. Zero-mutation
forensics plus an exact two-line diff proposal, **awaiting operator
ratify** — the 2023-01 `manifest.yaml` is untouched in this phase; this
docs addendum is the only commit.

### Sandbox recovery (pre-forensics, fourth recycle)

- Same corruption signature as the third recycle: checkout rolled back to
  the Task-37-era snapshot (`ab92cee6`), ~55k ghost-staged deletions,
  sparse patterns and the local `origin/main` ref rolled back with it,
  and the 2023-01 lane absent from the worktree.
- Recovery per the established recipe: six sparse patterns re-armed,
  `git fetch` (`ab92cee6..92a4de37`), `git reset --hard origin/main` —
  HEAD == origin/main == `92a4de37`, worktree clean, both lanes
  re-verified (2022-01: 66 rows; 2023-01: 65 rows = 32 qp + 33 ms PNGs,
  qp/ms/er PDFs present). Nothing was lost.

### Forensics (script `scripts/wfm01_2301_manifest_forensics.py` — reads only, 25 checks, 0 fail)

- Provenance gate: manifest sha256/size_bytes == disk for all three
  materials — qp.pdf `8095abfc...`/567,633 B, ms.pdf `b6654768...`/
  395,544 B, er.pdf `c3e5e19b...`/243,881 B.
- QP cover text layer: `pdftotext` p1 recovers the printed **"Paper
  reference WFM01/01"** and the unit title **"Further Pure Mathematics
  F1"**; InDesign product code **P72464A**; `pdffonts` shows an embedded
  font table with ToUnicode maps; **all 32 pages extract** (p2 = the q1
  base, "… determine the matrix AB … det(AB) = 0"); `series.printed`
  "(not printed on cover; session from source catalog)" is **TRUE** —
  "January" is absent and **no "2023" token appears anywhere on the
  cover**: the only year is the production-year copyright line "©2022
  Pearson Education Ltd." (January-2023 sittings carry a 2022 copyright
  year).
- **VERDICT claim-A**: the wave-8 note "cover does not expose a readable
  paper reference (no text layer / CMap issue)" is **FALSE** for this
  source — identity is print-verifiable from the QP cover itself,
  consistent with `printed_references_seen: [WFM01/01]`.
- Official companions corroborate the session: ms.pdf p1 prints "Mark
  Scheme (Results) January 2023 … Further Pure Mathematics F1 (WFM01)";
  er.pdf p1 prints "January 2023 …".
- Precedent: the identical 2022-01/WFM01-01 upgrade (addendum 12, commit
  `9be9d6a2`) — same note template, same wave-8 family, same rank-1
  class (printed ref via text layer, AUDIT wave-10/11 identity class
  list; the lane's fully-print-verified dirs sit at rank 0 with session
  printed, which this dir is not).
- Anchors: `  confidence_rank: 3` ×1 and the full old notes line ×1 —
  the "no text layer / CMap issue" substring also occurs in the
  historical `operator_ratification.scope` (2026-09-15 ratification),
  so the patch anchors the full line and never the substring.
- Images state (must stay untouched): INDEX 65 rows, images/qp/ 32 PNGs,
  images/ms/ 33 PNGs.

### Proposed diff (2023-01/WFM01-01/manifest.yaml — surgical, two lines)

1. `identification.confidence_rank: 3` → `identification.confidence_rank: 1`
2. `identification.notes[0]` replaced wholesale (old line preserved
   verbatim below and in git history; `operator_ratification` untouched —
   historical record):

   old:

   ```
   - no printed session; catalog session Jan 2023 cover does not expose a readable paper reference (no text layer / CMap issue); identity (unit + paper number) taken from the Paperlords source listing for this file; corroborated by the unit->code mapping established for 2019+ sessions (e.g. Paperlords U1..U6 == WBI11..16) and by sibling print-verified files in the same session; rank 3
   ```

   new:

   ```
   - identification upgraded (Task-46 addendum 13, 2026-11-21, forensic re-read of the QP cover text layer; supersedes the wave-8 reading that this cover "does not expose a readable paper reference (no text layer / CMap issue)") — the QP cover PRINTS Paper reference WFM01/01 and unit title Further Pure Mathematics F1 in a fully extractable text layer (pdftotext p1 recovers both, embedded fonts carry ToUnicode maps, all 32 pages extract — no CMap defect in this InDesign source P72464A), so identity (unit + paper number) is print-verified from the QP cover itself and confidence_rank upgrades 3 -> 1 (printed ref via text layer, the AUDIT rank-1 class) on the identical 2022-01/WFM01-01 upgrade precedent (Task-46 addendum 12 commit 9be9d6a2); the operator ratification of 2026-09-15 stands unchanged as content-independent; session remains NOT printed on the QP cover — no 2023 token appears at all and the only year is the production-year copyright line 2022 Pearson Education Ltd. (January-2023 sittings carry a 2022 copyright year) — so series.printed stays catalog-based, corroborated by the official companions ms.pdf and er.pdf (both covers print January 2023 with WFM01/01); methods unchanged
   ```

Everything else byte-verbatim: `materials[]` provenance, `series`,
`ingestion`, `identification.methods`, `operator_ratification`.

### Phase-B plan (executor `wfm01_2301_manifest_note_fix.py`, on operator "ratify")

Mirror of the addendum-11/12 Phase-B discipline, with sibling inertness:
surgical byte replacement (no YAML re-dump); gates — pre-mutation
invariants (HEAD == origin/main, clean, base `92a4de37`); anchors
byte-exact ×1 with the addendum-13 docs blocks cross-proofed byte-exact
vs the manifest (YAML "- " prefix stripped, as learned in addendum 12);
field-level semantic diff == exactly the two intended changes; provenance
re-proof vs fresh disk rehash; new note single plain scalar; isolation —
`git status` == single " M manifest.yaml", qp/ms/er PDFs + images/**
byte-identical vs HEAD, **2022-01/WFM01-01 manifest (rank 1 + upgraded
note) and both INDEXes byte-identical**; INDEX still 65 rows; single
manifest-fix commit (house message) + docs addendum 14 record; push,
origin/main == new HEAD.

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (forensics reads only).

Base `92a4de37`.

## Sibling manifest identification-note upgrade: execution (Task 46 addendum 14, 2026-11-25)

Operator directive: *"ratify"* (2026-11-25) of the addendum-13 proposal.
Execution record.

### Phase B (executor `scripts/wfm01_2301_manifest_note_fix.py`)

- Three runs, two probe fixes (first-fail-stop discipline; the ratified
  patch text was never altered):
  - Run 1 aborted pre-mutation at gate3-pre — the write is guarded by
    that check, so the tree stayed untouched. Probe defect: the
    expected-size arithmetic counted Unicode characters instead of
    UTF-8 bytes; the ratified note carries 4 em-dashes, so its manifest
    line is 1,212 bytes over 1,204 chars and the true delta is +825
    bytes (4,120 → 4,945), not +817. (The 2022-01 precedent behaves the
    same way: its ratified note is 1,072 chars = 1,076 bytes.)
  - Run 2 mutated and passed gates 3–6 (the patch itself verified
    clean) but failed the read-only sibling-inertness probe: its
    `startswith` assertion expected the 2022-01 note to cite
    "addendum 12" while the note actually cites "addendum 11" — the
    proposal number under which its forensics ran, not the manifest
    commit number. The run-2 mutation was restored to HEAD byte-exact
    (`git restore`) before the clean re-run.
  - Run 3 from a clean tree: **18 checks, 0 fail**.
- The passing run: pre-mutation invariants (HEAD == origin/main ==
  `b37252d0`, worktree clean); both anchors byte-exact ×1 — the full
  notes line anchored, never the "no text layer / CMap issue" substring
  (count 2: `notes[0]` + the untouched historical
  `operator_ratification.scope`); the addendum-13 fenced old/new blocks
  cross-proofed byte-exact vs the manifest modulo the YAML "- " prefix
  (old block == `notes[0]`, 382 chars; new block = the ratified
  1,199-char note as the single source of truth for the patch text);
  surgical byte replacement (no YAML re-dump), `manifest.yaml`
  4,120 → 4,945 bytes; field-level semantic diff vs the pre-edit parse
  == exactly {identification.confidence_rank, identification.notes}
  with every other scalar equal (materials provenance, series,
  ingestion, methods, operator_ratification all byte-verbatim); notes
  single plain scalar (no ": " breakage); provenance re-proof manifest
  sha/bytes == fresh disk rehash (qp `8095abfc`/567,633 +
  ms `b6654768`/395,544 + er `c3e5e19b`/243,881); isolation
  `git status` == single " M manifest.yaml" and `diff --name-only HEAD`
  == manifest.yaml only; 2023-01 INDEX still 65 rows; sibling 2022-01
  inert (rank 1 + addendum-11 upgraded note + INDEX 66 rows), both
  INDEXes byte-identical vs HEAD.
- Manifest-fix commit `7538364d` on top of `b37252d0` (1 file changed,
  2 insertions, 2 deletions): `identification.confidence_rank: 3 → 1`
  (printed ref via text layer, the AUDIT rank-1 class) + `notes[0]`
  replaced wholesale with the print-verified upgrade note superseding
  the wave-8 "no text layer / CMap issue" reading; `series.printed`
  stays catalog-based (no "January" and no 2023 token anywhere on the
  QP cover — only the 2022 production-year copyright line) and the
  2026-09-15 operator ratification stands unchanged as
  content-independent.

Status: the addendum-12 remaining candidate discharged — 2023-01/
WFM01-01 identification upgraded to the print-verified rank-1 class,
images state untouched (65 rows = 32 qp + 33 ms). Both sibling dirs
(2022-01 + 2023-01) now carry the identical rank-1 print-verified
identification, closing the wave-8 "no text layer / CMap issue" defect
on every side. Remaining lane candidate, awaiting a separate operator
directive: the lane-wide QP-only option.

Base `7538364d`.

## Lane-wide QP-only option: census + proposal (Task 46 addendum 15, 2026-11-25)

Operator directive: *"Proceed"* (2026-11-25) — opening the lane-wide
QP-only option, the last remaining Task-46 candidate. Zero-mutation
census plus staging projections plus a scoped proposal, **awaiting
operator ratify** — no lane file is mutated in this phase; this docs
addendum is the only commit.

### Sandbox recovery (pre-census, fifth recycle)

- Same corruption signature as recycles 3–4: checkout rolled back to the
  Task-37-era snapshot (`ab92cee6`), ~55k ghost-staged deletions, sparse
  patterns lost, docs/lane dirs absent. The local `origin/main` ref had
  survived this time (`879e3c05`, the addendum-14 tip, pushed earlier).
- Recovery per the established recipe: six sparse patterns re-armed,
  `git reset --hard origin/main` — HEAD == origin/main == `879e3c05`,
  worktree clean. Nothing lost.
- Clone physics note: this is a **blob:none partial clone** — two census
  runs hung on lazy promisor fetches (`ls-tree -l` sizes and per-blob
  `cat-file` on non-materialized PNG/PDF blobs; a plain `git fetch` also
  timed out once). The final method materializes only the small census
  blobs (below) and never touches sizes.

### Census (script `scripts/task46_lane_qp_census.py` — reads only, 18 checks, 0 fail)

- Method: `git ls-tree -r` (no `-l`) against HEAD + one batched
  promisor fetch materializing `**/images/INDEX.jsonl` and
  `**/manifest.yaml` under both lanes (~526 small blobs) via temporary
  sparse patterns, then patterns restored + `read-tree -mu HEAD` —
  worktree clean, zero residue. Scope covers **both readings of
  "lane-wide"**: mathematics-2018 (291 dirs) and the Task-46 original
  wave set `4ph0` (44 dirs = the 22 in-scope 1-series + the 22 2-series).
- **mathematics-2018: 15,201 INDEX rows (0 topical), ZERO imaging gaps**
  — every dir is fully imaged on every side whose PDF exists: BOTH 279 +
  QP-ONLY-SOURCE 5 (2020-06 WFM01/02/03 + WST02/03 — no MS exists) +
  MS-ONLY-SOURCE 6 (2019-06/WME01-01, 2020-10/WFM01-01, 2020-10/
  WFM02-01, 2020-10/WFM03-01, 2020-10/WST03-01, 2022-06/WFM02-02 — no
  qp.pdf on disk; two more than the redo record's four, which counted
  only the redo-placed set) + NO-PDFS 1 (2020-10/WME03-01, the excluded
  empty dir). **The lane-wide QP-only option is vacant for the math
  lane.**
- **4ph0: 2,723 INDEX rows (1,569 topical)**, classes BOTH 15 +
  MS-ONLY-SOURCE 1 (`2015-06/4PH0-1PR` — no qp.pdf, the recorded DAM
  gap) + **28 GAP-QP**, exactly: the **6 addendum-3 MS-imaged
  marker-refusal 1-series dirs** (2014-01/1P, 2014-06/1PR, 2016-06/1P,
  2017-01/1P, 2017-06/1P, 2018-01/1P — MS rows 36/31/34/32/30/20
  shipped, QP sides never rendered) and the **22 2-series dirs**
  (2P/2PR — out of the 4SC0 wave scope by the recorded decision,
  unimaged on **both** sides: topical rows only).
- Reference assertions all green: 2022-01/WFM01-01 66 rows (qp 36 = 1
  page + 35 crops, ms 30, chain 1..9, marks 75); 2023-01 65 (32+33,
  marks 75); 2019-06/WMA12-01 46 (11+35, chain 1..10); 2021-10/WMA11-01
  qp 32 (+ms 36); 4ph0 2016-01/4PH0-1P **qp 27 rows, chain 1..12, marks
  120** — matching the addendum-4 record's "27 shipped rows" (the
  32-row quotes in the docs belong to 2021-10/WMA11-01 and
  2013-06/4PH0-1P; a census-probe misattribution of those quotes was
  fixed, no record erratum). Integrity: every INDEX parses; INDEX ==
  tree file-set equality holds on every dir with rows.
- Probe note: every gap-QP cover probes text-layer (311–401 words on
  p1–2); `ref_found=None` is the census regex's `/0\d` artifact (the
  `/1P` `/2P` suffix form), not evidence of absence — the pipeline's
  own `ref_check='text'` gate is authoritative.

### Staging projections (script `scripts/task46_4ph0_qp_staging.py` — /tmp only, zero repo mutation)

The six 1-series gap QPs on the ratified routes
(`render_session(sides=('qp',), ref_check='text',
body_extent_mode='widest-family')`, frozen lib `86e49759e2` —
blob-identical at HEAD re-verified):

| dir | rows (page+crop) | chain | marks sum |
|---|---|---|---|
| 2014-01/4PH0-1P | 31 (3+28) | COMPLETE 1..13 | 120 |
| 2014-06/4PH0-1PR | 30 (3+27) | COMPLETE 1..9 | 120 |
| 2016-06/4PH0-1P | **REFUSES** — `TrimError: QP: run max 5 != expected 12` | — | — |
| 2017-01/4PH0-1P | 26 (2+24) | COMPLETE 1..13 | 120 |
| 2017-06/4PH0-1P | 33 (3+30) | COMPLETE 1..11 | 120 |
| 2018-01/4PH0-1P | 27 (2+25) | COMPLETE 1..14 | 120 |

5/6 green; the literal page-1/2 reference gate passes in all five (same
template family as the ratified 12-dir widest-family wave). The
2016-06/1P refusal is a **new QP-side marker-detection class** on this
dir — per the frozen-standard protocol it is not improvised.

### Proposed execution (awaits operator ratify)

1. **5-dir QP append wave** (the five green dirs): per-dir staging
   re-render byte-exact vs the addendum-15 projections, merge-append
   byte-verbatim (shipped topical + ms rows preserved), single images
   commit, 10-gate QA per dir (census, INDEX==tree, rehash+dims,
   naming/page-field, chains, block page order, schema parity vs the
   shipped 12-dir QP rows, provenance at the lib head, isolation:
   everything else byte-identical vs HEAD), docs addendum 16 record,
   push.
2. **2016-06/4PH0-1P stays queued** for the instrumentation route
   (per-dir QP marker root cause → generalization → 4MA1 gold re-proof
   → separate operator ratification), exactly the addendum-2
   discipline.
3. **Recorded, awaiting separate directives** (not in this wave): the
   22 2-series dirs (both sides unimaged; the 4SC0 wave's recorded
   scope decision excluded them; their QP covers probe text-layer,
   rank 0 except the rank-3 2013-06/2PR scan, and their MS sides are
   untested on this template family — imaging them would need its own
   scope directive + census + route work); 2015-06/4PH0-1PR (no QP PDF
   exists in the DAM — source gap); the math lane MS-ONLY-SOURCE dirs
   (no qp.pdf exists — source gaps, nothing to render).

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (census + staging reads only; the only writes are /tmp staging
trees and the JSON report outside the repo).

Base `879e3c05`.

## 5-dir QP append wave executed (Task 46 addendum 16, 2026-11-26)

Operator directive: *"Ratify"* (2026-11-26) of the addendum-15 proposal
item 1. Execution record — note the sandbox recycled BETWEEN the proposal
push and this ratify (seventh recycle, harsher signature); recovery and
full re-proof were performed before any placement.

### Sandbox recovery (pre-render, seventh recycle)

- New signature: this time the recycle rolled the ENTIRE `.git` back to
  the clone-era snapshot — checkout at the Task-37-era `ab92cee6`, ~55k
  ghost-staged deletions, sparse patterns lost, AND the object store
  truncated to clone-era objects (`cat-file -t 7d7b9341` = invalid
  object; the addendum-15-era blobs gone locally), and the `origin/main`
  tracking ref itself reset to `ab92cee6` (recycles 3–5 had left the
  tracking ref intact).
- Recovery: a `git ls-remote origin main` probe confirmed GitHub main at
  `7d7b9341` (the addendum-15 push had survived; only the local mirror
  was damaged); `git fetch origin` restored the tracking ref
  (`ab92cee6..7d7b9341`); a LEAN sparse re-arm (`docs/**` +
  `scripts/pp_2121_trim_lib.py` only — the full recovery set would have
  lazy-fetched the 4 math dirs' PNG/PDF blobs against the truncated
  object store) + `reset --hard origin/main` → HEAD == origin/main ==
  `7d7b9341`, clean; then the wave's 16 blobs (5× qp.pdf + 5×
  manifest.yaml + 5× images/INDEX.jsonl + the 2016-01 reference INDEX)
  materialized in ONE batched `read-tree -mu HEAD` via temporary sparse
  patterns. The two-phase executor scripts live outside the repo and
  survived untouched.

### Phase A (renders + staging QA + prestate — zero repo mutation)

- Frozen routes per the proposal: `render_session(sides=('qp',),
  ref_check='text', body_extent_mode='widest-family',
  qp_text_source='pdf', qp_scan='off')` on `scripts/pp_2121_trim_lib.py`
  (HEAD blob == `86e49759e2`'s blob, re-verified per run); provenance
  head = the lib commit (rows carry `src.repo
  syllabai-pastpapers@86e49759e2` — the shipped convention). Note: the
  addendum-15 projection script had passed `official_reference` in the
  `paper_code` arg; the projection-table invariants are paper_code-
  independent and are reproduced exactly, while the placed rows use the
  dash-form `paper_code` (`4PH0-1P`/`4PH0-1PR` = unit_code +
  `paper_number_variant`) so schema parity + provenance hold against the
  shipped 2016-01/2022-01 rows.
- The addendum-15 `/tmp` staging trees did not survive the recycle; the
  byte-exactness proof is (a) every projection-table invariant
  reproduced exactly and (b) THREE fresh renders per dir byte-identical
  (INDEX bytes + all PNG bytes; fresh interpreter each). The durable
  staging backup now lives outside the repo
  (`task46_4ph0_qp_stage_backup/`).
- Census vs the addendum-15 projections, all exact: 2014-01/1P 31 rows
  (3 page + 28 crops = 13 bases + 15 conts), chain COMPLETE 1..13, marks
  120; 2014-06/1PR 30 (3+27 = 9+18), 1..9, 120; 2017-01/1P 26 (2+24 =
  13+11), 1..13, 120; 2017-06/1P 33 (3+30 = 11+19), 1..11, 120;
  2018-01/1P 27 (2+25 = 14+11), 1..14, 120. The literal page-1/2
  reference gate passed inside every render (no ratified bypass).
- Gates per dir: staging INDEX==tree; rehash+dims (sha256+bytes+width+
  height, format PNG) on every row; naming/page-field
  `qp_pNN`/`qp_qNN_pNN[_cont]`; chain + marks exactly-once-per-question
  + sum 120; page order non-decreasing; schema parity vs the shipped 27
  v3 qp rows of 2016-01/4PH0-1P (row/render/src/parsed/source_pdf
  keysets + question-entry variants with/without `marks`; the gate logic
  itself first validated against that reference's chain 1..12 + marks
  120 ground truth); provenance (`src.repo` `@86e49759e2`, `src.path`,
  `paper_json`, `source_pdf` == manifest materials == disk blob:
  `eb2bada5`/2014-01, `5e36eb3f`/2014-06, `d3aa26ac`/2017-01,
  `30a08ce6`/2017-06, `eeb91ac4`/2018-01); HEAD prestate (INDEX
  row/class counts, v3-ms rows 36/31/32/30/20, zero prior `qp/qp_` rows,
  whole-dir INDEX==tree). **0 failures.**

### Phase B (placement — mutation confined to the 5 images/ dirs)

- Third fresh render per dir byte-compared vs the Phase A staging (the
  proposal's "staging re-render byte-exact" gate) — identical.
- Merge-append byte-verbatim: INDEX +31/+30/+26/+33/+27, −0 each
  (84→115, 85→115, 71→97, 76→109, 61→88); 147 PNGs placed under
  `images/qp/` beside the untouched topical crops. Whole-dir INDEX==tree
  (legacy topical + v3 ms + new v3 qp) plus placed-tree
  rehash+dims+naming+chains+marks+page order all green.
- Isolation: only the 5 `images/INDEX.jsonl` modified; 147 untracked
  confined to the 5 `images/qp/` dirs; every ms/ + topical file
  byte-identical vs HEAD; the 2016-01 reference, the 4 math dirs and
  docs untouched. Staging via `git add --sparse` (the new files sit
  outside the sparse patterns by design — a pattern-wide
  `images/qp/**` would lazy-fetch the remote legacy PNG blobs and hang);
  staged set = 147 adds + 5 modifies, numstat +N/−0 each. **0 failures.**
- Visual spot checks 3/3: 2014-01 cover page (printed "Paper Reference
  4PH0/1P" + "The total mark for this paper is 120" — the marks-sum gate
  corroborated from the cover itself); 2018-01 q1 base crop (part
  markers (a)/(b)/(i)/(ii) + right-margin marks, question-number gutter
  white-out clean, dotted answer rules intact, no footer); 2017-06 q11
  cont crop (generator diagram + (i)/(ii) marks + numbered answer lines,
  rounded frame corners per the trim-v3 standard, no footer).

### Disposition

Images commit `ed090ad5` (152 files changed, 147 insertions: 147 PNGs +
5 INDEX edits). The 5 of 6 addendum-3 marker-refusal 1-series dirs now
carry both sides (topical + v3 ms + v3 qp). Remaining open items,
unchanged from addendum 15: 2016-06/4PH0-1P QP (the `TrimError` marker-
detection class — instrumentation route, separate operator
ratification); the 22 2-series dirs (both sides — own scope directive +
census + route work); 2015-06/4PH0-1PR (source gap); the math lane
MS-ONLY-SOURCE dirs (source gaps). No manifest/pdf changes.

Base `ed090ad5`.

## 2016-06/4PH0-1P QP instrumentation route: root cause + generalization (Task 46 addendum 17, 2026-11-27)

Operator directive: *"Proceed with next"* (2026-11-27) — opening the
recorded queue's next item: the 2016-06/4PH0-1P QP TrimError
marker-detection class (the addendum-15/16 leftover), per the
frozen-standard instrumentation discipline (the addendum-2 route:
per-dir root cause → generalization → gold re-proof → staging
projections → proposal; **placement awaits operator ratify**). No lane
file is mutated in this phase: the lib generalization commit + this
docs addendum are the only commits, and the lib change is
behavior-neutral by proof (below).

### Sandbox recovery (pre-work, eighth recycle)

- Same harsh signature as recycle 7: the entire `.git` rolled back to
  the clone-era snapshot — worktree empty (nothing materialized), HEAD
  and the `origin/main` tracking ref both reset to the Task-37-era
  `ab92cee6`, object store truncated (the addendum-14-era
  `7538364d`/`879e3c05` shas invalid locally; every object after
  `ab92cee6` gone).
- `git ls-remote origin main` probe confirmed GitHub main at `957329f7`
  (the addendum-16 tip, pushed 2026-11-26); `git fetch origin main`
  restored the tracking ref (`ab92cee6..957329f7`); lean sparse re-arm
  (`docs/**` + `scripts/pp_2121_trim_lib.py`) + `reset --hard` →
  HEAD == origin/main == `957329f7`, clean. The route/reference/gold
  blobs (9, then +21) materialized via batched `read-tree -mu HEAD`
  under temporary sparse patterns — the established anti-hang method
  for the blob:none promisor clone. All executor/proof scripts live
  outside the repo and survived; new Phase-A scripts written there too
  (`scripts/task46_1620_{instrument,worker,proofs}.py`,
  `task46_1620_backup/` for the pristine lib, `task46_1620_stage_backup/`
  for staging trees + reports).

### Root cause (reproduced first on the frozen routes, then instrumented)

- Reproduction on the exact addendum-16 frozen routes (`render_session(
  sides=('qp',), ref_check='text', body_extent_mode='widest-family',
  qp_text_source='pdf', qp_scan='off')` on lib blob `08a27c896` ==
  `86e49759e2`'s blob, re-verified at HEAD): `TrimError: QP: run max 5
  != expected 12` — exact.
- Gutter census (all 36 pages; wide-window word scan with per-gate
  classification, report `task46_1620_stage_backup`-adjacent
  `/tmp/task46_1620/instrument_report.json`): 11 of 12 markers detect
  cleanly at `frame.x0+7.5` (x0 42.48/42.58, MyriadPro-Bold, size 12.0)
  but **q6 on p14 prints at x0 55.32 = `frame.x0+20.34`** — 0.34pt
  beyond the `qp_markers` zone high side (`frame.x0+20`), rejected by
  the x-window gate. The DP chain then runs 1,2,3,4,5,7,8,9,10,11,12 →
  not a valid 1..n run → longest-1..k-prefix trim (expected_runs mode,
  trailing-stray path) → first run maxes at 5 vs the footer-derived
  expected `[12]` → the refusal.
- p14 is a continued-table first-row page (q5's table continues above;
  q6 opens at p14 top) — the QP-side analogue of the MS family-A
  continued-table first-row shift (addendum 2), on the HIGH side
  (+20.34 vs the siblings' +7.5; the MS family shifted LEFT of the
  window). Everything else about the dir is healthy: printed-footer
  structure `[12]` (12 numbered footers p3..p33), marks
  3+8+9+9+14+10+14+6+15+9+11+12 = 120, and the printed cover carries
  "The total mark for this paper is 120".

### Generalization (`1580a83d`): `qp_markers` mode `'legacy24'`

Default behavior bit-for-bit unchanged. `mode='legacy24'` widens the
zone high side `+20 → +24` (mirroring the MS `legacy24` low-side −24
precedent, addendum 2); threaded `render_session(qp_marker_mode=…) →
render_qp → qp_markers`. Every other gate unchanged (x1 cap
`frame.x0+36`, frame y-span, size 10.5–12.6, Bold, cover-span, regex,
DP 1..N + expected-run arbitration). Lib blob
`83ca46bdfb881fec8da0405c1a78e738e98b643e`.

### Proof battery (`scripts/task46_1620_proofs.py`; 32 checks, 0 fail)

- **G1 4MA1 2020-06 1H gold A/B**: old-lib (`08a27c896`) default ==
  new-lib default == new-lib legacy24 — all 30 files byte-identical
  (INDEX bytes + every PNG sha256) per pairwise tree-sha comparison.
- **G2 shipped-dir inertness**: 2016-01/4PH0-1P + the 5 addendum-16
  dirs, qp side re-rendered under BOTH modes — v3 qp rows
  byte-verbatim vs shipped INDEX lines: 27/31/30/26/33/27 rows (the
  addendum-16 census exactly; re-proves Task-46 wave reproducibility
  after the recycle).
- **G3 zone census**: legacy24 candidate delta +0 on all 6 reference
  dirs and **+1 exactly on the route dir** (the p14 q6).

### Staging projections (`task46_1620_proofs.py route 1580a83d04…`)

The route dir on the frozen routes + `qp_marker_mode='legacy24'`
(provenance head = the lib commit, shipped convention; paper_code dash
form `4PH0-1P` per the addendum-16 executor convention):

| dir | rows (page+crop) | chain | marks sum |
|---|---|---|---|
| 2016-06/4PH0-1P | 32 (2+30) | COMPLETE 1..12 | 120 |

Three fresh-interpreter renders byte-identical (INDEX sha `8cf6a749…`,
33 files); marks exactly-once-per-question 3/8/9/9/14/10/14/6/15/9/
11/12; block page order non-decreasing; schema parity vs the shipped
2016-01 v3 qp rows (row/render/question keysets incl. the ±`marks`
entry variants) — all green. Provenance: `src.repo
syllabai-pastpapers@1580a83d04`, `source_pdf` sha `0809498228d2…` ==
manifest qp.pdf row (352,244 B). Visual spot checks 3/3: q6 base crop
(p14 comet/Earth diagram, part markers + right-margin marks, clean
white-outs, no footer); q7 base crop (tick/cross table complete);
cover page row ("Paper Reference 4PH0/1P", "The total mark for this
paper is 120").

### Proposed execution (awaits operator ratify)

1. **1-dir QP append wave** (2016-06/4PH0-1P): per-dir staging
   re-render byte-exact vs this addendum's projections, merge-append
   byte-verbatim (shipped topical 49 + v3 ms 34 rows preserved; INDEX
   83 → 115, +32/−0), single images commit, the addendum-16 10-gate QA
   suite per dir (census, INDEX==tree, rehash+dims, naming/page-field,
   chain 1..12, marks 120 exactly-once, block page order, schema parity
   vs the shipped 2016-01 v3 qp rows, provenance at the lib head
   `1580a83d04`, isolation: everything else byte-identical vs HEAD),
   docs addendum 18 record, push.
2. **Recorded, unchanged** (not in this wave): the 22 2-series dirs
   (own scope directive + census + route work); 2015-06/4PH0-1PR (no QP
   PDF in the DAM — source gap); the math lane MS-ONLY-SOURCE dirs
   (source gaps).

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (the lib generalization commit is behavior-neutral by proof; the
only writes are the staging trees + JSON reports outside the repo).

Base `1580a83d`.
## 2016-06/4PH0-1P QP append wave: the instrumentation-route dir closed (Task 46 addendum 18, 2026-11-27)

Operator directive: *"Ratify"* (2026-11-27) — the addendum-17 proposal
executed as proposed, unchanged: the 1-dir QP append wave placing the
route dir's 32 v3 qp rows, closing the last of the six addendum-3
marker-refusal dirs (the five addendum-16 dirs + this instrumentation
route).

### Execution (two-phase executor `scripts/task46_1620_wave_exec.py`)

- **Phase A (zero mutation)**: repo-state gates (HEAD == origin/main ==
  `41e6f195` clean; lib blob `83ca46bd` frozen-identical at HEAD, at the
  lib commit `1580a83d04`, and in the worktree; 2016-01 reference ground
  truth self-check OK); two fresh-subprocess renders on the frozen routes
  + `qp_marker_mode='legacy24'` byte-identical (INDEX 76,039 B + 32 PNGs,
  **INDEX sha `8cf6a749…` reproducing the addendum-17 recorded anchor**
  — full reproducibility across the recycles); staging QA vs the
  projection table (32 rows = 2 page + 30 crops, 12 bases + 18 conts,
  chain COMPLETE 1..12, marks 120 exactly-once
  3/8/9/9/14/10/14/6/15/9/11/12, block page order non-decreasing,
  rehash+dims, naming/page-field, schema parity vs the shipped 2016-01
  v3 qp rows, provenance `src.repo syllabai-pastpapers@1580a83d04` +
  manifest == blob == source_pdf `0809498228d2…`/352,244 B); HEAD
  prestate gates (INDEX 83 rows = ms 53 + topical qp 30, v3 ms 34,
  topical non-v3 49, no prior `qp/qp_` rows, INDEX==tree, trailing
  newline). Staging under `task46_1620_wave_stage_backup/` (outside the
  repo). 0 failures.
- **Phase B**: third fresh render byte-exact vs the Phase A staging;
  merge-append placement (INDEX prefix byte-verbatim, +32/−0, 83 → 115
  rows; 32 PNGs beside the untouched topical crops); placed-tree QA +
  whole-dir INDEX==tree (committed tree | 32 new names, exactly);
  isolation (only the 1 `images/INDEX.jsonl` modified, 32 untracked
  confined to `images/qp/`, status otherwise clean);
  `git add --sparse <rel>/images` (32 adds + 1 modify, numstat +32/−0).
  0 failures.
- **Visual spot checks 3/3** on the placed files: q6 base crop (p14
  comet/Earth diagram, part markers + right-margin marks, clean
  white-outs, no footer), q7 base crop (tick/cross table complete),
  cover page row (printed "Paper Reference 4PH0/1P" + "The total mark
  for this paper is 120").

### Result

- Images commit `470f6df7` (33 files: 32 `images/qp/qp_*.png` adds +
  the INDEX edit, +32/−0). No manifest/pdf changes; every ms/ + topical
  file byte-identical vs `41e6f195`.
- The 4PH0 1-series QP side is now complete across all six former
  marker-refusal dirs plus 2016-01 (shipped) — the marker-detection
  class is closed; the `legacy24` mode remains opt-in and every other
  dir's default rendering is bit-for-bit unchanged.
- Recorded, unchanged (not in this wave): the 22 2-series dirs (own
  scope directive + census + route work); 2015-06/4PH0-1PR (no QP PDF
  in the DAM — source gap); the math lane MS-ONLY-SOURCE dirs (source
  gaps).

Status: wave executed on the ratified addendum-17 proposal; no
discrepancies — every recorded invariant reproduced exactly.

Base `470f6df7`.
## 2-series scope opened: 4PH0-2P/2PR Phase-A census + route feasibility (Task 46 addendum 19, 2026-11-27)

Operator directive: *"Proceed with remaining work"* (2026-11-27) — opening
the recorded queue's next item: the 22 2-series dirs (recorded at
addenda 15–18 as "own scope directive + census + route work"; out of the
4SC0-wave scope by the recorded decision, unimaged on both sides). This
phase is Phase A only, zero repo mutation: the 22 dirs' blobs were
materialized under temporary sparse patterns, copied to
`task46_2series_stage/` (outside the repo), the lean sparse state restored
exactly, and every probe/render read the STAGE copies (worktree verified
clean before and after; the lib at HEAD blob `83ca46bd` == the lib commit
`1580a83d04`, re-verified per run).

### Census (`scripts/task46_2series_phaseA.py` mat/census; 22 dirs)

- Materials: **all 22 dirs carry qp.pdf + ms.pdf — no source gaps in the
  2-series** (16 × 4PH0-2P 2011-06..2019-01 + 6 × 4PH0-2PR); INDEX rows
  topical only (v3 = 0; 21–31 rows per dir, ms+qp topical mix), consistent
  with the addendum-14 census at the current tree.
- QP text layer on all 22 (p1–2 word counts 320–380). 2013-06/2PR is the
  recorded rank-3 scan-era cover (partial text layer, literal reference
  not machine-readable, series_printed None); every other cover probes
  rank 0.
- Marker census (both modes on the QP, task44 on the MS): 20 dirs detect
  6–9 QP markers (task44 == legacy24 everywhere in this set — no high-side
  TrimError-class candidates); **2018-01/4PH0-2P detects 0 QP markers in
  BOTH modes across 20 pages** (anomaly, below); MS markers 6–14 per dir.

### Staging projections (frozen routes; fresh interpreter per render)

QP side — `render_session(sides=('qp',), ref_check='text',
body_extent_mode='widest-family', qp_text_source='pdf', qp_scan='off',
qp_marker_mode='task44')`, provenance head = the lib commit:

- **19/22 GREEN** — chains COMPLETE 1..6..1..9, and the new Phase-A
  marks-vs-printed audit: detected marks == printed "total mark for this
  paper is 60" exactly-once per question in every green dir.
- **2013-06/2PR** refuses the literal text gate (scan-era cover) and is
  GREEN on the opt-in Task-46 raster/OCR route (`qp_text_source='ocr'`,
  `qp_scan='raster'`, `ref_check='ratified'`): 18 rows (2+16), chain 1..7,
  marks 60 — **first-execution candidate** for that route.
- **2015-06/2PR** renders chain-complete 1..7 but marks 48 != printed 60:
  q5's question-total token is absent from the text layer (only part
  marks "(1)/(2)/(4)…" print across its five pages; the sibling totals
  "(6)"/"(9)" print normally) — a marks-token instrumentation class.
- **2018-01/2P** refuses by lib **TypeError** — `sorted(marker_by_page…)`
  comparing a None-coordinate marker tuple (lib line 798) — with the
  census detecting 0 markers on all 20 pages: a marker-geometry anomaly
  plus a robustness gap (crash instead of clean TrimError refusal). Not
  improvised; instrumentation class.

MS side — `sides=('ms',)`, default `modal` extent (the 4SC0-wave MS
convention), `ref_check='text'` first then `'ratified'` on the recorded
slash-form refusal:

- **2014-06/2PR passes the literal text gate** (unique in the set).
- **16 dirs GREEN on `'ratified'`** (21 rows/2+22 max, chains complete
  1..6..1..9; MS rows carry no marks entries — the shipped convention,
  chain-complete is the invariant). Per-dir visual cover ratification to
  be recorded at execution, as the 4SC0 wave did.
- **5 MS marker-run refusals** (the recorded continued-table/page-top
  first-row family, the addendum-2 lineage): 2012-01/2P [missing 5],
  2013-06/2PR [missing 6], 2016-06/2P [missing 7], 2017-01/2P
  [missing 5], 2019-01/2P [missing 5] — run shapes
  [1,2,3,4,6,7] / [1,2,3,4,5,7] / [1,2,3,4,5,6,8] / [1,2,3,4,5,7] /
  [1,2,3,4,6,7,8,9].

### Proposal (awaits operator ratify) — three single-side append waves

Topical rows preserved byte-verbatim everywhere; merge-append +N/−0; the
addendum-16 10-gate QA suite per dir **plus** the new marks ==
printed-total gate on every QP dir; provenance head = the lib commit at
execution; staging re-render byte-exact (multi-render determinism per
dir); single images commit per wave; docs record per wave; push.

| dir | idx now | QP rows | MS rows |
|---|---|---|---|
| 2011-06/4PH0-2P | 24 | a18 | c21 |
| 2012-01/4PH0-2P | 24 | a15 | — |
| 2012-06/4PH0-2P | 30 | a19 | c24 |
| 2013-01/4PH0-2P | 31 | a20 | c24 |
| 2013-06/4PH0-2P | 25 | a20 | c15 |
| 2013-06/4PH0-2PR | 31 | b18 | — |
| 2014-01/4PH0-2P | 23 | a17 | c21 |
| 2014-06/4PH0-2P | 28 | a16 | c17 |
| 2014-06/4PH0-2PR | 27 | a18 | c15 |
| 2015-01/4PH0-2P | 22 | a15 | c19 |
| 2015-06/4PH0-2P | 28 | a20 | c22 |
| 2015-06/4PH0-2PR | 24 | — | c18 |
| 2016-01/4PH0-2P | 26 | a18 | c22 |
| 2016-06/4PH0-2P | 25 | a18 | — |
| 2016-06/4PH0-2PR | 23 | a17 | c19 |
| 2017-01/4PH0-2P | 21 | a15 | — |
| 2017-06/4PH0-2P | 23 | a17 | c17 |
| 2017-06/4PH0-2PR | 23 | a17 | c18 |
| 2018-01/4PH0-2P | 24 | — | c18 |
| 2018-06/4PH0-2P | 25 | a18 | c20 |
| 2018-06/4PH0-2PR | 24 | a16 | c21 |
| 2019-01/4PH0-2P | 26 | a18 | — |

1. **Wave A — QP append, 19 frozen-route dirs** (a-rows: +332 PNGs; per
   dir merge-append into the topical INDEX, e.g. 2011-06 24 → 42).
2. **Wave C — MS append, 17 dirs** (c-rows: +331 PNGs; 1 literal-text +
   16 ratified with recorded visual cover checks).
3. **Wave B — QP append, 2013-06/2PR** on the opt-in raster/OCR route
   (+18 PNGs; first execution of that route → instrumentation-grade proof
   battery first: gold A/B vs the task44-era path, determinism ×3, visual
   cover ratification of the scanned cover).
4. **Queued for the instrumentation routes (7 dir-sides):** 2018-01/2P QP
   (None-coordinate marker geometry + clean-refusal robustness fix),
   2015-06/2PR QP (q5 marks token absent from the text layer; OCR-route
   candidate), and the 5 MS marker-run dirs — per-dir root cause →
   generalization → gold re-proof, each with its own ratification.
5. **Recorded, unchanged:** 2015-06/4PH0-1PR (no QP PDF in the DAM) and
   the math lane MS-ONLY-SOURCE dirs — source gaps, nothing to render.

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (census + staging reads only; the only writes are the STAGE trees +
JSON report outside the repo; worktree clean).

Base `3f4b6318`.

## 2-series Wave A executed: 19-dir QP append wave (Task 46 addendum 20, 2026-11-27)

Operator directive: *"Ratify"* (2026-11-27) — the addendum-19 proposal
executed unchanged, Wave A first of the three ratified single-side append
waves: the 19 frozen-route QP dirs of the 22 4PH0-2P/2PR set (+332 PNGs;
2013-06/2PR QP belongs to Wave B, 2015-06/2PR QP and 2018-01/2P QP to the
instrumentation queue).

### Execution (two-phase executor `scripts/task46_2series_wave_exec.py`)

- Phase A, 0 failures (zero repo mutation): repo-state gates
  HEAD==origin/main==`770211e1` clean, lib blob `83ca46bd` frozen-identical
  at HEAD == the lib commit `1580a83d04` == worktree; per dir two
  fresh-subprocess renders on the frozen routes (`qp_marker_mode='task44'`,
  provenance head = the lib commit) byte-identical to each other AND
  byte-exact vs the addendum-19 staging projections; staging QA vs the
  projection table (rows = 2–3 page + 13–17 crops), chains COMPLETE
  1..6..1..9, schema parity vs the shipped 2016-01 v3 qp rows, provenance
  @1580a83d04 manifest==blob==source_pdf, HEAD prestate gates
  (topical-only INDEX, v3 = 0, INDEX==tree, no `qp/qp_` / `ms/ms_`
  collisions).
- The new marks == printed-total gate (per dir): detected footer marks
  sum == printed cover "The total mark for this paper is 60" (exactly one
  token across pages 1–2) == 60, each question's marks detected exactly
  once.
- Phase B, 0 failures: third fresh render per dir byte-exact vs the
  Phase A staging; temporary sparse materialization of the 19
  `images/INDEX.jsonl` (lean sparse bytes backed up and restored; the
  appended file patterns drop cone matching for the duration only);
  merge-append +N/−0 byte-verbatim (24→42, 24→39, 30→49, 31→51, 25→45,
  23→40, 28→44, 27→45, 22→37, 28→48, 26→44, 25→43, 23→40, 21→36, 23→40,
  23→40, 25→43, 24→40, 26→44); 332 PNGs placed under `images/qp/`;
  placed-tree QA + whole-dir INDEX==tree; isolation: only the 19 INDEX
  modified + 332 untracked confined to `images/qp/`, every ms/ + topical
  file untouched; `git add --sparse`, numstat +N/−0 ×19.
- Visual ratification: 19/19 cover renders (printed "Paper Reference
  4PH0/2P" / "4PH0/2PR" boxes, session/date lines, no furniture) + 6/6
  question crops (right-margin marks, clean white-outs, no strips) —
  contact sheets built from the Phase-A staging
  (`task46_2series_stage/visual/A_covers.png`, `A_crops.png`).
- Images commit `f80cbcb2` (351 files: 332 PNGs + 19 INDEX edits,
  +332/−0), pushed (HEAD == origin/main).

Recorded, unchanged (remaining ratified waves): Wave C (MS append, 17
dirs, +331 PNGs) and Wave B (2013-06/2PR QP raster/OCR, +18 PNGs) — next;
the 7 instrumentation dir-sides, 2015-06/4PH0-1PR and the math
MS-ONLY-SOURCE gaps unchanged.

Base `770211e1`.

## 2-series Wave C executed: 17-dir MS append wave (Task 46 addendum 21, 2026-11-27)

Operator directive: *"Ratify"* (2026-11-27) — the addendum-19 proposal
executed unchanged, Wave C second of the three ratified single-side append
waves: the 17 MS append dirs (+331 PNGs; 2014-06/2PR on the literal text
gate, the unique pass in the set; the other 16 on `ref_check='ratified'`,
the 4SC0-wave MS convention after the recorded slash-form paper-ref
refusal). The 5 MS marker-run refusal dirs (2012-01/2P, 2013-06/2PR,
2016-06/2P, 2017-01/2P, 2019-01/2P) stay queued for the instrumentation
routes.

### Execution (same executor, `--wave C`)

- Phase A, 0 failures: repo-state gates HEAD==origin/main==`414b4c02`
  (post-Wave-A) clean, lib blob `83ca46bd` frozen-identical; per dir two
  fresh renders on the frozen MS routes byte-identical to each other AND
  byte-exact vs the addendum-19 staging projections; staging QA vs the
  projection table (rows = 2–3 page + 12–22 crops), chains COMPLETE
  1..6..1..9, MS rows carry **no marks entries** (the shipped convention —
  chain-complete is the invariant), schema parity vs the shipped 2016-01
  v3 ms rows (27-row reference), provenance @1580a83d04
  manifest==blob==source_pdf (`ms.pdf`), HEAD prestate gates re-anchored
  post-Wave-A (v3 rows == the Wave-A qp counts exactly, no `ms/ms_`
  collisions).
- Side-aware prestate fix recorded for the lane: the addendum-16 prestate
  gate's blanket "no prior v3 rows" guard was generalized to the
  side-aware form (Wave C forbids prior v3 **ms** rows only and requires
  the tree's `qp/qp_` count == the dir's Wave-A count exactly).
- Phase B, 0 failures: third fresh render per dir byte-exact; temporary
  sparse materialization (lean bytes backed up/restored); merge-append
  +N/−0 byte-verbatim (42→63, 49→73, 51→75, 45→60, 40→61, 44→61, 45→60,
  37→56, 48→70, 24→42, 44→66, 40→59, 40→57, 40→58, 24→42, 43→63, 40→61);
  331 PNGs placed under `images/ms/`; placed-tree QA + whole-dir
  INDEX==tree; isolation: only the 17 INDEX modified + 331 untracked
  confined to `images/ms/`, every qp/ + topical file untouched;
  `git add --sparse`, numstat +N/−0 ×17.
- Visual cover ratification recorded per dir (17/17): "Mark Scheme
  (Results)/(Final)" covers with the correct session (June 2011 …
  Summer 2018) and variant (Paper 2P / 2PR), clean renders — contact
  sheet `task46_2series_stage/visual/C_covers.png`.
- Images commit `aff3fc36` (348 files: 331 PNGs + 17 INDEX edits,
  +331/−0), pushed (HEAD == origin/main).

Recorded, unchanged: Wave B (2013-06/2PR QP raster/OCR, +18 PNGs) — next;
the 7 instrumentation dir-sides, 2015-06/4PH0-1PR and the math
MS-ONLY-SOURCE gaps unchanged.

Base `f80cbcb2`.

## 2-series Wave B executed: 2013-06/2PR QP on the raster/OCR route (Task 46 addendum 22, 2026-11-27)

Operator directive: *"Ratify"* (2026-11-27) — the addendum-19 proposal
executed unchanged, Wave B third and last of the three ratified
single-side append waves: the opt-in Task-46 raster/OCR route
(`qp_text_source='ocr'`, `qp_scan='raster'`, `ref_check='ratified'`) on
the recorded rank-3 scan-era cover dir 2013-06/4PH0-2PR (+18 PNGs, chain
1..7, marks 60) — **first execution of that route**.

### Instrumentation-grade proof battery (before placement)

- **Gold A/B vs the task44-era path**, re-demonstrated at execution
  (`scripts/task46_2series_waveB_ab.py`, fresh interpreter): the frozen
  Wave-A text route refuses with the recorded TrimError "page-1/2 text
  does not carry the paper reference"; the raster/OCR route is the only
  green path for this dir.
- **Determinism ×4**: two Phase-A renders byte-identical AND byte-exact
  vs the addendum-19 staging scan projection (the recorded Phase-A
  render = 4-way agreement across the recycles); third fresh render
  byte-exact at placement.
- **The marks == printed-total gate in its OCR variant** (new for the
  scan route): the printed total is image-only text, so the gate runs
  tesseract over the rendered cover — "The total mark for this paper is
  60" recovered exactly once == the detected footer marks sum 60
  exactly-once per question (1..7).
- **Visual cover ratification of the scanned cover**: crisp render —
  "Edexcel International GCSE Physics Unit: 4PH0 Paper: 2PR, Wednesday
  5 June 2013 – Afternoon, Paper Reference 4PH0/2PR", the total-mark
  line legible; 2 crops clean (radioactivity MCQs, friction table +
  graph grid) — sheets `B_cover.png` / `B_crops.png`.

### Placement (Phase B, 0 failures)

Repo gates HEAD==origin/main==`3a6b0aa5` clean, lib blob `83ca46bd`
frozen-identical; INDEX merge-append +18/−0 byte-verbatim (31→49); 18
PNGs placed under `images/qp/`; schema parity vs the shipped 2016-01 v3
qp rows; provenance @1580a83d04 manifest==blob==source_pdf `b4f85b480b`;
whole-dir INDEX==tree; isolation: only the 1 INDEX modified + 18
untracked confined to `images/qp/`; `git add --sparse`, numstat
+18/−0. Images commit `178f28a7` (19 files), pushed (HEAD ==
origin/main).

### 2-series status after the three ratified waves

20 of the 22 dirs now carry both sides (QP and MS) beside their topical
crops: the 16 4PH0-2P dirs (both sides except the 5 queued MS dirs carry
QP only… see the ledger below) and the 2PR dirs. **Still queued for the
instrumentation routes (7 dir-sides, each with its own ratification):**
2018-01/4PH0-2P QP (0-marker geometry anomaly + clean-refusal
robustness), 2015-06/4PH0-2PR QP (q5 marks token absent from the text
layer; OCR-route candidate), and the 5 MS marker-run dirs 2012-01/2P,
2013-06/2PR, 2016-06/2P, 2017-01/2P, 2019-01/2P (the continued-table
first-row family). **Recorded, unchanged:** 2015-06/4PH0-1PR (no QP PDF
in the DAM) and the math lane MS-ONLY-SOURCE dirs — source gaps.

Base `aff3fc36`.

## 2-series instrumentation routes: root causes + wave proposal (Task 46 addendum 23, 2026-11-27)

Operator directive: *"Proceed"* (2026-11-27) — opening the recorded
queue's next item: the 7 instrumentation dir-sides left after the three
ratified 2-series waves (addenda 20–22). Phase A only, zero repo
mutation. The sandbox-recycled session was reconstructed first (local
clone fast-forwarded `ab92cee`→`013565a3` == origin/main; the sparse-lean
state re-armed from the recorded backup patterns `/*`, `!/*/`, `/docs/`,
`/scripts/`; worktree verified clean, status 0), the frozen lib
re-verified (worktree `pp_2121_trim_lib.py` blob == `83ca46bd` == the lib
commit `1580a83d04`), and every probe below ran on STAGE copies outside
the repo: the 5 queued `_ms.pdf` and 3 reference `_qp.pdf` blobs were
fetched from origin/main objects and sha-verified against the
addendum-19 census report before use (probe drivers
`/home/z/my-project/scripts/probe_task46_23*.py` — the addenda 11–22
executors were worktree-only and are to be re-materialized at execution,
the Task 42-R precedent).

### Per-dir root cause (all 7 dir-sides located and gate-classified)

1. **The 5 MS marker-run dirs — the addendum-2 family, closed by the
   ratified `legacy24` mode, no new machinery.** task44 refusals
   reproduced exactly ([1,2,3,4,6,7] / [1,2,3,4,5,7] / [1,2,3,4,5,6,8] /
   [1,2,3,4,5,7] / [1,2,3,4,6,7,8,9]); `ms_marker_mode='legacy24'` flips
   all five GREEN on the frozen MS route (`ref_check='ratified'`, default
   modal extent): 2012-01/2P 22 rows (2+20) chain 1..7, 2013-06/2PR 24
   (2+22) 1..7, 2016-06/2P 20 (3+17) 1..8, 2017-01/2P 18 (3+15) 1..7,
   2019-01/2P 23 (3+20) 1..9 — determinism ×2 per dir (whole-render byte
   digests equal), chains complete and equal to the QP sides' question
   counts, MS rows carry no marks entries (the shipped convention).

2. **2015-06/2PR QP — a footer-tokenization class, not a missing print.**
   The q5 footer line EXISTS in both the text and OCR layers as
   `(Total for Question 5 =12 marks)` — the print spacing fuses `=` and
   `12` into one token (every sibling prints `= 12`), and FOOTER_RE's
   hard space (`(?:is|=) (\d+)`) misses it: chain complete 1..7 but marks
   48 != printed 60 (reproduced; the broken-CMap OCR route does NOT
   recover it — OCR reproduces the fused token, marks 48, determinism
   ×2). Disposition: FOOTER_RE whitespace tolerance `(?:is|=)\s*(\d+)`.
   Prototype render: **19 rows (3+16), chain 1..7, marks 60**,
   determinism ×2 (the projection moves 20→19 rows because the recovered
   footer closes q5's region before q6 opens).

3. **2018-01/2P QP — a size-gate class + a robustness gap.** The gutter
   question numbers print at size 13.0 (MyriadPro-Bold; x0 77.1 inside
   the zone, regex+bold pass) — above the 12.6 size-gate cap, so all
   seven are killed: 0 markers on 20 pages in both modes (census
   reproduced), the DP chain is empty, and `render_qp` crashes with
   TypeError at the `p < first_marker_page` comparison
   (`first_marker_page` is None on an empty chain) instead of refusing —
   the recorded TypeError root-caused to the empty-chain path, not to a
   None coordinate. The broken-CMap OCR route is NOT the disposition:
   OCR recovers 1,2,3,4,6,7 but never produces a q5 gutter token on p11
   (candidate dump empty), refusing [1,2,3,4,6,7]. Disposition: a
   mode-gated size widening (`qp_marker_mode='size13'`: size cap
   12.6→13.5, every other gate unchanged — the zone already excludes the
   bottom page-number digits at x0 97.8 / y 912.6) plus the empty-chain
   clean-refusal robustness fix. Prototype render: **18 rows (2+16),
   chain 1..7, marks 60**, determinism ×2 (tall-page geometry, frame
   y1 906.3, renders cleanly).

### Gold A/B (prototype routes; frozen-lib renders byte-identical)

- FOOTER_RE tolerance: 2016-01/2P (18 rows, 1..9, marks 60), 2018-06/2P
  (18 rows, 1..8, 60), 4MA1 2020-06 1H gold (29 rows, 1..25, marks 100) —
  patched vs baseline whole-render digests equal ×3.
- size13: the same three dirs — equal ×3.
- Inertness by construction: the tolerance only admits the fused
  spelling; the widening only admits gutter candidates in
  12.6<size≤13.5 (none in any gold dir); the robustness fix only changes
  the empty-chain path green renders never reach.

### Proposal (awaits operator ratify) — lib commit + three single-side append waves

Provenance head = the new lib commit at execution; staging re-renders
byte-exact vs the probe projections above (determinism ×2 here, ×3 at
execution); the addendum-16 10-gate QA suite per dir **plus** the
marks == printed-total gate on both QP dirs (60 == 60); merge-append
+N/−0 byte-verbatim; single images commit per wave; docs record per
wave; push; visual cover ratification per dir (wave-C convention).

| dir | side | route | idx now | rows appended |
|---|---|---|---|---|
| 2012-01/4PH0-2P | MS | legacy24 | 39 | +22 |
| 2013-06/4PH0-2PR | MS | legacy24 | 49 | +24 |
| 2016-06/4PH0-2P | MS | legacy24 | 43 | +20 |
| 2017-01/4PH0-2P | MS | legacy24 | 36 | +18 |
| 2019-01/4PH0-2P | MS | legacy24 | 44 | +23 |
| 2015-06/4PH0-2PR | QP | footer-tolerance | 42 | +19 |
| 2018-01/4PH0-2P | QP | size13 + robustness | 42 | +18 |

(+144 PNGs total; idx-now from the addenda 20–22 merge-append chains.)

1. **Lib commit**: FOOTER_RE tolerance + `size13` QP marker mode +
   empty-chain clean refusal (TrimError), each with its gold A/B above
   re-proven at execution; `task44`/`legacy24` and all MS paths
   bit-for-bit unchanged (MS-side inertness re-proof on two shipped
   dirs).
2. **Wave D — MS append, the 5 legacy24 dirs** (+107 PNGs).
3. **Wave E — QP append, 2015-06/2PR on the footer-tolerance route** (+19
   PNGs; first execution of that route → instrumentation-grade battery:
   gold A/B ×3, determinism ×3, marks == printed-total on the text
   route, visual cover ratification).
4. **Wave F — QP append, 2018-01/2P on the size13 route** (+18 PNGs;
   first execution → same battery; the frozen-lib TypeError A/B
   recorded: the fixed lib refuses cleanly with the text route
   un-widened and renders green on `size13`).
5. **Recorded, unchanged:** 2015-06/4PH0-1PR (no QP PDF in the DAM) and
   the math lane MS-ONLY-SOURCE dirs — source gaps. After D/E/F the
   2-series ledger closes at 22/22 dirs imaged on both sides.

Status: proposal awaiting operator ratify. No lane file mutated in this
phase (blob fetches to STAGE + probe renders outside the repo; worktree
verified clean before and after).

Base `013565a3`.

## 2-series Wave D executed: 5-dir MS legacy24 append wave (Task 46 addendum 24, 2026-11-27)

Operator directive: *"ratify"* (2026-11-27) — the addendum-23 proposal
executed unchanged, Wave D first (the 5 queued MS marker-run dirs on the
ratified `legacy24` mode; the lib commit preceded this wave).

**Lib commit first** (`dc9d63e0`, blob `c19d1a01`): FOOTER_RE whitespace
tolerance (`(?:is|=)\s*` — the 2015-06/2PR q5 fused `=12` token),
mode-gated `qp_marker_mode='size13'` (cap 12.6→13.5), and the empty-chain
clean refusal (TrimError "QP marker chain empty" where render_qp crashed
with the recorded TypeError). Its proof battery
(`task46_23_lib_validate.py`, 13/13, stage renders outside the repo,
head frozen to the outgoing lib commit for comparability) reproduced
every addendum-23 probe projection whole-tree byte-exact: the 5 MS
legacy24 digests, 2015-06/2PR tolerance `fdbcdb8c25a2e40c` (19 rows
(3+16) chain 1..7 marks 60), 2018-01/2P size13 `fbc3982d9674b43e` (18
rows (2+16) chain 1..7 marks 60), the task44 clean-refusal A/B, gold
inertness ×3 (2016-01/2P `5889fd6e0b5ba98d`, 2018-06/2P
`ff52cdc7463b9537`, 4MA1 2020-06 1H `fd785aa536faff92`), and MS-side
inertness ×2 (2016-01/2P + 2018-06/2P MS whole-tree byte-identical vs
the wave-C frozen-lib execution staging, dash-form paper_code).

**Wave D Phase A 0 failures** (HEAD==origin/main==`dc9d63e0` clean, lib
blob `c19d1a01` @HEAD/commit/worktree, reference self-checks qp 27 rows
chain 1..12 marks 120 + ms 27 rows no-marks): per dir two fresh renders
byte-identical AND the addendum-23 probe projection equality after the
two recorded substitutions — (a) provenance head `1580a83d04`→
`dc9d63e0f1` (rows carry src.repo syllabai-pastpapers@dc9d63e0f1 per the
ratified proposal), (b) the probe drivers' bare paper_code `2P`/`2PR` →
the shipped dash-form `4PH0-2P`/`4PH0-2PR` (parsed.paper + src.paper_json
only; PNG bytes unaffected and byte-exact vs the probe staging) — chains
COMPLETE 1..7 / 1..7 / 1..8 / 1..7 / 1..9 (equal to the QP sides'
question counts; the task44 refusal runs closed by the ratified
legacy24 mode), 22/24/20/18/23 rows (2+20 / 2+22 / 3+17 / 3+15 / 3+20),
MS rows carry no marks entries (shipped convention), schema parity vs
the shipped 2016-01 v3 ms rows, provenance manifest==blob==source_pdf,
HEAD prestate 39/49/43/36/44 rows == the addendum-23 idx-now table.

**Wave D Phase B 0 failures**: third fresh render byte-exact, INDEX
merge-append +N/−0 byte-verbatim (39→61, 49→73, 43→63, 36→54, 44→67),
107 PNGs placed under images/ms/, placed QA + whole-dir INDEX==tree,
isolation only the 5 INDEX modified + 107 untracked confined to
images/ms/, `git add --sparse` numstat +N/−0 ×5.

**Visual cover ratification 5/5** (wave-C convention, contact sheet
`D_covers.png`): Mark Scheme (Results) covers with correct session
January 2012 / Summer 2013 / Summer 2016 / January 2017 / January 2019
and variant 2P/2PR, crisp renders.

Images commit `528e1451` (112 files: 107 PNGs + 5 INDEX edits, +107/−0)
pushed. Wave E (2015-06/2PR QP footer-tolerance +19, first execution)
next; Wave F (2018-01/2P QP size13 +18, first execution) after. After
E and F the 2-series ledger closes at 22/22 dirs imaged on both sides.
Recorded, unchanged: 2015-06/4PH0-1PR + math MS-ONLY-SOURCE source gaps.

Base `dc9d63e0`.

## 2-series Wave E executed: 2015-06/2PR QP footer-tolerance append (Task 46 addendum 25, 2026-11-27)

Operator directive: *"ratify"* (2026-11-27) — the addendum-23 proposal
executed unchanged, Wave E second (first execution of the
footer-tolerance route; the route IS the frozen task44 text route on the
lib commit `dc9d63e0`, whose FOOTER_RE tolerance `(?:is|=)\s*` closes
the fused-token class).

**Phase A 0 failures** (HEAD==origin/main==`130d9928` clean, lib blob
`c19d1a01` @HEAD/commit/worktree): two fresh renders byte-identical AND
the addendum-23 probe projection equality after the two recorded
substitutions (provenance head `1580a83d04`→`dc9d63e0f1`; the probe
drivers' bare paper_code `2PR` → shipped dash-form `4PH0-2PR` —
parsed.paper + src.paper_json only, PNG bytes byte-exact vs the probe
staging `qp2015tol/r1`); 19 rows (3+16), chain COMPLETE 1..7, **marks
60 == printed 60** (the q5 footer `(Total for Question 5 =12 marks)`
admitted by the tolerance; the printed-total gate green on the text
route: footer marks sum == printed cover 'The total for this paper is
60' exactly-once == 60); schema parity vs the shipped 2016-01 v3 qp
rows with the marks convention made explicit (the ONE optional entry
key: an int exactly on footer-bearing entries, absent otherwise —
attested on the reference dir itself, 12 int / 13 absent); provenance
manifest==blob==source_pdf `adc25448c6`; HEAD prestate 42 rows == the
addendum-23 idx-now table.

**Phase B 0 failures**: third fresh render byte-exact, INDEX
merge-append +19/−0 byte-verbatim (42→61), 19 PNGs placed under
images/qp/, placed QA + whole-dir INDEX==tree, isolation only the 1
INDEX modified + 19 untracked confined to images/qp/, numstat +19/−0.

**Instrumentation-grade battery** (first execution of the route): gold
A/B inertness ×3 re-proven at the lib commit (patched == baseline probe
digests, whole-tree); determinism ×4 (two Phase-A renders byte-identical
+ probe projection equality + third render byte-exact at placement);
marks == printed-total on the text route; **visual cover ratification**
(`E_cover_crops.png`): crisp cover ('Physics Unit: 4PH0 Paper: 2PR,
Friday 12 June 2015 – Afternoon, Paper Reference 4PH0/2PR, The total
for this paper is 60 marks'), q1 start crop with right-margin marks,
q5 tail cont crop carrying the recovered marks 12 — clean, no furniture.

Images commit `a9227ddc` (20 files: 19 PNGs + 1 INDEX edit, +19/−0)
pushed. Wave F (2018-01/2P QP size13 +18, first execution) next — after
it the 2-series ledger closes at 22/22 dirs imaged on both sides.

Base `130d9928`.

## 2-series Wave F executed + the ledger closes at 22/22 (Task 46 addendum 26, 2026-11-27)

Operator directive: *"ratify"* (2026-11-27) — the addendum-23 proposal
executed unchanged, Wave F third and last (2018-01/2P QP on the size13
route; first execution of that route).

**Phase A 0 failures** (HEAD==origin/main==`ca4b1cb8` clean, lib blob
`c19d1a01` @HEAD/commit/worktree): **the TypeError A/B recorded at
execution** — a fresh interpreter on the un-widened task44 route refuses
cleanly with TrimError "QP marker chain empty" where the frozen lib
crashed with the recorded TypeError (`'<' not supported between
instances of 'int' and 'NoneType'` at the `p < first_marker_page`
comparison; OCR never produces the q5 gutter token on p11, so the
broken-CMap route is not a disposition); two fresh renders on the size13
route byte-identical AND the addendum-23 probe projection equality after
the two recorded substitutions (provenance head `1580a83d04`→
`dc9d63e0f1`; bare paper_code `2P` → shipped dash-form `4PH0-2P` —
parsed.paper + src.paper_json only, PNG bytes byte-exact vs the probe
staging `qp2018s13/r1`); 18 rows (2+16), chain COMPLETE 1..7, **marks 60
== printed 60** (the printed-total gate green on the text route); schema
parity vs the shipped 2016-01 v3 qp rows; provenance
manifest==blob==source_pdf `33a4414a53`; HEAD prestate 42 rows == the
addendum-23 idx-now table.

**Phase B 0 failures**: third fresh render byte-exact, INDEX
merge-append +18/−0 byte-verbatim (42→60), 18 PNGs placed under
images/qp/, placed QA + whole-dir INDEX==tree, isolation only the 1
INDEX modified + 18 untracked confined to images/qp/, numstat +18/−0.

**Instrumentation-grade battery** (first execution of the route): gold
A/B inertness ×3 re-proven at the lib commit; determinism ×4; the
task44 clean-refusal A/B recorded; marks == printed-total; **visual
cover ratification** (`F_cover_crops.png`): crisp cover ('Physics Unit:
4PH0 Paper: 2P, Thursday 18 January 2018 – Afternoon, Paper Reference
4PH0/2P, The total mark for this paper is 60'), the q5 start crop (the
size-13.0 gutter page — bell-jar diagrams, right-margin marks, no
furniture), the q7 tail cont crop.

Images commit `afc91c0c` (19 files: 18 PNGs + 1 INDEX edit, +18/−0)
pushed.

### The 2-series ledger closes at 22/22 dirs imaged on both sides

Post-Wave-F verification over the committed INDEXes (16 × 4PH0-2P
2011-06..2019-01 + 6 × 4PH0-2PR): every dir carries v3 qp AND v3 ms
rows — 387 v3 qp + 438 v3 ms = 825 rows across the 22 dirs. The three
ratified waves (addenda 20–22) + Waves D/E/F (addendum 23 proposal,
executed addenda 24–26) close every recorded 2-series candidate.
**Recorded, unchanged** (source gaps, outside this lane's control):
2015-06/4PH0-1PR (no QP PDF in the DAM) and the math lane
MS-ONLY-SOURCE dirs.

Base `ca4b1cb8`.

## Source-gap closure proposal — 6 sources found + 1 gap dissolved (Task 46 addendum 27, 2026-11-27)

Operator directive: *"Find and fix the source gap"* (2026-11-27, gateway
trace `1a21b9019c02d2a9`) — zero-repo-mutation source hunt over the full
recorded gap set (2015-06/4PH0-1PR QP + the math lane MS-ONLY-SOURCE 6).
**All 7 recorded gaps resolved: 6 sources found and print-verified, 1
dissolved as a corpus artifact.** No lane file mutated in this phase
(downloads and verification ran in outside-repo staging
`/home/z/my-project/srcgap-staging/` only; sparse worktree untouched).

### Findings, per dir

1. **2015-06/4PH0-1PR (physics, missing qp.pdf)** — source found: PMT
   CDN `download/Physics/GCSE/Past-Papers/Edexcel-IGCSE/Paper-1/`
   `June 2015 (R) QP - Paper 1P Edexcel Physics IGCSE.pdf` (sha256
   `06ccccea7abfc2e1…`, 343,340 bytes, 36 pp). Cover print-verified:
   "Physics, Unit: 4PH0, Paper: 1PR, Wednesday 20 May 2015 – Afternoon,
   Time: 2 hours, Paper Reference 4PH0/1PR, Total Marks 120"; footer
   barcode block `*P44265A0136*` (P-code P44265A); PDF metadata title
   `p44265a.pdf`. Content corroboration: Q1 (nuclear-fission diagram,
   "daughter nucleus") ↔ the dir's official DAM MS
   (`4PH0_1PR_msc_20150819.pdf`) Q1 answer "(producing 2) daughter
   nuclei; must be plural; reject 'daughter cells'". **Re-adjudication
   of the wave-10 sweep exclusion** (`na:pmt-mislabeled`): the PMT
   *title* says "Paper 1P" but the *content* is the regional paper — the
   REPAIR-2026-09-25 "PMT serves some R files under C titles" class,
   misread at wave-10 as content-mislabeled. The recorded DAM absence
   (4SC0 wave) stands: this is a third-party-archive source.
2. **2019-06/WME01-01** — PMT CDN
   `download/Maths/A-level/M1/Papers-Edexcel/June 2019 (IAL) QP - M1
   Edexcel.pdf` (sha `9bf1933e5e544fad…`, 180,469 bytes, 28 pp). Cover:
   "Monday 3 June 2019 … Paper Reference WME01/01 … 8 questions … total
   75". Cross-check vs the dir's MS: Q1 CLM answer `6mu + 8mu = 3mu +
   2mv`, impulse `I = 3mu` ↔ QP Q1 (3m/2m particles at 2u/4u, P's speed
   halved and reversed). Resolves the sweep's `na:pmt-not-listed`
   (PMT's page listing omits the June 2019 QP; the CDN file exists).
3.–6. **2020-10/WFM01-01, WFM02-01, WFM03-01, WST03-01** — the October
   2020 sitting **reused the printed-for-summer-2020 papers** (covers
   carry May/June 2020 dates). Proven end-to-end: (a) Q1 content of each
   QP ↔ that dir's October 2020 MS answers (WFM01: f(1.4) = −0.435673 /
   f(1.5) = 0.598356 Newton–Raphson from 1.4; WFM02: d³y/dx³ + 3·dy/dx +
   3x·d²y/dx² = −2 sin x; WFM03: sinh 3x ≡ 4 sinh³ x + 3 sinh x; WST03:
   E(2X̄) = 1 + α ≠ α, α̂ = 2x̄ − 1 = 11 from the exact sample); (b)
   **Pearson's own DAM October-dated files are byte-identical to the
   summer papers**: `wfm03-01-que-20201016.pdf` == the corpus
   2020-06/WFM03-01 qp.pdf (sha `e86b6c8609a1d1cb…`) and
   `wst03-01-que-20201013.pdf` == 2020-06/WST03-01 qp.pdf (sha
   `9d09e3b116e6283e…`); (c) the corpus already ships this class:
   2020-10/WME01-01's qp.pdf prints "Thursday 14 May 2020" with manifest
   `series.printed: "October 2020; June 2020"`. Sources: DAM
   `wfm03-01-que-20201016.pdf` and `wst03-01-que-20201013.pdf`
   (official bytes) for WFM03/WST03; XtremePapers
   `Questionpaper-Unit1(WFM01)-October2020.pdf` (sha `27fb036c8fcccb97…`,
   481,809 B, 32 pp; cover Mon 11 May 2020, WFM01/01) and
   `Questionpaper-Unit2(WFM02)-October2020.pdf` (sha `5b9b1474f6d2c59a…`,
   429,792 B, 28 pp; cover Fri 15 May 2020, WFM02/01) for WFM01/WFM02 —
   the DAM has no public WFM01/WFM02 que files (swept May/June 2020 and
   Oct 1–31 2020 dates), and the xrs class is exactly the one already
   accepted for the shipped WME01-01 Oct 2020 qp.
7. **2022-06/WFM02-02 — NOT a source gap; a spurious dir (corpus
   artifact)** — the dir's ms.pdf (paperlords
   `IAL_MATHS_2022_MayJune_FP2_MS.pdf`, sha `fc455bee96d5f246…`) is
   **byte-identical to Pearson's own DAM
   `wfm02-01-rms-20220818.pdf`** (fetched at proposal time, sha match)
   and **byte-identical to the WFM02-01 dir's ms.pdf**. That official
   /01 MS's cover prints "Paper 02" while its printed publications code
   `WFM02_01_2206_MS` and its "Question Paper Log number P72402A" line
   are the /01 paper's (P72402A is printed on every page of the /01 QP),
   and its Q1 answer grid marks the /01 QP's questions exactly (A = 1,
   B = −1, the r = 5..n sum identity). The official /01 QP = DAM
   `wfm02-01-que-20220608.pdf` (sha `0f8e6a1fea33a418…`) == the corpus
   WFM02-01 qp.pdf. No `wfm02-02-que-*` / `wfm02-02-rms-*` exists on the
   public DAM (swept May 9–31, June 1–30, July and August 2022 dates);
   no archive carries a WFM02/02 QP (PMT / xrs / paperlords /
   savemyexams / exam-mate hold only the /01 QP — PMT pairs its /01 QP
   with the same "Paper 02"-covered MS); the 2026 provisional timetable
   lists only `WFM02/01` per series. The dir was minted by the wave-8
   pair-completeness from the MS cover's "Paper 02" line and its
   identity was ratified at wave-17 on visual cover evidence reading
   "Paper 02" as the ref — that line is a cover artifact on the /01 MS,
   not a separate paper. One WFM02 paper exists in Summer 2022 and it is
   already in WFM02-01 (qp and ms both byte-identical to the DAM
   originals).

### Proposed execution (awaits operator ratify) — placement + corrections, no rendering

1. **6-dir qp.pdf placement**: add qp.pdf to 2015-06/4PH0-1PR,
   2019-06/WME01-01, 2020-10/WFM01-01, 2020-10/WFM02-01,
   2020-10/WFM03-01, 2020-10/WST03-01, each with a manifest materials
   block (type question-paper; sha256/size/original_filename; source
   block with archive, source_url, collected_by, note) and identification
   notes updated — the 2020-10 dirs record the reuse ("cover carries the
   summer-2020 sitting date; the October 2020 sitting reused the printed
   paper; DAM October-dated que bytes identical where applicable;
   cross-ref to the 2020-06 dir's copy"), `series.printed` gains the
   cover date per the shipped WME01-01 record, and the physics dir's
   "QP not present in Pearson's DAM" note gains the re-adjudication
   addendum. INDEXes and images: NOT touched (placement only).
2. **2022-06/WFM02-02 retirement**: remove the dir (manifest.yaml +
   ms.pdf + its INDEX + its images/) on the record that it describes a
   paper that does not exist (the ms.pdf is a byte-duplicate of
   WFM02-01's); WFM02-01's manifest gains a correction note. Census
   effect: mathematics-2018 MS-ONLY-SOURCE 6 → 0 and 4ph0
   MS-ONLY-SOURCE 1 → 0 — **both lanes reach zero source gaps**.
   Alternative (if the operator prefers no deletion): keep the dir with
   a corrected manifest note + census class NO-PAPER; recommendation:
   full retirement.
3. **Ledger updates**: `docs/ledger/file-gap-sweep.csv` rows for the 7
   gaps re-statused (6 `normalized` with the new sources recorded; the
   WFM02-02 row re-classified as a corpus artifact; the 4ph0/1PR PMT
   row's `na:pmt-mislabeled` re-adjudicated with this evidence).
4. **Docs**: this proposal committed as addendum 27; on execution the
   record addendum updates every "source gap" line recorded across
   addenda 15–26 and the census tables.
5. **Explicitly out of scope**: imaging the 6 newly-placed QP sides
   (own proposal + route probes after placement, per the
   frozen-standard discipline); no INDEX/images changes anywhere.

Base `3722ff36`.

## Source-gap closure executed: all 7 recorded gaps resolved, both lanes at zero source gaps (Task 46 addendum 28, 2026-11-29)

Operator directive: *"Ratify"* (2026-11-29, gateway trace `1a227a43f68b985d`)
— the addendum-27 source-gap closure proposal executed unchanged, with the
recommended WFM02-02 disposition (full retirement; Option A).

**Phase A 0 failures** (sandbox-recycle recovery first: worktree gutted +
local main stale at `ab92cee` again — ref moved pure-ff to origin/main
`de27b229`, sparse-lean re-armed from the recorded patterns plus the
execution dirs, `git status` 0): all 6 sources re-materialized in
outside-repo staging and gate-verified against the addendum-27 records —
sha256 prefixes / byte sizes / page counts all exact (`06ccccea7abfc2e1`
343,340 B 36 pp; `9bf1933e5e544fad` 180,469 B 28 pp; `27fb036c8fcccb97`
481,809 B 32 pp; `5b9b1474f6d2c59a` 429,792 B 28 pp; `e86b6c8609a1d1cb`
484,634 B; `9d09e3b116e6283e` 307,129 B) and cover tokens re-checked on the
four third-party files (4PH0/1PR Wednesday 20 May 2015 P44265A 120 marks;
WME01/01 Monday 3 June 2019 75; WFM01/01 11 May 2020; WFM02/01 15 May 2020).
The two DAM officials were re-fetched FRESH from
`qualifications.pearson.com/content/dam/pdf/International%20Advanced%20Level/Mathematics/2018/Exam-materials/`
(the live URL pattern found this session — hyphenated `Exam-materials`; the
space-form probes 302 to Pearson's 404 page) and are byte-identical to the
in-repo 2020-06 dir QP blobs (triple identity: hunt staging == in-repo blob
== fresh fetch). Pre-state gates: all 6 target dirs held exactly
er+manifest+ms (no qp.pdf); WFM02-02 inventoried (29 files).

**Phase B 0 failures**: 6 qp.pdf placed (bytes == staging, sha re-verified
in the worktree); 6 manifests edited (question-paper materials block +
source provenance + identification notes; `series.printed` gains the
printed-for series "October 2020; June 2020" on the four 2020-10 dirs per
the shipped WME01-01 record; WFM02-01 gains the WFM02-02 correction note;
the physics dir gains the wave-10 re-adjudication note + printed reference
4PH0/1PR); `2022-06/WFM02-02` retired (`git rm -r`, 29 files);
`docs/ledger/file-gap-sweep.csv` re-statused ×7 (6 `normalized` with source
URLs recorded; WFM02/02 2022-06 → `na:corpus-artifact`; the 4PH0/1PR row's
`na:pmt-mislabeled` re-adjudicated). Gates: YAML re-parse ×6 green
(materials==3, qp sha/size exact, series.printed exact), status-path audit
green (6 adds + 6 manifests + 1 ledger + 29 deletions confined to the
retired dir, nothing else — INDEXes and images untouched).

Corpus commit `352ace05` (42 paths: 6 qp.pdf + 6 manifests + 1 ledger +
29 removals) pushed.

### Census effect — both lanes reach zero source gaps

mathematics-2018 MS-ONLY-SOURCE 6 → 0; 4ph0 MS-ONLY-SOURCE 1 → 0. Every
"source gap" line recorded across addenda 15–26 (2015-06/4PH0-1PR no-QP;
the math lane MS-ONLY-SOURCE dirs) is superseded by this record: the six
dirs now carry qp.pdf with print-verified provenance, and the seventh was a
corpus artifact (a dir for a paper that does not exist), not a gap. Nothing
in the Edexcel lane waits on operator-supplied sources any more.

**Explicitly out of scope (per the proposal)**: imaging the 6 newly-placed
QP sides — those need their own route probes + proposals under the
frozen-standard discipline (the 1PR QP opens a fresh physics lane-side
candidate; the WFM/WME QPs join the existing render program). No INDEX or
images changes were made in this execution.

Base `de27b229`.

---

## QP imaging route probes for the 6 addendum-27 placements: 5 frozen-route greens + 1 FOOTER_RE tolerance candidate (Task 46 addendum 29, 2026-11-30)

Operator directive: *"Proceed"* (2026-11-30, gateway trace
1a2284f8fe2957cd) — opening the explicitly-queued next item from addendum
28: route probes + proposals for imaging the 6 newly-placed QP sides.
Phase A only, zero repo mutation: recycle recovery first (local main stale
at `ab92cee` + 55,277 pseudo-deletions + sparse lost; sparse-lean re-armed
from the recorded 4 patterns; pure-ff ref move to origin `fb678c66`; status
0), then all 6 dirs' qp.pdf / ms.pdf / manifest blobs materialized to
`qp6_stage/` OUTSIDE the repo and every probe read the STAGE copies (the
trim lib materialized from the HEAD blob, git sha1 `c19d1a01` == the
ratified lib-trio commit `dc9d63e0`; fresh interpreter per render;
worktree verified clean before and after). Probe driver persisted at
`scripts/task46_qp6_phaseA_probe.py` (session workspace, outside the repo).

### Frozen-route projections (`scripts/task46_qp6_phaseA_probe.py`)

Route (frozen, wave-E class QP append):
`render_session(sides=('qp',), ref_check='text',
body_extent_mode='widest-family', qp_text_source='pdf', qp_scan='off',
qp_marker_mode='task44')`. Determinism ×2 byte-exact per dir (whole-tree
hash over the emitted images tree).

- **5/6 GREEN — 2019-06/WME01-01 + the four 2020-10 reuse dirs**:
  `ref_check='text'` passes on every cover (the reuse covers print the
  paper reference despite carrying the summer-2020 sitting date), chains
  complete (1..8 for the WFM/WME units, 1..7 for WST03), detected marks ==
  printed "75" exactly-once per question on all five, determinism ×2 green.
- **2015-06/4PH0-1PR: chain green, marks-token refusal class** — the route
  renders 35 rows (2 page rows = cover + formulae sheet + 33 crops), chain
  COMPLETE 1..12, the 4PH0/1PR reference passes the literal text gate, but
  detected marks 91 != printed 120: three of the twelve footers evade the
  frozen `FOOTER_RE` `\(Total for Question (\d+) (?:is|=)\s*(\d+) marks?\)`:
  - q1 prints `= 4 Marks)` — capital-M "Marks"; the frozen pattern's
    `marks?` is lowercase-only;
  - q7 and q10 print a DOUBLE space between the question number and the
    connector (`Question 7  = 13 marks`, `Question 10  = 12 marks`) — the
    frozen pattern has one hard space there (the addendum-23 tolerance only
    widened the connector→number side).
  The printed footers sum exactly 120 (4+15+5+8+11+13+13+9+8+12+6+16), so
  after the tolerance the marks == printed gate projects 120 == 120. This
  is the third instance of the recorded marks-token instrumentation class
  (addendum-19 2015-06/2PR q5 fused-spelling, addendum-23 tolerance, wave-E
  execution) — same lineage, new spelling variants.
- The physics dir's existing `images/qp/` holds 29 legacy exam-mate topical
  crops (INDEX 65 rows = 36 ms + 29 qp topical): append-only, topical rows
  preserved byte-verbatim (the wave-A merge-append class). The math dirs'
  INDEXes carry ms rows only (12–24 rows) — v3 qp rows are pure additions
  (+N/−0). INDEX==tree QA extends naturally.

### Proposal (awaits operator ratify) — two QP-append waves, +179 PNGs

| dir | idx now | QP rows | idx after |
|---|---|---|---|
| 2019-06/WME01-01 | 22 | +28 (1 page + 27 crops) | 50 |
| 2020-10/WFM01-01 | 24 | +32 (1 page + 31 crops) | 56 |
| 2020-10/WFM02-01 | 22 | +28 (1 page + 27 crops) | 50 |
| 2020-10/WFM03-01 | 21 | +32 (1 page + 31 crops) | 53 |
| 2020-10/WST03-01 | 12 | +24 (1 page + 23 crops) | 36 |
| 2015-06/4PH0-1PR | 65 | +35 (2 page + 33 crops) | 100 |

1. **Wave G — QP append, 5 frozen-route dirs** (+144 PNGs; no lib change;
   the exact frozen route above; marks == printed gate green as probed;
   `qp_p01` page rows per the trim-v3 rule 7 — the math units carry no
   in-paper formula sheet).
2. **Wave H — QP append, 2015-06/4PH0-1PR** (+35 PNGs) gated on the
   `FOOTER_RE` tolerance generalization: hard space number→connector →
   `\s+`, and `marks?` → `[Mm]arks?`. Execution order: patched-lib gold A/B
   inertness battery first (4MA1 2020-06 1H gold 60 files byte-identical;
   shipped v3 dirs' INDEX rows byte-verbatim; the addendum-23
   footer-tolerance dir and the wave-F size13 dir reproduce their probe
   projections byte-exact under the widened FOOTER_RE) → then the append on
   the patched lib (marks gate projects 120 == 120, chain unchanged 1..12).
3. Per-dir execution gates (both waves): the addendum-16 10-gate QA suite
   plus the marks == printed-total gate; determinism ×2 byte-exact; per-dir
   visual cover ratification recorded at execution (4SC0 convention);
   provenance head = the lib commit at execution; `source_pdf` notes carry
   the addendum-27 provenance (the four 2020-10 dirs record the
   printed-for-summer reuse; 1PR records the PMT re-adjudication source);
   single images commit per wave; docs record per wave; push.
4. INDEXes: merge-append only, topical rows byte-verbatim everywhere, ms
   rows untouched, no other tree changes.

Status: proposal awaiting operator ratify. No repo file mutated in this
phase (census + staging reads only; the stage trees + JSON report live
outside the repo at `qp6_stage/`; worktree clean before and after).

Base `fb678c66`.


## Waves G + H QP-append executed (Task 46 addendum 30, 2026-11-30)

Operator directive: *"Ratify"* (2026-11-30, gateway trace
1a2289fe10769e89) — the addendum-29 proposal executed unchanged: Wave G
(5 frozen-route math dirs) first, Wave H (2015-06/4PH0-1PR) after the
patched-lib battery. Recycle recovery first (fifth recycle: local main
stale at `ab92cee` + 55,277 pseudo-deletions + sparse lost; sparse-lean
re-armed from the recorded 4 patterns; pure-ff ref move to origin
`713d350b`; status 0), then the preflight census (batched INDEX
materialization through a temporary sparse extension — the partial clone
(blob:none, shallow) lazy-fetches per-blob otherwise; 463 candidate dirs
enumerated, worktree clean before/after) and executor persisted at
`scripts/task46_30_gh_exec.py` with all renders in fresh interpreters on
stage copies outside the repo (`task46_30_stage/`), worktree verified
clean before and after every phase.

### Wave G — QP append, 5 frozen-route dirs (+144 PNGs), images commit `76170587`

- Phase A 0 failures per dir: two fresh renders byte-identical AND the
  addendum-29 probe projection equality **byte-exact** vs the surviving
  `qp6_stage` pass-1 staging — no substitutions needed (the probe used the
  identical dash-form `paper_code` + provenance head `dc9d63e0f1`;
  whole-tree sha256 `b726ce0fc715b603` / `a730df9327c202a5` /
  `d13269de85eae78b` / `5a5eb6cd3d75c71e` / `06745cd84fa349ac`); census
  28/32/28/32/24 rows = 1 page + 27/31/27/31/23 crops, chains COMPLETE
  1..8 x4 / 1..7 (WST03), marks exactly-once == printed 75 ("The total
  mark for this paper is 75" exactly-once on every cover — the gate regex
  works on the IAL math covers verbatim), schema parity vs the shipped
  2016-01 v3 qp rows, provenance manifest==blob==source_pdf
  (`9bf1933e5e`/`27fb036c8f`/`5b9b1474f6`/`e86b6c8609`/`9d09e3b116` ==
  the addendum-27 hunt records), HEAD prestates 22/24/22/21/12 == the
  addendum-29 idx-now table.
- Phase B 0 failures: third fresh render byte-exact; INDEX merge-append
  +28/+32/+28/+32/+24, −0 each (22→50, 24→56, 22→50, 21→53, 12→36 ==
  the addendum-29 idx-after table); 144 PNGs placed under `images/qp/`;
  whole-dir INDEX==tree; isolation only the 5 INDEXes modified + 144
  untracked confined to `images/qp/`; `git add --sparse` numstat +N/−0 x5.
- Visual cover ratification 6/6 recorded at execution (4SC0 convention):
  WME01/01 Monday 3 June 2019 Mechanics M1 75 (P55872A); WFM01/01 Monday
  11 May 2020 F1 75 (P65754A); WFM02/01 Friday 15 May 2020 F2 75
  (P64154A); WFM03/01 Monday 8 June 2020 F3 75 (P64770A); WST03/01
  Tuesday 16 June 2020 S3 75 (P64769A); 4PH0/1PR Wednesday 20 May 2015
  Afternoon 2h 120, barcode block P44265A — the four 2020-10 reuse dirs
  print their printed-for-summer sitting dates exactly as the addendum-27
  re-adjudication records; WFM03-01 and WST03-01 qp.pdf blobs are
  byte-identical to the corpus 2020-06 dir QPs (the addendum-27 triple
  identity), WFM01/WFM02/WME01 are different scans of the same printed
  papers. q1-crop spot check (part markers (a)/(b)/(c), right-margin
  marks, answer rules, no footer) and the 1PR formulae-sheet page row
  green.
- Provenance note: the INDEX rows carry the frozen trim-v3 `NOTE_STR` per
  the byte-exact probe projections; the addendum-27 provenance (the
  printed-for-summer reuse; the PMT re-adjudication source) lives in the
  manifests' qp.pdf `source.note` fields (placed in 352ace05) and the
  rows' `source_pdf` sha256/bytes verify against those manifest entries
  (manifest==blob==source_pdf gate green per dir).

Wave G images commit `76170587` (149 files changed, 144 insertions: 144
PNGs + 5 INDEX edits), lean sparse restored, worktree clean. Wave H next
in this addendum.

### Wave H — QP append, 2015-06/4PH0-1PR on the patched lib (+31 PNGs), images commit `dc40b63b`

- **Lib patch** (commit `a10c6d2a`, pushed before Phase A per the wave-D/E/F
  convention): `FOOTER_RE` number→connector hard space → `\s+` and
  `marks?` → `[Mm]arks?` — the ratified third-instance generalization.
  **Pre-commit inertness battery 24/24** (`scripts/task46_30_lib_battery.py`,
  stage renders outside the repo, fresh interpreter each, threaded):
  gold A/B ×3 whole-tree byte-identical @`1580a83d04` (2020-06/4MA1-1H
  `fd785aa536faff92` = 29 PNGs + INDEX per tree — the "60 files" of the
  d1453792-era message is the A/B pair 2×30; 2016-01/2P `5889fd6e0b5ba98d`;
  2018-06/2P `ff52cdc7463b9537`); the addendum-23 footer-tolerance dir
  2015-06/2PR `fdbcdb8c25a2e40c` and the wave-F size13 dir 2018-01/2P
  `fbc3982d9674b43e` reproduce their probe projections byte-exact under
  the widened `FOOTER_RE`; **shipped v3 qp rows byte-verbatim ×14** across
  every trim-v3-lineage stamp — `@06cec79867` (2020-06 WME01/WFM01/WFM02/
  WFM03/WST03-01 + 2019-01 + 2019-10 WME01-01, modal route) / `@9ee54268ba`
  (2021-10/WFM03-01) / `@500635eb49` (2012-01/1P) / `@86e49759e2` (2014-01 +
  2017-01/1P) / `@1580a83d04` (2011-06/2P) / `@dc9d63e0f1` (2015-06/2PR
  task44 + 2018-01/2P size13) — with staged PNG rehashes vs the row
  records; MS-side inertness ×2 (`4fda87aa53d5f3fe`/`6b570c420e6ef54d` ==
  the wave-C staging digests; `FOOTER_RE` is referenced only inside
  `qp_footers`/`qp_footer_events` so MS rows are structurally immune); the
  2018-01/2P task44 clean refusal unchanged (TrimError "QP marker chain
  empty"); same-blob cross-check ×2 (the Wave G 2020-10/WFM03-01 +
  WST03-01 renders vs the shipped 2020-06 rows: qp.pdf blobs byte-identical
  per the addendum-27 triple identity → rows equal modulo the recorded
  session-bound metadata fields, PNG sha256 fields equal). Structural
  exclusions documented: the 3 broken-CMap OCR-route dirs parse footers
  via the untouched case-insensitive `FOOTER_RE_OCR` (as does the scanned
  2019-06/WMA12-01 dir); the v2-era/harvest stamps (`@41097cc15a`,
  `@59e881615b`, `@22b788076d`, `local:pp_harvest_work`) are not
  trim-v3-lib lineage rows.
- **Projection correction recorded at execution** (the addendum-29 table
  projected +35 rows / INDEX 65 → 100 from the FROZEN-lib probe render):
  the patched-vs-frozen A/B (mandated by the ratified gates) proves the
  widened `FOOTER_RE` also (a) recovers the three evaded marks entries
  exactly on their footer-bearing rows (q1 4 on `qp_q01_p03`, q7 13 on
  `qp_q07_p19_cont`, q10 12 on `qp_q10_p26_cont`; sum 91 → 120) and
  shortens those three crops (footer line excluded from the ink bbox:
  1493→1173 / 1600→451 / 1599→752 tall; the other 28 common files
  byte-identical; rows identical after stripping marks entries + the
  provenance head), and (b) suppresses the four frozen-lib artifact strips
  `qp_q01_p04_cont` / `qp_q07_p20_cont` / `qp_q10_p27_cont` /
  `qp_q10_p28_cont` — three overlap tails of pages already covered by the
  next question's base crop (`q02_p04` / `q08_p20` / `q11_p28`,
  byte-identical across the A/B; the q1 tail's lighting-circuit content
  visually confirmed fully contained in `qp_q02_p04`) plus the blank
  frame-only p27. The faithful patched-route output is therefore **31 rows
  = 2 page + 29 crops**, INDEX 65 → **96** (+31/−0).
- Phase A 0 failures: two fresh renders byte-identical (det2 tree
  `d579450adc4aa5d8`); the A/B recorded; census 31 rows, chain COMPLETE
  1..12, **marks exactly-once sum 120 == printed 120** ("The total mark
  for this paper is 120" exactly-once — the gate that refused under the
  frozen lib); schema parity; provenance manifest==blob==source_pdf
  `06ccccea7a`; HEAD prestate 65.
- Phase B 0 failures: third fresh render byte-exact; INDEX merge-append
  +31/−0 byte-verbatim (65 → 96; the 36 ms + 29 topical rows untouched);
  31 PNGs placed under `images/qp/`; whole-dir INDEX==tree; isolation only
  the 1 INDEX modified + 31 untracked confined; `git add --sparse`
  numstat +31/−0.
- Visual ratification recorded at execution: the 4PH0/1PR cover (re-used
  from the Wave G contact) and the q7 p19 footer-repaired crop — part
  (iii) + the average-speed answer line, footer excluded, no furniture.
- Rows carry `src.repo` `syllabai-pastpapers@a10c6d2ac0` (the lib commit
  at execution); the addendum-27 provenance (PMT re-adjudication source)
  lives in the manifest qp `source.note` (placed in 352ace05); the row
  `source_pdf` sha/bytes verify against it (manifest==blob==source_pdf
  gate green).

Wave H images commit `dc40b63b` (32 files changed, 31 insertions: 31 PNGs
+ 1 INDEX edit), lean sparse restored, worktree clean.

### Disposition

Both ratified waves executed and pushed: mathematics-2018 Wave G
(`76170587` + docs part 1 `035cb447`) and 4ph0 Wave H (`a10c6d2a` lib +
`dc40b63b` images + this docs record). **All 6 addendum-27 QP placements
are now imaged on the trim-v3 format of record**: +175 PNGs total (144 + 31
against the projected +179 — the −4 being the frozen-lib artifact strips
the ratified patch itself eliminates), 6 INDEXes grown by merge-append
only, zero manifest/pdf changes, zero source changes. The physics 4ph0
lane and the mathematics-2018 lane now carry no unimaged QP sides from the
addendum-27 placements.

Base `a10c6d2a`.


## The 11-lane imaging queue: corpus census + Phase-A probe + Wave I proposal (Task 46 addendum 31, 2026-11-30)

Operator directive: *"proceed with remaining"* (2026-11-30, gateway trace
1a228f69ebeed031). No recycle this session — at session open local main ==
origin/main == `e8f48491` (the addendum-30 tip), sparse-lean armed with the
recorded 4 patterns + 11 execution-dir extensions, status clean; the
recovery playbook was not needed. The remaining queue of record (per the
Task-44/45/46 queue updates) is the 11 zero-image humanities/commercial
IGCSE lanes + the `4x*` modular lanes, all on the committed trim-v3 stage.
This addendum: the corpus state census (zero mutation), the Phase-A
frozen-route probe on 22 representative dirs, and the Wave I proposal
(awaiting ratify).

### Corpus census at `e8f48491` (git plumbing + one temporary sparse extension, zero mutation)

- 6,758 manifest-holding unit dirs total. pearson-edexcel 3,225: INDEX 1,635;
  qp sources 3,173 with 1,629 imaged; ms sources 3,132 with 1,607 imaged;
  90,435 PNGs. cambridge-international 3,533: INDEX 1,862; qp imaged
  1,862/3,531; ms imaged 1,579/3,532; 45,889 PNGs.
- **Stamp census** (first row of every one of the 3,497 INDEX.jsonl blobs,
  materialized through a temporary sparse extension
  `past-papers/**/images/INDEX.jsonl` + `git sparse-checkout reapply`, then
  restored; scripts/task46_31_stamp_census2.py): CIE lanes (0580/9709/0620/
  9701/0625/9702) carry the repo-1/repo-2 harvest stamps
  (`SyllabAI/syllabai-experimental[-2]`) — the topical-crop lineage, not the
  pastpapers trim-v3 program; their ~1,669 qp + ~1,954 ms unimaged sides are
  a separate backlog out of this proposal's scope. **WPH/WBI11–16 still
  carry the v2-wave stamp `@2f97e4621a`** — the only W*11–16 families never
  redone to trim-v3 (mathematics-2018 `@06cec79867`, WCH11–16
  `@a31b702241`, 4sd0 `@96c4f41d6d`/`@f96c584a47` all trim-v3); 250 dirs
  flagged as a redo candidate for the operator's queue (no directive has
  ever named it). W*01–06 legacy science lanes carry repo-2-era stamps;
  4MA1-1H 2020-06 `@41097cc15a` is the gold-fixture lineage the trim-v3
  rebuild validated against (50/58 byte-identical, left in place); WMA01/
  WMB0/WMB1/WPS01/WEC01/WPH01 carry `@ab92cee62a`.
- Ledger `file-gap-sweep.csv`: 743 normalized, 105 planned (29 qp + 76 ms),
  139 `na:*` dispositions — the planned rows sit outside the imaging
  program's closed lanes.
- Per-lane zero-image block at the tip: the 11 queued lanes (4ec1 44, 4ac1
  41, 4bs1 40, 4cp0 38, 4cm1 36, 4it1 27, 4ea1 26, 4et1 24, 4ge1 24, 4hb0
  26, 4hb1 39 = 365 dirs), the 4x* modular lanes (28), GCE-2008 science ×3
  (225), and the old W* non-science lanes (WAC/WBS/WEC/WIT/YLA1/WPS02–04/
  4ba0/4eb0/4eb1/4ec0/4it0 ≈ 400); partial tails: legacy W*01–06 science
  (47–92%), 4ma0 96/111, 4ch0 40/44.

### Phase-A probe (scripts/task46_31_lane11_probe.py; stage `lane11_stage/` outside the repo)

- 22 dirs = first + last series of each lane (with their R-variants), frozen
  standard route both sides: `render_session(sides=('qp','ms') or existing
  side, ref_check='text', body_extent_mode='widest-family',
  qp_text_source='pdf', qp_scan='off', qp_marker_mode='task44')`; lib
  materialized from the HEAD blob (`ecfa03d3d5` == the `a10c6d2a`
  FOOTER_RE-tolerance lib of record); fresh interpreter per render;
  determinism ×2 whole-tree sha256 byte-exact; worktree clean verified
  before and after; report + stage trees outside the repo.
- **18/22 GREEN** with det2 ×2 byte-exact, complete marker chains, and
  footer marks parsed on every footer-bearing crop:
  4EC1-01/02R (1..4, 80), 4AC1-01 (1..18, 100) / 4AC1-02R (1..2, 50),
  4BS1-01/02R (1..4, 80), 4CP0-01 (1..6, 80), 4CM1-01R/02R (1..4, 80),
  4IT1-01 (1..5, 100), 4HB0-01 (1..13, 120, qp-only dir), 4HB1-01 (1..9, 90)
  / 4HB1-02 (1..7, 90), 4EA1-01 (1..7), 4EA1-02R (1..4, 120), 4ET1-02R
  (1..22), 4GE1-01 (1..6), 4GE1-02R (1..9), 4ET1-01 refused.
- **13/22 gate-clean** under the frozen marks gate (footer sum == printed
  total exactly): 4EC1 ×2 (80/80), 4AC1 ×2 (100/100, 50/50), 4BS1 ×2
  (80/80), 4CP0-01 (80/80), 4CM1 ×2 (80/80), 4IT1-01 (100/100), 4HB0-01
  (120/120), 4HB1 ×2 (90/90 both).
- **5/22 render green but hit the new CHOICE-SECTION marks class**: the
  footer events are real and per-question correct, but the papers instruct
  "Answer ONE/TWO question(s) only" sections, so the footer sum exceeds the
  printed candidate total by design — 4GE1-01 (111 vs 62; two-of-three
  25s + one-of-three 12s = 62 exactly), 4GE1-02R (240 vs 105; the 48-page
  QP + resource booklet, sections at 25/25/25 + 20/20/20 + 35/35/35 with
  per-section choice), 4EA1-01 (135 vs 90; answer-all 45 + one-of-two 45),
  4EA1-02R (120 vs 60; one-of-two 30 + one-of-two 30), 4ET1-02R (660 vs 60;
  answer TWO of 22 × 30). The selectable-subset sum equals the printed
  total in every case — a well-formed generalization, but it is new gate
  machinery and needs its own battery.
- **4/22 refusals** (frozen-route TrimError, probe stderr recorded in the
  stage report): 4CP0-02C 2026-06 (ref_check: the digital cover prints the
  `4CP0/2C` encoding; the padded manifest ref `4CP0/02C` never appears as a
  contiguous string — split/encoding-wording class, Task-44 lineage),
  4HB0-02 2019-01 (scanned QP, 14 text chars on pages 1-2 — the no-text-
  layer class; its identification is already wave-14 operator-ratified with
  the F12 encoding ruling, so `ref_check='ratified'` + the OCR route is the
  recorded disposition path), 4IT1-02 2025-11 (`QP marker chain empty` —
  gutter instrumentation class, addendum-23 lineage), 4ET1-01 2023-01
  (`QP: run max 13 != expected 1` — DP run gate, new sighting).

### Wave I proposal (awaiting operator ratify)

- **Wave I-a — frozen-route full-lane render** of the 11 lanes (365 dirs;
  qp-only/ms-only sessions render the existing side, v2-wave scope
  convention) with per-dir gates at execution: ref_check='text' (the two
  probe-evidenced text-class refusals queue), marker chain complete 1..N,
  the 10-gate QA, and the marks gate **frozen sum==printed** — choice-class
  dirs REFUSE under it and queue for Wave I-b rather than shipping wrong
  totals. Per-family images commits + a docs addendum 32 execution record;
  no lib change expected for this wave.
- **Wave I-b — the choice-section marks gate generalization**: a second lib
  commit gated on its own pre-commit inertness battery (4MA1 gold A/B ×3
  byte-identical, shipped v3 rows byte-verbatim across every stamp class,
  task44 refusal unchanged, the addendum-23/29 probe projections reproduced)
  — parse the section choice instructions, group footer events by section,
  gate on `selectable-subset sum == printed` (+ per-question marks exact);
  then re-run the queued choice-class dirs. Non-choice dirs stay on the
  default gate (battery proves inertness).
- **Wave I-c — the `4x*` modular lanes** (28 dirs, 2025-06 modulars) on the
  same frozen route, same gates.
- **Queue candidates flagged, not proposed here** (operator's call): the
  WPH/WBI11–16 v2→trim-v3 redo (250 dirs, the only W*11–16 families on the
  superseded stage — the stamp-census finding above); the legacy W*01–06
  science partial tails; the CIE unimaged backlog (different imaging
  lineage); the GCE-2008 science and old-W* non-science lanes; the Task-42-R
  docs rewrite.

Base `e8f48491`.

## Wave I executed: the 11-lane frozen-route render + the 4x* modulars
(Task 46 addendum 32, 2026-11-30)

Operator directive: *"Ratify"* (2026-11-30, gateway trace `1a22cd5012af15b9`) — ratifies the addendum-31 Wave I proposal
(`913db133`, base `e8f48491`). Sandbox recycle #6 on session open (local
main stale at `ab92cee`, worktree gutted, sparse lost): the recovery
playbook ran first — fetch, pure-ff `update-ref` to `913db133`,
sparse-lean re-arm from the recorded 4 patterns, `reset --hard` under
sparse, status 0. Preflight green (HEAD==origin==`913db133`; lib blob
`ecfa03d3d5` == the `a10c6d2a` FOOTER_RE-tolerance lib at HEAD/worktree/
stage; queue integrity 365+28 dirs; probe inputs blob-identical, 43
files; reference rows qp 27 (`2016-01/4PH0-1P`) / ms 22
(`2016-01/4PH0-2P`)).

Route of record (frozen, probe conventions): `render_session` both
existing sides, `ref_check='text'`, `body_extent_mode='widest-family'`,
`qp_text_source='pdf'`, `qp_scan='off'`, `qp_marker_mode='task44'`;
provenance head = the lib commit at execution = `a10c6d2ac0` (no lib
change in Waves I-a/I-c). MS-side fact of record (addendum-31 probe):
v3 MS question entries carry no `marks` key, so the frozen marks gate
(footer sum == printed total) runs on the QP side; MS side gates =
chain complete 1..M + schema + naming. Per-dir gates at execution:
determinism x2 whole-tree byte-exact, marker chains complete 1..N both
sides, the addendum-16 10-gate QA (census, INDEX==tree, full rehash +
dims, naming/page-field, chain, page order, schema parity vs the HEAD
reference rows, provenance vs manifest==blob==source_pdf, isolation,
HEAD prestate), and the frozen marks gate — **any dir failing the
marks gate refused and queued, never shipped with wrong totals**
(addendum-31 wording). Refusal classes recorded: `text` (ref_check
TrimError, healthy text layer), `scanned` (ref_check + <200 text
chars), `chain-empty` (addendum-23 lineage), `run-max` (DP run gate),
`choice-marks` (green render, QP footer sum != printed total — the
section-choice papers), `printed-none` (no unique printed total on the
QP cover), `no-qp` (ms-only-source dir, gate unratable), `other`
(stderr recorded).

Printed-total extraction: strict cover regex `total mark[s]? for this
(paper|unit) is N` + 2 fallbacks (`a total of N marks`, `total...N
marks`), exactly-one-unique-value on QP pages 1-2. Mid-Wave-I-c finding:
the modular covers print *"The total mark for this **unit** is 100."* —
the first regex was widened `paper` -> `(paper|unit)` (gate INPUT
extraction only; the ratified gate semantics unchanged); the 7
`4xmaf-4xmah` dirs re-classified from `printed-none` to **green 100==
100** on re-run. Contrast: the `4ET1` covers carry no printed total on
pages 1-2 at all (checked p1-3 on 2023-06/4ET1-01) — those dirs stay
`printed-none` (structurally the addendum-31 choice class: footer sums
480/660/640 = full question-total sums against 2-of-N answer rules).

### Probe A/B (the 22 addendum-31 probe dirs, re-rendered at execution)

The probe trees carry the docs tip `e8f48491cf` as src.repo; execution
rows carry the lib commit `a10c6d2ac0`. Recorded A/B for all 22: PNG
bytes **byte-identical** vs the surviving `lane11_stage` probe trees,
INDEX rows equal modulo `src.repo` (the Wave-H-class normalization).
A/B enforced as a hard gate inside per-dir Phase A (drift = Fail).

### Wave I-a — the 11 lanes (365 dirs)

| lane | dirs | placed | queued (classes) | PNGs | commit |
|---|---|---|---|---|---|
| 4AC1 | 41 | 39 | choice-marks 1, text 1 | +1454 | 5faecfb695 |
| 4BS1 | 40 | 38 | text 2 | +1696 | 44329e964c |
| 4CM1 | 36 | 27 | choice-marks 1, text 8 | +1129 | 0694d13d34 |
| 4CP0 | 38 | 14 | no-qp 2, other 3, run-max 1, text 18 | +610 | 741127f621 |
| 4EC1 | 44 | 42 | text 2 | +1953 | ec58e7059b |
| 4EA1 | 26 | 0 | choice-marks 25, run-max 1 | +0 | no commit (0 placed) |
| 4ET1 | 24 | 0 | printed-none 21, run-max 2, text 1 | +0 | no commit (0 placed) |
| 4GE1 | 24 | 0 | choice-marks 24 | +0 | no commit (0 placed) |
| 4HB0 | 26 | 20 | chain-empty 1, other 1, run-max 1, scanned 1, text 2 | +763 | f4ea96f247 |
| 4HB1 | 39 | 31 | run-max 7, text 1 | +1180 | 4a37fa4373 |
| 4IT1 | 27 | 16 | chain-empty 10, text 1 | +770 | a3f71db1b5 |
| **total** | **365** | **227** | | **+9555** | |

8 family images commits, **227/365 dirs placed, +9,555 PNGs**; 138
dirs queued. All 4 choice-structured or otherwise blocked lanes
(`4ea1`, `4et1`, `4ge1` fully; `4cp0` mostly) queued rather than
shipping wrong totals — the ratified refusal rule working as designed.

### Wave I-c — the 4x* modular lanes (28 dirs, 2025-06)

| lane | dirs | placed | queued (classes) | PNGs | commit |
|---|---|---|---|---|---|
| 4XBI1 | 2 | 2 | - | +98 | b30a795de9 |
| 4XCH1 | 2 | 2 | - | +86 | d7a0e6515c |
| 4XMAF-4XMAH | 8 | 7 | run-max 1 | +446 | 3fe2de6548 |
| 4XPH1 | 4 | 2 | run-max 2 | +52 | 5bec4657d8 |
| 4XSD1 | 12 | 8 | other 1, run-max 3 | +274 | ac3b62afa9 |
| **total** | **28** | **21** | | **+956** | |

5 family images commits, **21/28 dirs placed, +956 PNGs**; 7 dirs
queued (6 `run-max` MS-DP sightings, 1 `other` under-render guard).

### Execution notes

- Executor `scripts/task46_31_waveI_exec.py` (recycle-resumable: per-dir
  report entries, per-dir `placed` flags, `--limit` chunking); stage at
  `waveI_stage/` OUTSIDE the repo (inputs hash-object-verified vs HEAD,
  renders p1/p2/p3, report.json). Final verification
  `scripts/task46_31_final_verify.py`: ALL GREEN — 13 family commits,
  containment (adds only under the family images dirs, 0 mods/dels),
  per-dir INDEX==tree at each commit tree, PNG counts vs report,
  HEAD==origin/main.
- 4bs1 first Phase-B run was killed at the operator sandbox wall
  (10-min command cap; the `timeout | tail` pipeline masked the exit
  code, `commit` then correctly refused on the empty staged set — 0
  mutations in the gap, verified). Re-run resumed per-dir and closed
  clean; the placed-flag resume machinery was added for this.
- Every placed dir: render3 byte-exact vs render1, INDEX bytes
  verbatim, full placed QA (rehash + dims, naming, chain, page order,
  schema parity, provenance, whole-dir INDEX==tree); isolation gates
  (staged adds only, numstat +N/-0 per INDEX) before each commit.
- Visual cover ratification sample (4SC0 convention): 4HB0-01 2011-06
  q1 crop inspected — clean trim-v3 output (number white-out, furniture
  strip, ink-bbox).

### The Wave I-b queue (NOT executed this session)

**145 dirs queued** (138 I-a + 7 I-c): `chain-empty` 11, `choice-marks` 51, `no-qp` 2, `other` 5, `printed-none` 21, `run-max` 18, `scanned` 1, `text` 36.
The I-b scope of record = the choice-class dirs (72 total: 51
`choice-marks` with parsed printed totals + 21 `printed-none`, almost
all `4ET1`, whose covers carry no printed total at all) — requires the
ratified I-b machinery: the choice-section marks-gate lib commit (parse
section choice instructions, group footer events by section, gate on
selectable-subset sum == printed + per-question marks exact) gated on
its own pre-commit inertness battery (4MA1 gold A/B x3, shipped v3 rows
byte-verbatim across stamps, task44 refusal unchanged, prior probe
projections reproduced), then re-render of the queued dirs. The
non-choice queued dirs (73: `text` 36, `run-max` 18, `chain-empty` 11,
`scanned` 1, `no-qp` 2, `other` 5) stay on their recorded classes
(instrumentation routes / source gaps / operator rulings per the
addendum-23/29 lineage). Full queued dir list:

- **4ac1**: 2021-03/4AC1-021 (text); 2022-06/4AC1-01 (choice-marks)
- **4bs1**: 2021-11/4BS1-011 (text); 2021-11/4BS1-021 (text)
- **4cm1**: 2019-06/4CM1-02 (text); 2021-06/4CM1-02 (text); 2021-06/4CM1-021 (text); 2021-11/4CM1-01 (choice-marks); 2021-11/4CM1-02 (text); 2021-11/4CM1-021 (text); 2022-06/4CM1-01 (text); 2022-06/4CM1-02R (text); 2023-11/4CM1-01R (text)
- **4cp0**: 2019-06/4CP0-02 (run-max); 2020-11/4CP0-2A (text); 2020-11/4CP0-2B (other); 2020-11/4CP0-2C (other); 2021-06/4CP0-012 (text); 2021-06/4CP0-02C (text); 2021-06/4CP0-2A (text); 2021-06/4CP0-2B (text); 2021-06/4CP0-2C (text); 2022-06/4CP0-01C (text); 2022-06/4CP0-02A (text); 2022-06/4CP0-2A (text); 2022-06/4CP0-2B (other); 2022-06/4CP0-2C (text); 2023-06/4CP0-02A (text); 2023-06/4CP0-02B (text); 2023-06/4CP0-02C (text); 2023-06/4CP0-2A (text); 2023-06/4CP0-2B (no-qp); 2023-06/4CP0-2C (no-qp); 2025-06/4CP0-02 (text); 2026-06/4CP0-02A (text); 2026-06/4CP0-02B (text); 2026-06/4CP0-02C (text)
- **4ec1**: 2019-06/4EC1-021 (text); 2021-11/4EC1-011 (text)
- **4ea1**: 2022-06/4EA1-01 (choice-marks); 2022-06/4EA1-01R (choice-marks); 2022-06/4EA1-02 (choice-marks); 2022-06/4EA1-02R (choice-marks); 2023-01/4EA1-01 (choice-marks); 2023-01/4EA1-01R (choice-marks); 2023-01/4EA1-02 (choice-marks); 2023-01/4EA1-02R (choice-marks); 2023-06/4EA1-01 (choice-marks); 2023-06/4EA1-01R (choice-marks); 2023-06/4EA1-02 (choice-marks); 2023-06/4EA1-02R (choice-marks); 2023-11/4EA1-01 (choice-marks); 2023-11/4EA1-02 (choice-marks); 2024-06/4EA1-01 (choice-marks); 2024-06/4EA1-01R (choice-marks); 2024-06/4EA1-02 (choice-marks); 2024-06/4EA1-02R (choice-marks); 2025-06/4EA1-01 (choice-marks); 2025-06/4EA1-01R (run-max); 2025-06/4EA1-02 (choice-marks); 2025-06/4EA1-02R (choice-marks); 2026-06/4EA1-01 (choice-marks); 2026-06/4EA1-01R (choice-marks); 2026-06/4EA1-02 (choice-marks); 2026-06/4EA1-02R (choice-marks)
- **4et1**: 2023-01/4ET1-01 (run-max); 2023-01/4ET1-01R (run-max); 2023-01/4ET1-02 (printed-none); 2023-01/4ET1-02R (text); 2023-06/4ET1-01 (printed-none); 2023-06/4ET1-01R (printed-none); 2023-06/4ET1-02 (printed-none); 2023-06/4ET1-02R (printed-none); 2023-11/4ET1-01 (printed-none); 2023-11/4ET1-02 (printed-none); 2024-06/4ET1-01 (printed-none); 2024-06/4ET1-01R (printed-none); 2024-06/4ET1-02 (printed-none); 2024-06/4ET1-02R (printed-none); 2024-11/4ET1-01 (printed-none); 2024-11/4ET1-02 (printed-none); 2025-06/4ET1-01 (printed-none); 2025-06/4ET1-01R (printed-none); 2025-06/4ET1-02 (printed-none); 2025-06/4ET1-02R (printed-none); 2026-06/4ET1-01 (printed-none); 2026-06/4ET1-01R (printed-none); 2026-06/4ET1-02 (printed-none); 2026-06/4ET1-02R (printed-none)
- **4ge1**: 2022-06/4GE1-01 (choice-marks); 2022-06/4GE1-01R (choice-marks); 2022-06/4GE1-02 (choice-marks); 2022-06/4GE1-02R (choice-marks); 2023-06/4GE1-01 (choice-marks); 2023-06/4GE1-01R (choice-marks); 2023-06/4GE1-02 (choice-marks); 2023-06/4GE1-02R (choice-marks); 2023-11/4GE1-01 (choice-marks); 2023-11/4GE1-02 (choice-marks); 2024-06/4GE1-01 (choice-marks); 2024-06/4GE1-01R (choice-marks); 2024-06/4GE1-02 (choice-marks); 2024-06/4GE1-02R (choice-marks); 2024-11/4GE1-01 (choice-marks); 2024-11/4GE1-02 (choice-marks); 2025-06/4GE1-01 (choice-marks); 2025-06/4GE1-01R (choice-marks); 2025-06/4GE1-02 (choice-marks); 2025-06/4GE1-02R (choice-marks); 2026-06/4GE1-01 (choice-marks); 2026-06/4GE1-01R (choice-marks); 2026-06/4GE1-02 (choice-marks); 2026-06/4GE1-02R (choice-marks)
- **4hb0**: 2011-06/4HB0-02 (chain-empty); 2012-06/4HB0-01 (text); 2012-06/4HB0-02 (text); 2015-06/4HB0-02 (run-max); 2017-06/4HB0-01 (other); 2019-01/4HB0-02 (scanned)
- **4hb1**: 2019-06/4HB1-02 (run-max); 2020-06/4HB1-01R (run-max); 2020-06/4HB1-02 (run-max); 2021-11/4HB1-02 (run-max); 2021-11/4HB1-021 (text); 2022-01/4HB1-01 (run-max); 2024-10/4HB1-01 (run-max); 2025-06/4HB1-02 (run-max)
- **4it1**: 2019-06/4IT1-02 (chain-empty); 2020-06/4IT1-02 (chain-empty); 2021-06/4IT1-011 (text); 2021-06/4IT1-02 (chain-empty); 2021-11/4IT1-02 (chain-empty); 2022-06/4IT1-02 (chain-empty); 2023-06/4IT1-02 (chain-empty); 2023-11/4IT1-02 (chain-empty); 2024-06/4IT1-02 (chain-empty); 2025-06/4IT1-02 (chain-empty); 2025-11/4IT1-02 (chain-empty)
- **4xmaf-4xmah**: 2025-06/4WM2H-01 (run-max)
- **4xph1**: 2025-06/4WPH1-1P (run-max); 2025-06/4WPH1-1PR (run-max)
- **4xsd1**: 2025-06/4WSD4-1C (other); 2025-06/4WSD5-1P (run-max); 2025-06/4WSD5-1PR (run-max); 2025-06/4WSD6-1P (run-max)

Base `ec58e7059b` (post-Wave-I tip, 13 corpus commits on `e8f48491`).


## Wave I-b executed: the choice-section marks gate + the 72-dir choice-class re-render
(Task 46 addendum 33, 2026-12-01)

Operator directive: *"Proceed"* (2026-12-01, gateway trace `1a231dbbb74e2325`) —
proceeds with the remaining ratified work: the Wave I-b scope of record
(addendum-31 ratified machinery, queued of record by addendum 32 after Waves
I-a/I-c). Sandbox recycle #7 on session open (local main stale at `ab92cee`,
worktree gutted, sparse lost): the recovery playbook ran first — fetch,
pure-ff `update-ref` to `f766fe70`, sparse-lean re-arm from the recorded 4
patterns, `reset --hard` under sparse, status 0. The surviving session
artifacts (`waveI_stage/report.json` per-dir probe/execution stats,
`scripts/task46_31_final_verify.py`, `task46_31_gen_addendum32.py`) carried
the queue of record; the executor and battery were rebuilt against the
recorded conventions (the 46-W/46-Y executors lived outside the repo and
were lost to recycles).

### The 72-dir queue split: 70 choice dirs + 2 footer-gap re-classes

Rebuilding the queue from the Wave I report classes reproduced the addendum-32
record exactly (72 = 51 `choice-marks` + 21 `printed-none`; 4ac1 1, 4cm1 1,
4ea1 25, 4et1 21, 4ge1 24). Phase-0 validation of the choice-gate parser
against the recorded per-dir footer sums/printed totals
(`scripts/task46_31b_gate_probe.py`, staged inputs only, zero repo mutation)
root-caused TWO of the 51 `choice-marks` dirs as NOT choice papers at all —
the fourth instance of the recorded marks-token instrumentation class:

- `2022-06/4AC1-01`: q17 prints `(Total for Question 17= 15 marks)` — ZERO
  spaces between the question number and the connector (the addendum-30
  widening allowed 1+). The widened regex recovers q17:15 and the footer sum
  goes 85 -> 100 == printed 100 under the default gate.
- `2021-11/4CM1-01`: q2 prints `Total for Question 2 = 20 marks)` — the
  opening paren lost in print. Recovers q2:20, sum 60 -> 80 == printed 80.
  The dir's `TOTAL FOR SECTION A/B/PAPER = ... MARKS` furniture lines cannot
  match (case-sensitive `Total for Question` literal, no question number).

Both re-classes place under the widened DEFAULT gate; the remaining 70 dirs
are true choice-structured papers.

### The Wave I-b lib commit (`af69f34c`)

FOOTER_RE fourth-instance tolerance (number->connector `\s+` -> `\s*`,
leading `(` -> `\(?`) + pure-addition choice machinery: `_qp_lines`
(OCR-aware line service), `qp_choice_footers` (FIRST-wins per question —
the 4ET1/4EA1 answer part reprints question footers, marks identical; the
gate's section-span mapping must anchor on the question-bearing footer),
`qp_choice_gate` (parse the printed per-section answer rules, group footer
events by first-occurrence SECTION headers, gate on selectable-subset sum ==
printed + per-question exactness: full footer coverage, uniform option marks
per choice group, no question in two sections, consecutive letters, contents
master count honored). Default render paths untouched.

Pre-commit inertness battery ALL GREEN (`scripts/task46_31b_battery.py`,
stage `waveI_stage/battery/`): B1 the 4MA1-1H 2020-06 gold A/B x3
whole-tree byte-identical at BOTH routes; B2 A/B x1 on 12 dirs across the
seven stamp classes (`06cec79867`/`9ee54268ba`/`a31b702241`/`f96c584a47`/
`41097cc15a`/`ab92cee62a`/`a10c6d2ac0`) at both routes, fresh interpreter
per render; STRICT shipped-verbatim on the current-lib stamps (2019-01/
4HB0-01 + 2019-06/4AC1-01 Wave I rows; 2015-06/4PH0-1PR Wave H qp rows —
byte-verbatim incl. every PNG digest); the older stamps carry pre-Wave-H
geometry (WME01-01 2019-01 ms cont rows 42-43 shifted by the ratified
addendum-30 widening; frozen shows the IDENTICAL diff — zero new divergence,
recorded informational); B3 the task44 refusal unchanged (2025-11/4IT1-02
chain-empty TrimError byte-identical). Lib-level gate validation 72/72
(`task46_31b_lib_validate.py`). Battery route notes: WMA12-01 2019-06
(Task-44 scanned ratified class) and 4SD0-1CR 2019-06 (frozen-route DP run
gate) refuse as recorded — their stamp classes covered by siblings.

### The parsed rule-set of record (72/72 green)

| lane | dirs | parsed sections (rule) | gate |
|---|---|---|---|
| 4EA1 | 25 | a:ALL + b:1 x12 (printed 90); a:1 + b:1 x13 (printed 60) | selectable == printed |
| 4GE1 | 24 | a:2 + b:1 x12 (62/70); a:2 + b:1 + c:1 x10 (72/105); a:1 + b:1 + c:1 x2 (72) | selectable == printed |
| 4ET1 | 21 | a:1 + b:1 x11; a:1 + b:1 + c:1 x10 | printed-none: structure verified, derived 60/90 recorded |
| 4AC1/4CM1 | 2 | (footer-gap re-classes) | widened default: 100 == 100, 80 == 80 |

The 4ET1 booklet covers carry no printed total on pages 1-3 (re-confirmed);
their master counts (`Answer THREE questions:` / `Answer TWO questions:`)
and per-section clauses parse on the contents pages, the body SECTION
headers carry the per-section rules, and the answer-part header repeats are
excluded by first-occurrence anchoring.

### Phase A (72/72 placed) and Phase B (5 family commits, +4,852 PNGs)

Executor `scripts/task46_31b_waveIb_exec.py` (resume-safe per-dir report +
placed flags + lane/limit chunking; stage `waveI_stage/ib_render/` OUTSIDE
the repo): frozen route both sides (`ref_check='text'`,
`body_extent_mode='widest-family'`, `qp_text_source='pdf'`, `qp_scan='off'`,
`qp_marker_mode='task44'`), provenance head = the lib commit at execution =
`af69f34cc1`. Per dir: det2 x2 whole-tree byte-exact, the addendum-16
10-gate QA (schema parity vs the 2019-06/4AC1-01 Wave I reference rows,
provenance manifest==blob==source_pdf, HEAD prestate zero-image), the marks
gate, footer coverage == chain. ALL 72 GREEN — zero refusals, zero wrong
totals. Phase B (`scripts/task46_31b_waveIb_phaseB.py`): render3 byte-exact
per dir, INDEX.jsonl created new per dir (+N/-0), isolation gates (adds
confined to the family images dirs), per-family commits + push +
ls-remote verify:

| lane | dirs | rows/PNGs | commit |
|---|---|---|---|
| 4AC1 (footer-gap re-class) | 1 | 61 | 739d11776e |
| 4CM1 (footer-gap re-class) | 1 | 38 | 4c7b061464 |
| 4EA1 | 25 | 798 | c8492e843f |
| 4ET1 | 21 | 1909 | 757b209bc2 |
| 4GE1 | 24 | 2046 | aaaef5f2ab |

`scripts/task46_31b_final_verify.py` ALL GREEN on the pushed state: HEAD ==
origin == `aaaef5f2ab` (post-addendum-33 lands on top), lib commit touches
exactly the lib file, 5 family commits confined (+N/-0 adds only), per-dir
INDEX==tree at each commit tree, provenance `@af69f34c`, ledger/manifests
untouched. Final corpus census impact (computed from the surviving Wave I per-dir
sides record — 11 qp-only + 237 both-side dirs placed in I-a/I-c; I-b adds
72 qp / 71 ms with the single qp-only dir 2023-06/4EA1-01): pearson qp
imaged 1,949/3,173, ms imaged 1,915/3,132.

Execution lessons of record: the Phase-B render3 step must pin the
provenance head to the LIB commit (`af69f34cc1`) — images commits move HEAD
and the first 4CM1 render3 attempt diffed on `src.repo` only (caught by the
render3 == render1 byte gate, 0 mutations); the sparse-restore after each
family commit keeps the worktree lean; the surviving-stage-tree lesson
(46-W) extended: the Wave-I probe stage trees were lost to recycles, so the
battery's shipped-verbatim reference is the HEAD INDEX rows filtered to the
rows' own stamp (`src.repo == <stamp>`), which is the commit-free standard
that reproduces `task46_31_stamp_census2` semantics.

### Remaining queue after Wave I-b

The non-choice queued dirs stay on their recorded classes (73: `text` 36,
`run-max` 18, `chain-empty` 11, `scanned` 1, `no-qp` 2, `other` 5 —
instrumentation routes / source gaps / operator rulings per the
addendum-23/29 lineage). Flagged, not proposed: the WPH/WBI11-16 v2 ->
trim-v3 redo (250 dirs), the legacy W*01-06 science partial tails, the CIE
unimaged backlog, the GCE-2008 science and old-W* non-science lanes, the
Task-42-R docs rewrite.

Base `aaaef5f2ab` (post-Wave-I-b tip, 6 corpus commits on `f766fe70`).

## Wave J probe: the 73-dir non-choice queue classified on recorded routes (Task 46 addendum 34, 2026-12-03)

Operator directive: *"Proceed"* (2026-12-03, gateway trace `1a237970b21b7d05`) —
proceeds with the remaining queue of record (addendum-33 "Remaining queue after
Wave I-b": the 73 non-choice queued dirs on their recorded classes — `text` 36,
`run-max` 18, `chain-empty` 11, `scanned` 1, `no-qp` 2, `other` 5). Sandbox
recycle #8 on session open (local main stale at `ab92cee`, worktree gutted,
sparse lost): the recovery playbook ran first — fetch, pure-ff `update-ref` to
`cfa7b216`, sparse re-arm (lean patterns + the 73 queued dir extensions),
`reset --hard` under sparse, status 0; preflight green (HEAD == origin ==
`cfa7b216`; lib blob `d0dd1a2a55` == the `af69f34c` Wave I-b lib at
HEAD/worktree). The task46 harness scripts were lost to recycles (the
recorded lesson); the Wave J probe harness was rebuilt against the committed
lib only — `scripts/waveJ_worker.py` (fresh-interpreter render subprocess,
YAML manifest load, per-render summary: rows per kind, chain 1..N, per-question
footer marks, INDEX sha), `scripts/waveJ_probe.py` (resume-safe orchestrator,
report keyed `<dir>::<route>`), `scripts/waveJ_runmax_forensics.py` (read-only
DP/footer dumps), `scripts/waveJ_anatomy.py` (word-level anatomy) — committed
with this addendum so the tooling survives future recycles.

Queue integrity: the addendum-31/33 queued dir list re-parsed from this
document reproduces 145 queued = 72 choice (executed I-b) + 73 non-choice
exactly (class histogram verbatim). All 73 dirs resolved to tree paths under
`past-papers/pearson-edexcel/international-gcse/<subject>/<syllabus>/`; PDF
availability per sides record (qp 55/73, ms 60/73; the 2 `no-qp` dirs carry
ms.pdf only). 148 probe renders across three route iterations, fresh
interpreter per render, stage trees OUTSIDE the repo, zero repo mutation.
Probe base HEAD `cfa7b2164b`.

### Route matrix (probe of record)

| class | dirs | route probed | green | residual |
|---|---|---|---|---|
| text | 36 | `ref_check='ratified'` (Task-44 route) | **29** | 7 (second causes, below) |
| run-max | 18 | `ms_marker_mode='legacy24'` (addendum-23 route) | **11** | 7 (below) |
| other | 5 | `ref_check='ratified'` + `ms_marker_mode='legacy24'` | **1** (`2025-06/4WSD4-1C`) | 4 (below) |
| scanned | 1 | `qp_text_source='ocr'`, `qp_scan='raster'`, `ref_check='ratified'` (the recorded disposition path) | **1** | 0 |
| chain-empty | 11 | `qp_marker_mode='legacy24'` ± ms legacy24 | 0 | 11 (model-inapplicable, below) |
| no-qp | 2 | — (source gap) | 0 | 2 |

**42/73 dirs render green on recorded routes** — chains complete 1..N on every
rendered side, per-question footer marks recorded (4HB1/4HB0 90/60, 4AC1-021
50, 4CP0 80, 4WSD4/5/6 60, 4EC1/4BS1/4CM1 80, 4IT1-011 100, 4ET1-02R chain
1..22). The scanned dir (2019-01/4HB0-02) renders green both sides on the OCR
route in 62s (chain 1..6 both sides, marks 60). Legacy24 is mode-gated —
default paths untouched (the Wave I-b battery already proved default-route
inertness for the recorded modes).

### Wave J proposal (awaiting operator ratify)

- **J-a — text class, 29 dirs** on `ref_check='ratified'` (the Task-44
  operator-ratified identification route; these QP/MS covers carry split-ref
  wording or no literal reference text): 4ac1 2021-03/4AC1-021; 4bs1
  2021-11/4BS1-011, 2021-11/4BS1-021; 4cm1 2019-06/4CM1-02, 2021-06/4CM1-02,
  2021-06/4CM1-021, 2021-11/4CM1-02, 2021-11/4CM1-021, 2022-06/4CM1-01,
  2022-06/4CM1-02R, 2023-11/4CM1-01R; 4cp0 2021-06/4CP0-012, 2021-06/4CP0-02C,
  2021-06/4CP0-2A, 2021-06/4CP0-2B, 2021-06/4CP0-2C, 2022-06/4CP0-01C,
  2023-06/4CP0-02A, 2023-06/4CP0-02B, 2023-06/4CP0-02C, 2023-06/4CP0-2A,
  2026-06/4CP0-02A, 2026-06/4CP0-02B, 2026-06/4CP0-02C; 4ec1 2019-06/4EC1-021,
  2021-11/4EC1-011; 4et1 2023-01/4ET1-02R; 4hb1 2021-11/4HB1-021; 4it1
  2021-06/4IT1-011.
- **J-b — run-max MS sub-class, 11 dirs** on `ms_marker_mode='legacy24'`
  (QP frozen): 4hb1 2019-06/4HB1-02, 2020-06/4HB1-01R, 2020-06/4HB1-02,
  2021-11/4HB1-02, 2022-01/4HB1-01, 2024-10/4HB1-01, 2025-06/4HB1-02;
  4xph1 2025-06/4WPH1-1PR; 4xsd1 2025-06/4WSD5-1P, 2025-06/4WSD5-1PR,
  2025-06/4WSD6-1P. Root cause (word anatomy): the missing question labels
  print 14.1-14.2pt LEFT of the page anchor (e.g. 2019-06/4HB1-02 MS q3 '3'
  at x0=76.5 vs anchor 90.7 — window low side 76.7, missed by 0.2pt) —
  exactly the legacy24 class the addendum-23 route generalizes.
- **J-c — combined recorded routes, 1 dir**: 2025-06/4WSD4-1C on
  `ref_check='ratified'` + `ms_marker_mode='legacy24'` (both causes: cover
  text + MS label gap).
- **J-d — scanned class, 1 dir**: 2019-01/4HB0-02 on the recorded
  `ocr_raster`+`ratified` route (2019-06/WMA12-01 precedent, Task-44).
- Execution per the Wave I-b conventions: frozen route otherwise
  (`body_extent_mode='widest-family'`, `qp_text_source='pdf'` except J-d,
  `qp_scan='off'` except J-d, marker modes as above), provenance head = the
  lib commit at execution, per-dir det2 + the addendum-16 10-gate QA + marks
  gate + footer coverage == chain, per-family images commits + a docs
  addendum 35 record. Census projection: pearson qp 1,949 -> 1,980/3,173,
  ms 1,915 -> 1,945/3,132.

### Residue: 31 dirs with recorded root-causes (Wave K candidates, NOT proposed here)

Per-family word-level forensics recorded (dumps in the session stage,
`scripts/waveJ_anatomy.py` reproducible against the committed lib):

- **4CP0 MS candidate pollution (9 dirs: 2019-06/4CP0-02 run-max;
  2020-11/4CP0-2A/2B/2C; 2022-06/4CP0-02A/2A/2B/2C; 2025-06/4CP0-02)**.
  Three sub-classes of non-label digit admission: (a) 2020-11 template —
  the page-number footer prints INSIDE the label window ('N 16' pair at
  x0=56.6/75.0, y=794.2; hosted pages admit the bare page number as a
  label; the DP chains q1 + page numbers into `[1,4,5,...]` — verified
  admission on p4-p8 of 2020-11/4CP0-2A); (b) 2025-06 template — same
  admission at variable footer y=547.7 ('N 18' pair); (c) 2022-06 template —
  duplicate numbered answer-grid rows (p7-p11 labels 1,2,3,5,6 at the label
  x) poison the run; 2019-06 template — mark-column values admitted
  (p12-p26 marks 1/2/3/5 at x=57.3) + q3 label missing. Candidate Wave K
  instrumentation: footer-pair/baseline-digit exclusion in `ms_markers`
  (page-number pairs 'N 16'/'N 18' share their baseline with a second
  digit inside the window) + grid-row handling. Needs its own battery.
- **4IT1 task-structured QP (10 dirs: 2019-06..2025-11/4IT1-02)** — the
  marker-chain model is INAPPLICABLE: these practical papers have no gutter
  question numbers at all (20-page anatomy: 'Task A1'/'Task A2a'/'Task B1'
  bold headers in the body column, SECTION A/B dividers, inline '(2)' marks;
  the only gutter digits are page numbers below the frame, correctly
  rejected by the y-zone). "QP marker chain empty" is correct behavior;
  rendering requires a NEW task-header-anchored QP route (Task A*/B* block
  model) — new instrumentation + battery.
- **2011-06/4HB0-02 (chain-empty)** — old-template inline numbering
  ('2 Read the passage...' body numbers; no gutter chain). Same
  model-inapplicable family; body-number anchoring candidate.
- **2012-06/4HB0-01/02 (text residuals)** — question numbers print
  Regular-weight at x0=84-94 (zone high side 54.9; the only in-zone Bold
  digits are answer-line '9's) — non-gutter label geometry; body-anchored
  route candidate (same family as the 4ET1 Section-A label below).
- **2023-01/4ET1-01/01R (run-max)** — section-restart booklet: Section A q1
  label prints at x0=94 (outside the frame-relative zone), Section B
  restarts 1..13 in-gutter; the DP finds the 1..13 chain first and the run
  gate zips it against expected[0]=1 (`run max 13 != expected 1`). Two
  coupled fixes: document-order run decomposition + zone-outer Section A
  label handling.
- **2015-06/4HB0-02 (run-max)** — the DP chain is complete 1..6, but q6's
  footer prints '(Total Question 6 = 6 marks)' — the word 'for' missing —
  so the footer-derived expected structure undercounts ([5] vs chain 1..6).
  Fifth instance of the marks-token/footer-text tolerance class (after the
  fused '17= 15', the missing paren, and the addendum-30 widenings); a
  FOOTER_RE 'for'-optional widening recovers q6:6 (sum 60 == printed 60).
- **2017-06/4HB0-01 (other)** — chain complete 1..10; q7's total line
  prints 'Total 12' WITHOUT the word 'marks', so `ms_total_rows` (which
  requires total+marks) finds no bottom border for the q7 block and the
  under-render guard refuses. Sixth marks-token instance; a 'Total N' with
  marks-column number tolerance candidate.
- **2025-06/4WPH1-1P (run-max)** — q2's gutter digit prints Regular-weight
  (x0=42.5, size 12, MyriadPro-Regular) and the Bold gate rejects it
  mid-chain (q1/q3/q4 Bold pass). The scan route waives Bold for pure-scan
  QPs; this digital QP has a vector frame, so a separate bold-waiver
  instrumentation is the candidate.
- **2025-06/4EA1-01R (run-max)** — q5's label (x0=70.5) fails the
  leftmost-on-line rule (another word prints left of it on the baseline);
  chain breaks at 4. Leftmost-rule tolerance candidate; needs per-line
  forensics to design safely.
- **2025-06/4WM2H-01 (run-max)** — SOURCE DEFECT: the MS's q19 row is
  absent from the PDF text layer entirely (no '19' label word on any page;
  verified p19 carries only q18 continuation + 'Total 4 marks'; p20 jumps
  to '20'; the QP has q19 on p18). Not fixable by detection tolerance —
  source-gap closure route (official-MS replacement, addendum-7/28 lineage)
  is the disposition path.
- **no-qp 2023-06/4CP0-2B/2C** — the dirs hold ms.pdf only; the question
  papers were never ingested. Source-gap closure (QP fetch per the
  addendum-28 machinery) is the disposition path.

Base `cfa7b216` (post-addendum-33 tip).
## Wave J executed: J-a/J-b/J-c/J-d placed (Task 46 addendum 35, 2026-12-03)

Operator directive: *"Ratify"* (2026-12-03, gateway trace
`1a237e9a83b12d2d`) — executes the addendum-34 Wave J proposal in full:
J-a (29 text-class dirs on `ref_check='ratified'`), J-b (11 run-max dirs on
`ms_marker_mode='legacy24'`), J-c (2025-06/4WSD4-1C on the combined
recorded routes), J-d (2019-01/4HB0-02 on the scanned `ocr_raster` route).
Session open found the recycle had rolled the topical-repo clones'
`.git` snapshots back (the Oct-24 ODB era) while the lane-of-record clone
`syllabai-pastpapers` survived intact at `e0b2a611` with `origin/main`
ls-remote-verified equal — no recovery beyond verification; the Wave I-b
executor scripts were again lost to the recycle (the recorded lesson), so
the Phase-A/Phase-B executors were rebuilt as `scripts/waveJ_exec.py` /
`scripts/waveJ_phaseB.py` against the committed lib and the surviving
`waveJ_stage` probe state (probe_report.json projections of record).

### Phase A — 42/42 placed, zero refusals

Per dir: two fresh-interpreter renders (`det2`) on the recorded route into
OUTSIDE-repo stage trees, whole-`images/`-tree byte compare (the stage
dir's `_args.json`/`_result.json` are not corpus and are excluded — their
bytes embed the differing `out` path by design), then the addendum-16
10-gate QA: ok+route, det2 byte-exact, sides == files record == projection,
chains contiguous 1..max per side and equal to the addendum-34 projection,
marks gate (qp footer marks sum == the addendum-34 printed totals with
per-question coverage == chain; ms-only dirs must carry no qp marks;
4ET1-02R = the cover-paper class, chain-only 1..22), INDEX==tree,
rehash+dims per row, naming/page-field, schema parity vs the shipped
2019-06/4AC1-01 Wave I reference rows, provenance `syllabai-pastpapers@af69f34c` on
every row + manifest==blob==source_pdf re-verified, HEAD prestate
zero-image. Provenance head = the lib commit at execution `af69f34c`
(no lib change this wave: the lib blob @ `e0b2a611` == the `af69f34c`
Wave I-b lib, preflight verified). Group accounting: J-a 29,
J-b 11, J-c 1, J-d 1.

### Phase B — per-family images commits, pushed

Per lane: a third fresh-interpreter render per dir byte-compared against
the recorded Phase-A tree (render3 == render1), sparse-extend
(lean base + the lane dirs), worktree materialization, adds-only staging
confined to the lane dirs (`INDEX.jsonl` per dir + PNGs, zero
modifies/deletes), commit + push + ls-remote verification, lean sparse
restored, status clean.

| lane | dirs | routes | PNGs = rows | commit |
|---|---|---|---|---|
| 4AC1 | 1 | J-a | 9 | facc084c46 |
| 4BS1 | 2 | J-a | 38 | b08ac55fa5 |
| 4CM1 | 8 | J-a | 181 | 15e6c8572f |
| 4CP0 | 13 | J-a | 454 | 5435ae5080 |
| 4EC1 | 2 | J-a | 38 | a6bc12f2e6 |
| 4ET1 | 1 | J-a | 87 | 879f70eb78 |
| 4HB0 | 1 | J-d | 29 | e804546989 |
| 4HB1 | 8 | J-a+J-b | 293 | 48dc898276 |
| 4IT1 | 1 | J-a | 21 | d34d3174e1 |
| 4XPH1 | 1 | J-b | 54 | 8fe9ecf916 |
| 4XSD1 | 4 | J-b+J-c | 147 | c7351ea730 |

Totals: 42 dirs, 1351 PNGs = 1351 INDEX rows across 11
family commits; HEAD == origin == `5435ae5080`
ls-remote-verified per commit.

### Census impact (computed from the per-dir sides record)

Question-paper sides placed: 31; mark-scheme sides placed: 30.
Pearson full-paper census: qp 1949 -> 1980/3173,
ms 1915 -> 1945/3132 —
matching the addendum-34 projection exactly (31 qp / 30 ms sides
over 42 dirs; the 11 ms-only and 12 qp-only lane dirs complete their
other side, 19 both-side dirs land whole).

### Remaining queue

The 31 residue dirs of the 73 keep their addendum-34 taxonomy unchanged
(Wave K candidates: 4CP0 footer-pair/grid pollution x9, 4IT1
task-structured model-inapplicable x10, the 2011/2012/2015/2017 4HB0
marks-token and body-anchor classes, 2023-01/4ET1-01/01R
section-restart, 2025-06/4WPH1-1P Regular-weight gutter, 2025-06/4EA1-01R
leftmost, 2025-06/4WM2H-01 MS q19 source defect, no-qp x2 source gaps) —
each recorded with its word-level root cause; none proposed here.

Base `5435ae5080` (post-addendum-34 tip).
## Wave K probe: the 31-dir residue classified on candidate instrumentations (Task 46 addendum 36, 2026-12-03)

Operator directive: *"Proceed"* (2026-12-03, gateway trace
`1a237e9a83b12d2d` lineage; this session's gateway trace `1a239faa2f057991`)
— proceeds with the addendum-34/35 residue of record: the 31 Wave K
candidate dirs with their word-level root causes.

Session open: recycle #9 — local main stale at `ab92cee` (446 commits behind
origin) with the worktree GUTTED (55,277 tracked files staged as deleted;
only `.git` survived) and the waveJ_stage top-level probe JSONs
(`queue73_resolved.json`, `probe_report.json`) lost to the recycle. The
recovery playbook ran first: fetch (origin/main `9f1bf9ac3` = the
post-addendum-35 tip), sparse re-arm (docs + scripts), pure-ff
`reset --hard origin/main`, status 0; preflight green (HEAD == origin ==
`9f1bf9ac3b`; lib blob `d0dd1a2a55` == the `af69f34c` Wave I-b lib at
HEAD/worktree — no lib change since Wave I-b, matching the addendum-34
record).

Queue of record rebuilt: the 31 residue dirs re-resolved from the
addendum-34 taxonomy to tree paths (`scripts/wavek_resolve.py`;
`waveJ_stage/queue_k.json` outside the repo) — sides record qp+ms 23 /
ms-only 7 / qp-only 1 (`2011-06/4HB0-02`); the 2 no-qp K11 dirs carry
ms.pdf only. Sparse extended by the 23 involved session dirs; 0 missing
files materialized.

Baseline (frozen routes; K4 also on the addendum-34 v2 route
`ratified_qpleg24`; K1 also on `ratified_msleg24`): **all 29 renderable
dirs reproduce their addendum-34 recorded refusals verbatim** (2012-06/
4HB0-01/02 ref-mismatch then `QP marker run not 1..N: [9]` / `[8]`;
2023-01/4ET1-01/01R `QP: run max 13 != expected 1`; 2015-06/4HB0-02
`QP: run max 6 != expected 5`; 2017-06/4HB0-01 `MS q7: chain marker
rendered no rows (under-render guard)`; 2020-11/4CP0-2B/2C
`MS marker run not 1..N: [1, 4, 5, ...]`; 2011-06/4HB0-02 `QP marker chain
empty`; 2025-06/4WPH1-1P `QP: run max 1 != expected 8`; 2025-06/4EA1-01R
`MS: run max 4 != expected 7`; 2025-06/4WM2H-01 `MS: run max 18 != expected
27`; 4IT1-02 x10 `QP marker chain empty`).

Word-level forensics (`scripts/wavek_forensics.py`, `wavek_taskroutes.py`
+ the waveJ anatomy tooling against the committed lib; dumps in
`waveJ_stage/k_forensics/`) — the root causes sharpened:

- **K6** — q6's footer prints `(Total Question 6 = 6 marks)` (p14 y=454.3):
  the word 'for' is missing; the `(?:for )?` widening catches it, the two
  cover-furniture lines stay unmatched.
- **K7** — the q7 page carries the table header (`Question number | Answer
  | Accept | Reject | Marks`) but MISSES the inner border under it, so
  header + answer + `Total 12` merge into ONE border band; the header's
  'Marks' word (x0=718.6, y=62.5) marks the merged band as the q7 total
  row; `own_totals` includes the marker's own row (stop_ri == ri == 0) and
  the block crop degenerates empty -> the under-render guard.
- **K8** — the QP side is the Regular-weight gutter class (q2, digital QP);
  the MS side additionally carries the legacy24 class (labels 1.8-2.8pt
  left of the window low side, pages 5/11/12) — both recorded routes
  combined.
- **K9** — q5's label (x0=70.5) sits on the SAME baseline as the restarted
  table's capital 'Question' header word (x0=25.1): header furniture kills
  the leftmost rule AND the window high side misses by 0.4pt (70.5 vs
  anchor+45 = 70.1).
- **K1** — THREE sub-mechanisms (sharpening the addendum-34 hypothesis):
  (a) the 2020-11 + 2025-06 templates print the `N 18` page-footer pair
  INSIDE the label window (page number size 9.0 at x0=56.6; total-count
  '18' at 75.0/80.2) while the real labels print 11.04 — ms_markers has NO
  size gate; (b) `2019-06/4CP0-02` mixes bare part labels (`2(a)`, `4(a)`)
  with Q-prefixed ones (`Q2(c)(i)`, `Q3(b)`) — RE_MS_LABEL_SCI rejects the
  'Q' prefix, q3's only labels are missing, and the DP chains `[1,2,4,5]`
  (tie-break prefers the latest end; the trailing-stray trim then reports
  run max 2 vs expected 5); (c) the 2020-11/2022-06 MS layouts are
  NON-MONOTONIC in document order (algorithm tables first: 1(a,b,d), 3, 5;
  code-example tables later: 1(c), 2, 4, 6) — the strictly-increasing
  document-order 1..N run is structurally impossible.
- **K3** — the 2011-era P38752A template has NO vector frame and a non-A4
  page height; the frameless fallback window (x1 <= 90) misses the label
  column at x0=165.8 (MyriadPro-Bold size 12); the y-zone (17..797)
  already excludes the page numbers (y=972.4) and the Bold gate rejects
  the Regular-weight passage sub-numbers at the same column.
- **K5** — Section A's q1 label prints at x0=94 (frame.x0+59, Bold 12)
  outside the gutter zone; Section B restarts 1..13 in-gutter; the MS
  renumbers GLOBALLY (one continuous 1..13 run — Section A's task carries
  no separate MS table).
- **K2** — model-inapplicable confirmed by scan: all 10 sessions carry
  bold 'Task'+code headers (A1..A3 / B1..B5 with sub-parts) and SECTION
  dividers with inline '(N)' marks; no gutter numbers exist to chain.
- **K4** — mixed geometry (Bold gutter digits at x0=42.4 on some pages;
  Regular labels/values interleaved x0 84-135) — the body-anchored route
  design needs its own forensics session.
- **K10** — re-verified: no '19' in the label column on any page (the only
  standalone '19' words are body values at x0 148-428) — the MS q19 row is
  absent from the source text layer.

Candidate instrumentations (`scripts/wavek_patches.py` — stage-side
monkey-patches, opt-in per render, default paths untouched;
`scripts/wavek_worker.py` + `wavek_probe.py` fresh-interpreter orchestrator,
resume-safe, stage trees OUTSIDE the repo; harness committed with this
addendum for recycle-survival):

- **K6** — FOOTER_RE: 'for' made optional (pure-prefix widening).
- **K7** — render_ms exec-patch: a question's own total row is searched
  strictly BELOW the marker row (`range(ri + 1, nri)`) — inert on healthy
  dirs BY CONSTRUCTION (stop_ri == ri renders empty and refuses today);
  the last-inked fallback bottoms the block at the band border.
- **K8** — qp_markers `boldwaive`: the Bold requirement waived for digital
  QPs (vector frame present, scan_mode False); zone/size/regex/DP
  unchanged.
- **K9** — ms_markers `headerrow`: a candidate whose baseline carries the
  capital 'Question' header word skips the leftmost rule and gets window
  hi anchor+47; everything else unchanged.
- **K1a** — ms_markers size floor >= 10.0 on the candidate's covering span
  (real labels 11.04 / 10.02; the footer pair 9.0).
- **K1b** — RE_MS_LABEL_SCI: optional `[Qq]` prefix (part groups still
  REQUIRED, so bare 'Q3' cannot match).
- **K1c** — render_ms exec-patch `qsort`: first-occurrence-per-q selection,
  the q set must be exactly 1..N (== max(expected) when the QP side
  exists), document-order rendering, first marker page = min over the
  selection; else-branch verbatim.
- **K3** — qp_markers `oldtemplate`: when the frame is absent, the
  frameless fallback window widens to x1 <= 200 (frame present => verbatim
  task44).
- **K5** — qp+ms `booklet`: QP zone +65 / x1 cap +70 and doc-order run
  decomposition with restart-at-1 (per-run 1..n + expected prefix/max
  validation); MS doc-order decomposition with the multiset run-max match
  and the single-continuous-run acceptance for the globally-renumbered
  booklet MS.

Probe results (`waveJ_stage/k_probe/report.json`; 49 renders across the
baseline + candidate iterations, fresh interpreter per render, zero repo
mutation): **16/20 detection-class dirs render green on the candidate
routes** — chains complete on every side, qp footer marks recorded:

| dir | route | chains | qp marks | rows |
|---|---|---|---|---|
| 2019-06/4CP0-02 | k1b_qprefix | qp 1..5, ms 1..5 | 80 | 47 |
| 2020-11/4CP0-2A | k1ac_qsort + ratified | qp 1..6, ms 1..6 | 80 | 33 |
| 2020-11/4CP0-2B | k1ac_qsort | ms 1..6 | — | 23 |
| 2020-11/4CP0-2C | k1ac_qsort | ms 1..6 | — | 24 |
| 2022-06/4CP0-02A | k1c_qsort + ratified | ms 1..6 | — | 19 |
| 2022-06/4CP0-2A | k1c_qsort + ratified | qp 1..6, ms 1..6 | 80 | 32 |
| 2022-06/4CP0-2B | k1c_qsort | ms 1..6 | — | 23 |
| 2022-06/4CP0-2C | k1c_qsort + ratified | qp 1..6, ms 1..6 | 80 | 36 |
| 2025-06/4CP0-02 | k1a_sizefloor + ratified | ms 1..6 | — | 34 |
| 2011-06/4HB0-02 | k3_oldtemplate | qp 1..6 | 60 | 13 |
| 2023-01/4ET1-01 | k5_booklet | qp [1]+[1..13], ms 1..13 | 480 | 64 |
| 2023-01/4ET1-01R | k5_booklet | qp [1]+[1..13], ms 1..13 | 480 | 65 |
| 2015-06/4HB0-02 | k6_for_optional | qp 1..6, ms 1..6 | 60 | 29 |
| 2017-06/4HB0-01 | k7_own_total_row | qp 1..10, ms 1..10 | 120 | 55 |
| 2025-06/4WPH1-1P | k8_boldwaive_msleg24 | qp 1..8, ms 1..8 | 90 | 49 |
| 2025-06/4EA1-01R | k9_header_row | qp 1..7, ms 1..7 | 135 | 40 |

K2 x10 and K4 x2 refuse by design (model-inapplicable / body-anchored
route needed — Wave L); K10 + K11 are source gaps. Gold A/B inertness spot
checks (`scripts/wavek_goldab.py`; the same gold rendered frozen vs
patched, whole-tree byte compare — the 2023-06/4CP0-02A gold on its
recorded ratified route): **7/7 PASS** (K6, K7, K1b, K1a, K8, K9, K1c
else-branch all byte-identical to frozen).

### Wave K proposal (awaiting operator ratify)

- **K-a — 16 dirs on 9 instrumentations** (the table above). Execution per
  the Wave I-b/J conventions: the instrumentations land first as a LIB
  commit behind the mode gates with the pre-commit inertness battery (the
  Wave I-b battery suite: gold A/B x3, shipped-rows-verbatim on the
  current-lib stamps, task44 refusal unchanged), then det2 x2 +
  addendum-16 10-gate QA + marks gate, per-family images commits
  (adds-only staging, provenance = the lib commit at execution) + docs
  addendum 37. Census projection: pearson qp 1,980 -> 1,991/3,173,
  ms 1,945 -> 1,960/3,132 (11 qp / 15 ms sides over the 16 dirs).
- **K-b — source-gap dispositions (3 dirs)**: `2025-06/4WM2H-01`
  official-MS replacement (addendum-7/28 lineage);
  `2023-06/4CP0-2B/2C` QP fetch (addendum-28 machinery) — acquisition
  wave after K-a.
- **Wave L (flagged, NOT proposed)**: the K2 task-header-anchored route
  (10 dirs — new task-block INDEX semantics, needs its own design +
  battery) and the K4 body-anchored route (2 dirs — mixed Bold/Regular
  geometry needs its own forensics session).

Base `9f1bf9ac3` (post-addendum-35 tip).

## Wave K executed: K-a 16 dirs placed on the K lib (Task 46 addendum 37, 2026-12-03)

Operator directive: *"Ratify"* (2026-12-03, gateway trace
`1a23d0c28b379b45`) — the addendum-36 K-a proposal EXECUTED: the Wave K
lib commit (`bd4224af`) + the compound-mode lib amendment (`b016e603`),
Phase A 16/16 dirs ALL GATES GREEN (586 renders == the addendum-36
projection), 5 family images commits (+586 renders + 16 INDEX.jsonl =
602 files), provenance `@b016e603a0` on every row; docs addendum 37 (this
section). HEAD==origin verified at each push.

Session open: recycle #10 — local main stale at `ab92cee` with the
worktree GUTTED (55,277 tracked files staged as deleted) and sparse lost.
The recovery playbook ran first: fetch (origin/main had moved to
`444a09da` = the addendum-36 tip), sparse re-arm (lean base `/*`, `!/*/`,
`/docs/`, `/scripts/`), pure-ff `reset --hard origin/main`, status 0.
Preflight green: HEAD==origin==`444a09da`; lib blob `d0dd1a2a55` == the
`af69f34c` Wave I-b lib at HEAD/worktree (no lib change since Wave I-b);
the Wave K probe stage trees (`waveJ_stage/k_probe/`, `k_forensics/`,
`k_goldab/`, `queue_k.json`) survived the recycle under `waveJ_stage/`.

**Lib commit `bd4224af`** — the 9 probe instrumentations land natively
behind the mode gates (transplanted verbatim from the committed
`scripts/wavek_patches.py` probe implementations by
`scripts/task46_36_lib_patch.py`, 15 exact-anchor edits, each asserted
count==1 on the `d0dd1a2a55` blob): FOOTER_RE 'for' optional (K6, fifth
marks-token instance); RE_MS_LABEL_SCI optional `[Qq]` prefix with part
groups still REQUIRED (K1b); render_ms own-total-row strictly-below-marker
(K7, default-path single-line, inert on healthy dirs BY CONSTRUCTION);
qp_markers modes `boldwaive`/`oldtemplate`/`booklet` (K8/K3/K5);
ms_markers modes `headerrow`/`sizefloor10` (K9/K1a) +
`_on_header_baseline`; render_ms `qsort`/`booklet` run models (K1c/K5-ms);
render_qp `booklet` docruns (K5-qp). Pre-commit Wave I-b battery suite ALL
GREEN (`scripts/task46_36_battery.py`; frozen = repo lib `d0dd1a2a55`,
patched = stage `waveJ_stage/lib_k/scripts`, fresh interpreter per render,
2-way parallel):
- **B1 gold A/B x3** whole-images-tree byte-identical both variants:
  2020-06/4MA1-1H (`9f49cf49e8d72145` x3) + 2023-06/4CP0-02A
  (`7ccfb431988f9dce` x3, the Wave K probe gold on its ratified ref).
- **B2 shipped A/B x1 on 12 dirs** across the trim-v3 stamp classes
  (@a10c6d2ac0 Wave I-a x4, @af69f34cc1 Wave I-b/J x5, @41097cc15a math
  gold, repo-2-era 4PH0-1PR, 2 frozen-route refusals): 10 tree
  byte-identical + 2 refusal-identical.
- **B2 STRICT shipped-verbatim 5/5** on the current-lib `@af69f34c`
  stamps: rows byte-equal vs the HEAD INDEX + PNG blob rehash-equal —
  2022-06/4EA1-01 (35 rows), 2023-06/4CP0-02A (37), 2025-06/4EA1-01 (39)
  on the default route; 2021-06/4CM1-021 (20) + 2022-06/4CM1-02R (30) on
  their recorded Wave J `ratified+msleg24` route.
- **B3 refusal classes error-identical** frozen vs patched: 2025-11/
  4IT1-02 task44 chain-empty (the Wave I-b B3 refusal of record),
  2012-06/4HB0-01 (K4 text), 2025-06/4WM2H-01 (K10 run-max). The Wave L
  classes (K2 x10, K4 x2) and the K10/K11 source gaps carry NO
  instrumentation and refuse as recorded.

**Phase A first pass — the composite-patch semantics gap caught and
fixed BEFORE any placement** (zero repo mutation): the G3 probe-equality
gate diverged on 2020-11/4CP0-2B/2C (exec rows 35/37 vs the probe of
record 23/24; 2020-11/4CP0-2A masked it by selection order). Root cause:
the probe's COMPOSITE `K1a+K1c` route applies the K1a covering-span size
floor for ANY ms_markers mode (stage-side wrapper semantics), while the
`bd4224af` native integration gated the filter to `sizefloor10`-only —
without it the 2020-11 templates' 9.0pt page-footer pair enters the qsort
first-occurrence selection. **Lib amendment `b016e603`**: compound marker
modes — ms_marker_mode strings split on '+' into a mode SET
(`'sizefloor10' in _modes` filter membership, `'headerrow' in _modes`
window/acceptance membership; render_ms qsort/booklet branches on
membership), so `qsort+sizefloor10` = the probe's composite route exactly;
single-mode behavior bit-for-bit unchanged. Amendment battery ALL GREEN
(frozen = the `bd4224af` lib): B1 gold A/B x3 (`7ae02dbf11cbfacd` /
`d2b8a787625befa5`), B2 x12, verbatim 5/5, B3 x3.

**Phase A on `b016e603`** (`scripts/task46_36_wavek_exec.py`; stage
`waveJ_stage/k_render/` outside the repo; det2 x2 fresh-interpreter
renders per dir): **16/16 dirs ALL GATES GREEN** — G1 no refusal, G2 det2
byte-exact trees, G3 probe-tree equality modulo the provenance stamp +
per-file PNG digest equality, G4 schema parity vs the 2019-06/4AC1-01
Wave I reference row keys, G5 stamp `syllabai-pastpapers@b016e603a0` on
EVERY row + src.path + source_pdf sha == the repo blob, G6 prestate
zero-image, G7 INDEX==tree, G8 projections == the addendum-36 record
(rows/kinds/page/cont/chain/marks_sum/pngs per side), G9 chain complete
1..max, G10 marks-vs-printed where the probe recorded totals. 586 renders
total == the addendum-36 projection (per-dir: 47+33+23+24+19+32+23+36+34
4CP0, 13+29+55 4HB0, 64+65 4ET1, 49 4XPH1, 40 4EA1).

**Phase B** (`scripts/task46_36_wavek_phaseB.py`): per dir render3
fresh-interpreter byte-exact vs render1 (provenance head PINNED to the
lib commit `b016e603` per the Wave I-b lesson), adds-only staging
CONFINED to the family dirs (name-status all-A asserted, worktree clean
outside), commit + push + ls-remote per family: **267f7058 images(4CP0)
(9 dirs), 8e95d246 images(4HB0) (3), 23fde4c5 images(4ET1) (2),
f7b48aba images(4XPH1) (1), bd6b1d5e images(4EA1) (1) = 16 dirs, +586
renders + 16 INDEX.jsonl = 602 files**. Commit-message count convention
note: the 4CP0 commit message says "280 question renders" — the count
includes the 9 INDEX.jsonl files (271 renders + 9 INDEX = 280 staged
paths); the recorded render count of 271 stands; no history rewrite
(append-only push discipline).

Census COMPUTED from the per-dir sides (11 qp / 15 ms over the 16 dirs):
**pearson qp 1,980 -> 1,991/3,173, ms 1,945 -> 1,960/3,132** — == the
addendum-36 projection exactly.

REMAINING (of record): **K-b — the 3 source-gap dispositions**
(`2025-06/4WM2H-01` official-MS replacement per the addendum-7/28
lineage; `2023-06/4CP0-2B/2C` QP fetch per the addendum-28 machinery —
acquisition wave next) + **Wave L flagged NOT proposed** (K2
task-header-anchored route x10 — new task-block INDEX semantics; K4
body-anchored route x2 — mixed Bold/Regular geometry) + the
flagged-not-proposed backlog (WPH/WBI11-16 v2->trim-v3 redo 250 dirs,
legacy W*01-06 tails, CIE backlog, GCE-2008 science, old-W* non-science
lanes, Task-42-R docs rewrite). Persisted recycle-reusable tools
(scripts/, committed with this addendum): `task46_36_lib_patch.py`,
`task46_36_lib_patch2.py`, `task46_36_worker.py`,
`task46_36_battery.py`, `task46_36_wavek_exec.py`,
`task46_36_wavek_phaseB.py`, `task46_36_final_verify.py`; stage trees
`waveJ_stage/{lib_k,lib_v1,battery_k,k_render}/`.

Base `b016e603` (the Wave K lib amendment tip); final verify
`scripts/task46_36_final_verify.py` ALL GREEN on the pushed state.

## Wave K-b executed: 2 QP source-gaps closed + the 4WM2H-01 MS investigation recorded NEGATIVE (Task 46 addendum 38, 2026-12-03)

Same ratified directive as addendum 37 (*"Ratify"*, gateway trace
`1a23d0c28b379b45`): the K-b source-gap dispositions executed per the
addendum-28 machinery (acquisition wave after K-a). Zero render/imaging
changes (the addendum-28 convention: imaging the newly-placed sides is
out of scope of the disposition wave).

### 4CP0-2B/2C QP fetch — PLACED (corpus commit `1b153733`)

The published June 2023 4CP0 Paper 2 question paper is ONE document
shared by the 2A/2B/2C variant windows: the DAM file
`4cp0-2a-que-20230608.pdf` (cover prints the generic `4CP0/02`,
papercode P72938A, 24 pp, 663,665 B, sha `871ccbc7...`). Evidence:
- **sha triple identity** (the addendum-28 standard): a FRESH
  qualifications.pearson.com fetch == the in-repo 2023-06/4CP0-2A
  wave-1 manifest record (`871ccbc7...`) == the placed copies.
- **content parity against the variant MSs**: the 4CP0/2B MS
  (`130378d9...`, the in-repo blob) and the 4CP0/2C MS mark the SAME
  six-question 80-mark structure as the QP footers
  (10/11/15/14/10/20): q1 is the debit/credit table with the SAME
  Figure-1 values (10.23, 128.35) the MS guidance cites; q6 is the
  same 20-mark levels-based task (A1..A9+). The PMT mirror
  ("June 2023 QP - Paper 2", P72938A, 328,556 B) is the SAME document
  recompressed (text similarity 0.995, same figures/totals).
- **corpus precedent**: the 2021-06/4CP0-2C and 2022-06/4CP0-2C dirs
  were normalized on exactly this pattern (the generic Paper-2 QP
  backing the variant dirs — ledger rows 113/121).
- DAM sweeps for variant-specific QUE files (hyphen + underscore
  spellings, 2023-05-15..2023-11-01 dates) all miss (200 only for the
  2a QUE); the variant QPs were never separately published.

Placement: qp.pdf placed into both dirs (bytes == the DAM record);
both manifests re-sourced with official publisher provenance
(materials==2, YAML re-parse green, disk==manifest sha/size, the
shared-QP disposition note recorded verbatim);
`docs/ledger/file-gap-sweep.csv` rows 124/125 re-statused
planned -> normalized with the DAM URL. Gates: prestate
manifest+ms-only x2, status confined to 5 paths, blob sha asserts.
Persisted tool: `scripts/task46_36_kb_place.py`.

### 4WM2H-01 official-MS replacement — INVESTIGATED, NEGATIVE

The K10 gap of record ("MS q19 row absent from the source text layer")
is a defect of the OFFICIAL Pearson artifact itself:
- the in-repo `ms.pdf` IS the official DAM file
  `4wm2h-01-rms-20250821.pdf` — byte-identical to a fresh fetch
  (sha `53c10288...`), so no better copy of the SAME artifact exists;
- the official export's text layer carries the scheme tables for
  q1..q18 and q20..q24 (29 pp) while pages 26-27 carry 13+9 embedded
  images — the q19 row is IMAGE-RENDERED in the official PDF;
- no alternate official artifact exists: the DAM rms/ms date sweep
  (20250605/06, 20250821/22/25, 20250901, 20251101, `4wm2h01-*`
  spelling) all miss (302/404), and no mirror carries a different
  export batch (PMT modular-folder probes 404; SME CDN 403).
Disposition: **no replacement possible** — the dir stays queued for an
MS-side OCR route probe (the Wave J J-d ocr_raster precedent extended
to the MS side — a render-route instrumentation, NOT a source
acquisition; flagged for the Wave-L-class process, not proposed here).

### Census effect

mathematics-2018/4cp0 source gaps: 2023-06 4CP0/2B + 4CP0/2C QP gaps
closed (qp+ms complete in both dirs). The pearson side-records now:
the 4cp0 lane's 2023-06 02A/02B/02C duplicate-naming dirs keep their
own dispositions (out of K-b scope). REMAINING of record after K-b:
Wave L flagged NOT proposed (K2 task-header route x10, K4 body-anchor
route x2, K10 4WM2H-01 MS-side OCR route) + the flagged-not-proposed
backlog (WPH/WBI11-16 v2->trim-v3 redo 250 dirs, legacy W*01-06 tails,
CIE backlog, GCE-2008 science, old-W* non-science lanes, Task-42-R
docs rewrite) + the newly-placed 4CP0-2B/2C QP sides need their own
route probes before imaging (per the addendum-28/29 convention).

Base `1b153733` (the K-b corpus commit).

## Wave L probe: the K2 task-header route, the K10 MS OCR route, the K11b ratified-route renders classified (Task 46 addendum 39, 2026-12-04)

Operator directive: *"Proceed with wave L"* (2026-12-04, gateway trace
`1a2404db3fd127b5`, session `web-0f4fd8ca`) — proceeds with the Wave L
scope of record from addenda 36-38: the K2 task-header x10, the K4
body-anchor x2, the K10 4WM2H-01 MS-side OCR route, and route probes for
the newly-placed 2023-06/4CP0-2B/2C sides.

Session open: recycle #11 — local main stale at `ab92cee`, worktree gutted
(55,277 tracked paths staged as deleted), sparse lost; `waveJ_stage`
survivors reduced to `battery_k/`, `k_render/`, `kb_sources/` (the Wave-K
probe trees and `sparse_base.txt` recycled away; the rebuild-from-record
discipline applied, as in Waves J/K). Recovery playbook: fetch (origin/main
`839584c7` = the addendum-38 tip), sparse re-arm, pure-ff `update-ref` +
reset, status 0. Preflight green: HEAD == origin == `839584c7`; lib blob
`27c403c941cf` @HEAD == the `b016e603` Wave-K amendment blob (no lib change
since).

Environment lesson of record (recycle-reusable): extending sparse by the
13 session dirs materializes the siblings' `images/` PNG blobs too — a
partial-clone serial blob-fetch the `read-tree -mu`/`reset --hard` path
cannot finish inside the tool-call wall (three kills, stale
`.git/index.lock` each time; index flags pass alone reached 184,035
entries at 100% before the wall). The working alternative: keep the sparse
lean, `git cat-file blob` the 45 needed qp/ms/manifest blobs (all local —
verified by one `--batch-check` pass, zero missing) into the stage, and
point the worker at the stage paths (`repo_dir`/`head_sha` stay metadata;
`render_session` opens the PDFs from the given paths only).

Queue of record resolved 15/15 to tree paths (`waveL_resolve.py`;
`waveL_stage/queue_l.json`): K2 x10 = `4it1` 2019-06..2025-11 `/4IT1-02`
(qp+ms, no images), K4 x2 = 2012-06/4HB0-01/02, K10 = 2025-06/4WM2H-01,
K11b x2 = 2023-06/4CP0-2B/2C (qp+ms after the K-b placement, no images).

### Baseline (frozen routes): 17 renders, every refusal of record verbatim

- K2 x10 frozen: `QP marker chain empty: no gutter markers admitted ...`
  (all ten, 0.9-1.7s each).
- K4 x2 frozen: `page-1/2 text does not carry the paper reference`
  (the CID-garbled 2012 cover text layer); `ratified_qpleg24`:
  `QP marker run not 1..N: [9]` / `[8]` — the recorded geometry.
- K10 frozen: `MS: run max 18 != expected 27` (16.4s full render).
- K11b x2 frozen: `page-1/2 text does not carry the paper reference` —
  the recorded 4CP0 digital-cover encoding class (the text ref_check).

### K11b (2023-06/4CP0-2B/2C) — ratified route GREEN x2, execution-immediate

`ref_check='ratified'` (the 02A sibling's route): both dirs render BOTH
sides — 53 rows each (4 page + 49 crops), chains qp 1..6 + ms 1..6, qp
footer marks 80 (10/11/15/14/10/20 — the recorded Paper-2 structure), ms
side marks-free like the 02A sibling. The qp blob is the K-b placement:
sha256 `871ccbfc74b15b0f...` — NOTE: the addendum-38 prose prints
`871ccbc7...`, a transcription typo (the manifest of record and both
placed copies carry `871ccbfc...`; blob == manifest render-asserted;
docs-only observation, no blob-plane action).

### K2 forensics — the 4IT1-02 task-structured template, all 10 sessions

QP: bold MyriadPro-Bold 12.0 `Task A1/B1` headers at x0=42.5 (body-content
bold 'Task' spans at x>=190 excluded by column), per-task footers
`(Total for Task X = N marks)` + SECTION/PAPER total lines. MS: table
schemes with a `Task`/`TASK` header column and `[A-B]d+` codes; four
template variants mapped word-level:

- 2019-06 (oldest): `TASK` caps header, blocks start at SUB-PART labels
  (`A1a`), totals print `Total mark(s) for Task X` variants (singular/
  plural) — 7/7 totals after widening.
- 2021-11: **the official MS mislabels one table header** — the A2 block
  (content = the QP's Task A2 presentation scheme, total row
  `Total for Task A2 | 17` == the QP footer A2=17) carries the header
  `B1 Presentation`. Identification correction by total-row evidence;
  the real B1 sits later with a lowercase-t `Total for task B1`.
- 2023-06: B3's total splits across sub-part rows (`B3a` 2 + `B3b` 4).
- 2023-11: Task B2's footer prints ALL-CAPS `(TOTAL FOR TASK B2 = 4
  MARKS)` (a case-variant of the marks-token lineage, now task-level).
- 2024-06: the QP prints NO `Task B2` HEADER (headers A1,A2,A3,B1,B3,B4)
  while its own footers still print all 7 task totals incl B2=4 — QP-side
  header typeset skip; the MS keeps 7 blocks.
- 2025-11: B1's answer text references "Task B4" at the ANSWER column
  (x=97.6 = anchor+40) — the first taskheader MS pass chained it as a
  block start (run max 6); the label window tightened to anchor+20.

Route (stage patches `waveL_patches.py` K2): QP markers = word-paired
`Task`+code bold headers (x0<60, split-span safe, first-occurrence
doc-order chain); MS markers = **total-row-driven block plan** — blocks
identified by their `Total (marks?) for Task X` rows (ground truth that
survives the 2021-11 misprint and the 2023-06 split), block start = the
first label-column code word after the previous total row (cross-references
sit BEFORE the block's own total row and are skipped by construction),
served to the frozen machinery through a `render_ms` wrapper
(`ms_marker_mode='taskheader'`; `expected_runs=None` — the QP-derived cap
would filter the 2024-06 7th MS block; the plan's chain is
self-validating doc-order 1..N).

Probe: **10/10 dirs GREEN on `k2_taskheader`** (qp+ms; 38-50 rows/dir,
447 K2 rows total, chains qp=ms 1..7 except 2024-06 qp 1..6/ms
1..7 — the recorded header-skip class). det2 fresh-interpreter re-render
BYTE-IDENTICAL (2025-11, 39 files). Visual check (raster Read): the q01
crop carries the full task block A1..A1b with marks brackets and the task
footer at the bottom — the recorded route convention. Marks evidence:
case-insensitive QP footer parse == MS total rows PER TASK in ALL 10
sessions (each side sums to the printed 100; `k2_qp_footers_ci.json` +
`k2_ms_totals_widened.json`). Gold inertness: 2020-06/4MA1-1H rendered
frozen vs K2-patched vs K10-patched — whole-images-tree BYTE-IDENTICAL
(`26b2c6402685c873`, 59 rows) — mode gates hold.

### K10 forensics — the 2025-06/4WM2H-01 q19 defect, corrected

The addendum-38 image claim re-attributed: p19 (q19's row) carries NO
images and NO '19' — the label CELL IS EMPTY in the official export's
text layer while the row content (scheme table, M1/M2/A1 rows, marks 4)
is present as text; the pp26-27 "13+9 embedded images" are q26's
equation-glyph fragments (`26(a)`/`26(b)` labels present). The MS text
labels span 1..18 + 20..27; the expected 27 == the QP side max.

Route (`K10` patch, `ms_marker_mode='msocr'`): a `render_ms` wrapper
derives the missing labels as the ascending numbers absent from the
text-layer label set (here [19]), locates the carrier rows (label-less
`Question`-headed table pages between labeled pages), and injects a
synthetic label word at the label-column position (modal offset vs the
page's own `Question` anchor, first content row below the header) via
`lib.attach_ocr_text` — the frozen markers/borders/block machinery then
runs unchanged on the merged word map.

Probe: **GREEN** — 88 rows (6 page + 82 crops), chains qp 1..27 + ms
1..27, qp footer marks 100. det2 BYTE-IDENTICAL (89 files). Visual check:
the `ms_q19_p19` crop carries the full q19 scheme rows (label column
empty as in the source — the synthetic label exists in the word map only,
never as ink). Gold inertness: see the K2 A/B above.

### K4 — forensics evidence recorded, route still flagged (NOT proposed)

2012-06/4HB0-01/02: the QP is a CID-garbled-text digital PDF (frozen
ref_check refuses; the ratified route reaches the geometry) with a vector
frame (x0=34.9) and question numbers printing at MIXED columns page by
page — Bold gutter digits at x0=42.4 on some pages (p14/p15), Regular
labels at x0=85.7 (p5) and x0=111.7 (p8/p13/p21) — exactly the
addendum-36 "mixed Bold/Regular geometry" record, now quantified. The
body-anchored route design needs its own forensics session (Wave M
candidate); nothing proposed here.

### Wave L proposal (awaiting operator ratify)

- **L-a — K2, 10 dirs on the `taskheader` route** (the table above).
  Execution per the Wave I-b/J/K conventions: the route lands first as a
  LIB commit behind the mode gates (`qp_markers` mode `taskheader` +
  `render_ms` taskheader wrapper) with the pre-commit inertness battery
  (gold A/B x3, shipped-rows-verbatim on the current-lib stamps, task44
  refusal classes unchanged), then det2 x2 + the addendum-16 10-gate QA
  (the marks gate = the per-task QP-footer/MS-total reconciliation of
  record; schema parity extended by the task-code evidence fields recorded
  per dir) + per-family images commits + docs addendum.
- **L-b — K10, 2025-06/4WM2H-01 on the `msocr` route** (the label
  synthesis as a mode-gated lib commit; the synthetic-label provenance
  recorded in the INDEX rows at execution).
- **L-c — K11b, 2023-06/4CP0-2B/2C on the ratified route**
  (execution-immediate; frozen-equivalent otherwise).
- **L-d — K4, 2 dirs: FLAGGED, NOT proposed** (own forensics session).

Census projection (13 dirs, both sides): pearson qp 1,991 -> 2,004/3,173,
ms 1,960 -> 1,973/3,132; 641 renders + 13 INDEX.jsonl.

Persisted recycle-reusable tools (committed with this addendum):
`scripts/waveL_resolve.py`, `scripts/waveL_worker.py`,
`scripts/waveL_patches.py`, `scripts/waveL_probe.py`; stage trees
`waveL_stage/{blobs,goldblobs,l_probe,queue_l.json}` (outside the repo).

Base `839584c7` (the addendum-38 tip).

## Wave L executed: L-a 10 dirs on the taskheader lib + L-b msocr + L-c ratified route (Task 46 addendum 40, 2026-12-04)

Operator *"Ratify"* (2026-12-04, gateway trace `1a24092708dce07d`, session
`web-0f4fd8ca`) ratified the addendum-39 Wave L proposal and executed it in
full: L-a (K2 lib commit + battery + 10-dir placement), L-b (K10 msocr lib
commit + 1-dir placement), L-c (K11b ratified-route placement x2). L-d
(K4) stays FLAGGED for its own forensics session. The inherited chat
summary had collapsed again to a summary-loop ("Ratify" -> summary);
recovery from the surviving worklog + the lane-of-record clone
(syllabai-pastpapers, HEAD == origin == be315a53 on session open — NO
recycle this time; the sparse patterns armed for the 13 Wave L session
dirs survived recycle #11 and the waveL_stage probe trees + queue + blobs
staged state carried over intact; lib blob 27c403c941cf @HEAD == the
b016e603 Wave-K amendment blob, preflight re-asserted).

### L-a — K2 taskheader lib + 10-dir placement (commits `7ef3aadebc`, `5b662c05`)

- Lib commit `7ef3aadebc`: the probe's K2 instrumentation transplanted NATIVELY
  behind the mode gates (task46_39_lib_patch.py mode A, 6 edits, every
  anchor count==1 asserted on the 27c403c941cf blob): qp_markers mode
  'taskheader' (word-paired bold Task+code headers, first-occurrence
  doc-order chain via the _TH_STATE collector — reset per render in
  render_qp) + render_ms 'taskheader' wrapper serving the
  TOTAL-ROW-DRIVEN MS block plan (_plan_taskheader_ms + planned
  ms_markers swap, expected_runs=None). Default task44 paths untouched;
  single-mode behavior bit-for-bit unchanged.
- Pre-commit inertness battery (task46_39_battery.py, stage
  waveL_stage/battery_l/l_a, the Wave I-b/K suite): **27/27 ALL GREEN** —
  B1 gold A/B x3 rounds tree byte-identical (2020-06/4MA1-1H
  95e50a2d893fe2ca + 2023-06/4CP0-02A cfc57dd97e98e718); B2 shipped A/B
  x15 across the trim-v3 stamp classes (13 tree byte-identical + 2
  refusal-identical 4CM1) — the Wave-K-placed 2011-06/4HB0-02 +
  2015-06/4HB0-02 + 2017-06/4HB0-01 added so the STRICT leg exercises
  real current-lib rows; B2 STRICT shipped-verbatim x3 @b016e603a0
  stamps (rows byte-equal + PNG rehash-equal: 13/29/55 PNGs); B3 refusal
  classes error-identical x3 (2025-11/4IT1-02 K2 chain-empty, 2012-06/
  4HB0-01 K4 text, 2025-06/4WM2H-01 K10 run-max). Renders read the
  cat-file-extracted stage blobs (the addendum-39 environment lesson);
  the worktree sparse dirs stay unmaterialized.
- Phase A (task46_39_waveL_exec.py lane l_a): **10/10 dirs ALL GATES
  GREEN** (det2 x2 byte-exact, probe-tree equality modulo stamp + PNG
  digests, schema parity vs the 2019-06/4AC1-01 Wave I reference keys,
  provenance @7ef3aadebc every row, prestate zero-image, INDEX==tree,
  projections vs the probe record, chain 1..max, G10 = the per-task
  QP-footer/MS-total reconciliation of record re-asserted per session —
  EXACT, both sides sum to the printed 100) = 447 renders.
- **2025-06 probe-record correction** (caught by the G3 gate BEFORE any
  placement, zero repo mutation): the stale l_probe report entry chained
  ms 1..7 while the committed patch renders ms 1..8 — the report's
  resume-safety had kept a PRE-FINAL iteration's entry (probe.log shows
  the k2_taskheader iterations 10:03-10:09; the committed patch file
  post-dates the last green run) and the entry contradicted the probe's
  OWN reconciliation evidence (k2_qp_footers_ci == k2_ms_totals_widened:
  EIGHT tasks A1..B5 per side, both sum 100). Fresh re-probe with the
  COMMITTED patch: GREEN — 44 rows, qp 1..7 (the QP prints 7 bold Task
  headers while its footers carry all 8 totals — the recorded 2024-06
  header-skip class) / ms 1..8 (total-row ground truth) — == the exec
  render exactly; the stale entry superseded in the stage report; the
  addendum-39 prose chain line corrected by this record (the 'qp=ms
  1..7' generalization holds for the other nine sessions; 2025-06 is
  qp 1..7 / ms 1..8 like 2024-06 is qp 1..6 / ms 1..7).
- Phase B (task46_39_waveL_phaseB.py): render3 byte-exact per dir with
  the provenance head PINNED to the lib commit (the Wave I-b lesson),
  adds-only staging confined to the family (name-status all-A asserted):
  commit `5b662c05` 4IT1 (10 dirs, +447 renders + 10 INDEX.jsonl = 457
  files), pushed + ls-remote verified.

### L-b — K10 msocr lib + 4WM2H-01 placement (commits `38681ae0d6`, `09687638`)

- Lib commit `38681ae0d6` (blob 8cb25f9397c6 on the post-A lib): render_ms
  'msocr' synthetic-label mode behind the mode gates (task46_39_lib_patch.py
  mode B, 2 edits, anchors count==1 on the post-A blob): _plan_msocr
  derives the ascending missing labels vs the QP-derived expected max,
  locates the carrier pages (label-less Question-headed table pages
  between labeled pages), and injects the synthetic label word at the
  label-column position (modal offset vs the page's own Question anchor,
  first content row below the header) via attach_ocr_text; the frozen
  markers/borders/block machinery runs unchanged on the merged word map
  (markers on the standard task44 mode); detach in finally. The synthetic
  label exists in the word map only — never as ink.
- Battery on the post-A lib: **27/27 ALL GREEN** (same suite; B1 gold
  digests unchanged 95e50a2d893fe2ca / cfc57dd97e98e718 — the msocr
  branch is inert on every gold/shipped/refusal dir).
- Phase A lane l_b: 2025-06/4WM2H-01 **ALL GATES GREEN** (88 rows = 6
  page + 82 crops, chains qp 1..27 + ms 1..27, qp footer marks 100 ==
  the printed total, provenance @38681ae0d6) — the q19 label synthesis
  reproduces the addendum-39 probe render byte-exact.
- Phase B: commit `09687638` mathematics-a/4xmaf-4xmah (1 dir, +88
  renders + 1 INDEX.jsonl = 89 files), pushed + ls-remote verified.

### L-c — K11b ratified-route placement (commit `031ae13d`)

- No lib change (the exec asserts lib blob @HEAD == the 38681ae0d6 blob):
  2023-06/4CP0-2B/2C on the ratified ref route (the K-b-placed official
  shared June 2023 Paper 2 QP 4cp0-2a-que-20230608.pdf, sha 871ccbfc...,
  backing the 2B/2C variant windows). Phase A lane l_c: 2/2 **ALL GATES
  GREEN** (53 rows each, chains qp 1..6 + ms 1..6, qp footer marks 80 ==
  the printed total, provenance @38681ae0d6 — the last lib commit of
  record, the Wave J no-lib-change convention). Phase B: commit
  `031ae13d` computer-science/4cp0 (2 dirs, +106 renders + 2
  INDEX.jsonl = 108 files), pushed + ls-remote verified.

### Census impact (computed from the per-dir sides record)

- 13/13 queued Wave L dirs placed (641 renders + 13 INDEX.jsonl = 654
  files), ZERO refusals: pearson qp 1,991 -> 2,004/3,173, ms
  1,960 -> 1,973/3,132 — == the addendum-39 projection exactly.
- REMAINING of record: **L-d — K4 body-anchor x2 (2012-06/4HB0-01/02)
  FLAGGED, own forensics session (Wave M candidate)** + the
  flagged-not-proposed backlog (WPH/WBI11-16 v2->trim-v3 redo 250 dirs,
  legacy W*01-06 tails, CIE backlog, GCE-2008 science, old-W*
  non-science lanes, Task-42-R docs rewrite).
- Persisted recycle-reusable tools (committed with this addendum):
  scripts/task46_39_{lib_patch,battery,waveL_exec,waveL_phaseB,run,
  addendum40,final_verify}.py; stage trees waveL_stage/{blobs,lib_a,
  lib_b,battery_l,l_render,l_probe,queue_l.json} (outside the repo).

Base `7ef3aadebc`^ = be315a53 (the addendum-39 tip); execution chain
be315a53 -> 7ef3aadebc -> 5b662c05 -> 38681ae0d6 -> 09687638 -> 031ae13d ->
this addendum.

## Wave M probe: the K4 class re-identified — the existing broken-CMap OCR route, no lib change (Task 46 addendum 41, 2026-12-11)

Operator directive: *"Proceed with Wave M"* (2026-12-11, gateway trace
`1a265b6d10e25d79`, session `web-0f4fd8ca`) — opens the K4 forensics
session of record (addenda 36/39/40: 2012-06/4HB0-01/02, the
body-anchor design candidate).

Session open: recycle #12 — local main stale, worktree gutted (55,277
tracked paths staged as deleted), sparse-checkout config lost (patterns
file gone; `core.sparseCheckout` unset). The recovery playbook ran:
fetch (origin/main `2149c118` = the addendum-40 tip incl. the three
tools-only verify syncs), sparse re-arm (root files + `scripts/` +
`docs/` + the 2 session dirs), `read-tree` + `update-ref` pure-ff +
`checkout -f` (1.6s, status 0). Preflight green: HEAD == origin ==
`2149c118`; lib blob unchanged @HEAD (no lib commit since `38681ae0d6`).

### Forensics — the garbled-layer proof and the true geometry

The stage blobs were `git cat-file`-extracted to `wave_m_k4/pdfs/`
(qp/ms/manifest x2, all sha-verified vs the manifests) and every tool
ran against the stage paths (`render_session` opens the given paths
only; no repo materialization — the Wave-L environment lesson applied
unchanged).

**The raw text layer is CID-garbled wholesale** (subset fonts
`MyriadPro-Regular-OV-SPK` / `MyriadPro-Bold-OV-XPKXCA(-OV-SQK)` — the
addendum-5 broken-CMap class). Demonstrations of record:

- 4HB0-01 cover: raw text head `);5 >(5 | )$; >(5 | 5$; C+>5...`
  (gibberish — the default `ref_check='text'` refusal); the 400dpi OCR
  head reads "International GCSE Biology Human Unit: 4HBO Paper: 01 ...
  Tuesday 8 May 2012 — Afternoon ... 4HB0/01" — the manifest identity
  (`official_reference 4HB0/01`, `series.normalized 2012-06`)
  corroborated from the printed cover.
- 4HB0-01 p8: RAW carries four identical `9` words at x85.7,
  y 257/277/297/317 (20pt spacing) — the OCR of the same page shows the
  true glyphs `1 2 3 4` at x 106.6-107.3, y 258.3-318.4 (the printed
  (a)-(d) sub-labels): wrong digits at wrong positions.
- 4HB0-01 p15: RAW `5` at x42.4 y62.4 — OCR `7` at x43.0 y63.7 (the
  raw layer is not even consistently wrong: some glyphs decode
  identity, others don't — classic partial-identity broken CMap; this
  is how the frozen DP chained a truncated `[9]`/`[8]` run).
- 4HB0-02: RAW p4 `8`@42.4 → true `2`@43.0; RAW p6 `7`@42.4 → true
  `3`@43.0.

**The TRUE question labels sit in a single left column** (400dpi OCR,
`ocr_doc_text` — the lib's broken-CMap producer): 4HB0-01 q1..q12 at
pages 2/6/7/10/12/14/15/16/18/20/22/24, x0 42.4-43.7 (= frame.x0
34.9 + 7.5..+8.8, inside the default zone cap +20), y 62.4-85.7 (each
question's start page), ink 0.43-0.64 (>= `OCR_BOLD_INK` 0.30 ->
`OCR-Bold`), OCR size 10.9-11.4 (inside 10.5-12.6). 4HB0-02 q1..q6 at
pages 2/4/6/9/10/12, same column, ink 0.53-0.58. **Every default
`task44` gate admits the true chain and rejects the noise**: the only
other gutter-zone OCR digits are wrapped body lines (4HB0-01 p10 `30`
= the "30 minutes" graph-axis sentence fragment at x43.0 y560.0,
ink 0.35) and non-digit garbage (`TOUCA`, `Mth`) — the regex/DP gates
exclude all of them (the `30` cannot join the strictly-increasing
1..12 chain; the DP length argument discards it).

**Re-classification of record (corrects addenda 36/39/40)**: K4 is NOT
a mixed-geometry class needing a body-anchored marker route. The
addendum-36/39 "Bold gutter digits at x0=42.4 / Regular labels at
x0=85.7 / x0=111.7" record was measured on the GARBLED layer — those
x0 84-135 "labels" are garbled body glyphs, not question numbers. The
true geometry is a single standard gutter column fully inside the
frozen gates. The K4 body-anchor flag DISSOLVES: the route is the
existing `qp_text_source='ocr'` broken-CMap instrumentation
(lib `c18c3509`, addendum-5 4PH0 wave) with **zero lib change**.

The MS sides carry CLEAN text layers ("Mark Scheme (Results) Summer
2012 International GCSE Human Biology (4HB0) Paper 01" renders
verbatim; the `Question number | Answer | Notes | Marks` table headers
extract) — the frozen default MS route works untouched.

### Baseline + route matrix (probe of record)

Baseline `frozen_text` (`ref_check='ratified'`, `qp_text_source='pdf'`)
reproduces the recorded geometry refusals VERBATIM in both dirs:
`QP marker run not 1..N: [9]` (4HB0-01) / `[8]` (4HB0-02) — the
partially-identity garbled chains.

Route matrix (fresh interpreter per dir x route, probe trees outside
the repo at `wave_m_k4/probe/renders/`):

| route | 4HB0-01 | 4HB0-02 |
|---|---|---|
| `frozen_text` | TrimError run not 1..N: [9] | TrimError run not 1..N: [8] |
| `ocr_default` (ref_check='ratified', qp_text_source='ocr', defaults) | **GREEN 48 rows/48 PNGs, 53.8s** | **GREEN 28 rows/28 PNGs, 25.2s** |
| `ocr_widest` (body_extent_mode='widest') | GREEN, byte-identical to modal | GREEN, byte-identical to modal |

`modal` vs `widest`: INDEX + every PNG byte-identical in both dirs
(sha-compared) — the gold-standard `modal` default is the extent of
record; `widest` is inert here.

### Phase A evidence (the `ocr_default` trees)

- **Chains**: 4HB0-01 qp 1..12 + ms 1..12; 4HB0-02 qp 1..6 + ms 1..6
  (both sides complete, no cont anomalies). Row splits: 4HB0-01 qp
  24 = 1 page + 23 crops, ms 24 = 2 pages + 22 crops; 4HB0-02 qp
  14 = 1 page + 13 crops, ms 14 = 2 pages + 12 crops. 76 PNGs + 2
  INDEX.jsonl = 78 files projected.
- **G10 marks reconciliation EXACT on both dirs** (computed twice:
  from the OCR footer events and from the placed rows' `q.marks`):
  4HB0-01 QP numbered footers {1:10, 2:10, 3:20, 4:14, 5:16, 6:4,
  7:4, 8:6, 9:11, 10:8, 11:7, 12:10} == the MS `Total N marks`
  sequence [10,10,20,14,16,4,4,6,11,8,7,10] — per-question exact,
  both sides sum 120. 4HB0-02 {1:10, 2:10, 3:15, 4:7, 5:8, 6:10} ==
  [10,10,15,7,8,10], both sum 60. The numbered-footer recovery under
  OCR also validates the open-question/footer machinery on this
  template (every footer lands on its question's final content page:
  q1 p5, q2 p6, q3 p9, q4 p11, q5 p13, q6 p14, q7 p15, q8 p16, q9
  p19, q10 p21, q11 p23, q12 p25).
- **Blank-page dispositions**: 4HB0-01 pages 17/26/27/28 and 4HB0-02
  pages 15/16 carry no crops — p17 is literally "BLANK PAGE"
  (visual check; the raw layer cannot even say so — its words are
  `,5` `$`), 26-28/15-16 are frame-only end-of-paper blanks
  (ink_frac ~0.019 vs 0.0905 content). The recorded blank-page-drop
  discipline applies.
- **Visual spot checks**: qp_q01_p02 crop carries the full question
  (instructions + (a) MCQ + (b) trachea-cell diagram + options +
  marks) — trim-v3 ink-bounded, frame-stripped; ms_q01_p03 crop
  carries the 1(a)..1(j) mark-table rows with the marks column; p16
  content + `(Total for Question 8 = 6 marks)` footer confirmed.
- **Schema parity vs shipped rows** (diffed against the Wave-L
  2019-06/4IT1-02 INDEX): keysets identical except `q.marks`, which
  is the second ATTESTED keyset (2020-06/4MA1-1H gold dir carries
  `marks` on every QP crop row) — present here because the footers
  are numbered. The static `source_pdf.note` boilerplate matches the
  shipped text verbatim (the broken-CMap 2013-06/4PH0-1P placement
  carries the same note).
- **Identity/ref_check**: `ref_check='ratified'` stands on the
  manifests' recorded operator ratification (2026-09-15, date_rule
  class, `operator_ratification.status: ratified`) + the OCR cover
  corroboration above (first independent read of these covers since
  intake — the raw layer never carried the reference).

### Wave M proposal (awaiting operator ratify)

- **No lib commit** (the first zero-lib-change wave since L-c): the
  route is `render_session(..., ref_check='ratified',
  qp_text_source='ocr')` with every other parameter defaulted —
  already in the lib blob @HEAD (`38681ae0d6` lineage, unchanged).
- **Phase A**: re-render both dirs at HEAD into fresh stage trees
  (fresh interpreters), assert row-for-row equality vs the probe
  staging (modulo `src.repo` head) + the 10-gate QA at HEAD.
- **Phase B**: single family commit `4hb0` — 2 dirs, 78 files
  (76 PNGs + 2 INDEX.jsonl), append-only (+78/-0); then the docs
  addendum-42 execution record + tools sync commit, pushed; final
  verify.
- Census projection: pearson qp 2,004 -> 2,006/3,173, ms 1,973 ->
  1,975/3,132; the 4hb0 lane completes at 26/26 — the K4 pair is the
  lane's entire remaining gap (24/26 imaged at the addendum-40 tip;
  lane census vs origin tree, both computed for this addendum).
- Probe tools committed with this addendum for recycle-survival:
  `scripts/task46_41_k4_{forensics,worker,probe}.py` (stage trees
  `wave_m_k4/` outside the repo, the established convention).

Base `2149c118` (the addendum-40 tip). Probe chain of record:
forensics (garbling proof + true geometry) -> baseline reproduction
verbatim -> route matrix -> Phase A evidence -> this proposal.

## Wave M executed: the 4HB0-01/02 broken-CMap OCR placement, zero lib change (Task 46 addendum 42, 2026-12-11)

Operator directive: *"Ratify"* (2026-12-11, gateway trace
`1a265d0a2e5cc075`, session `web-0f4fd8ca`) — ratifies the addendum-41
Wave M proposal (the K4 re-classification onto the existing
`qp_text_source='ocr'` broken-CMap route) and it is EXECUTED IN FULL.

Session state at open: HEAD == origin == `e33629a08e` (the
addendum-41 tip), lib blob `d717a4cc0a26` (no lib change since
`38681ae0d6` — the preflight assertion held), worktree clean.

- **Phase A** (`scripts/task46_41_k4_exec.py`): both dirs re-rendered
  at HEAD twice (fresh interpreters, the `task46_36_worker.py` generic
  worker, stage trees outside the repo), **10/10 ALL GATES GREEN x2**
  — G1 ok, G2 det2 (the two renders byte-identical), G3 probe-staging
  equality modulo `src.repo` head (rows normalized + every PNG digest
  byte-equal vs the addendum-41 trees), G4 schema parity vs the Wave-L
  2019-06/4IT1-02 reference keyset, G5 provenance
  (`syllabai-pastpapers@e33629a08e` stamp, `src.path` == the repo
  side paths, `source_pdf.sha256` == stage blob == HEAD blob parity),
  G6 prestate zero-image at HEAD (both dirs carry no pre-existing
  images), G7 INDEX==tree, G8 projections vs the probe staging
  summaries (rows 48/28, kinds qp 24+ms 24 / qp 14+ms 14, page rows
  3/3, cont rows 0/0, marks sums 120/60), G9 chains complete qp
  1..12 + ms 1..12 / qp 1..6 + ms 1..6, G10 the k4 marks
  reconciliation THREE-WAY fresh recompute (QP OCR numbered footers ==
  MS `Total N marks` sequence == the placed rows' `q.marks`,
  per-question exact, sums 120 / 60).
- **Phase B**: single family commit `bc22b2854b` —
  `images(4HB0): place 76 question renders beside pdfs (2 dirs)` —
  append-only (+78/-0): 4HB0-01 49 files = 1 qp page + 23 qp crops +
  2 ms pages + 22 ms crops + INDEX, 4HB0-02 29 files = 1 + 13 + 2 +
  12 + INDEX; staged set asserted == 78 before commit; pushed and
  ls-remote-confirmed.
- **Post-state**: the 4hb0 lane completes **26/26** — the K4 pair was
  the lane's entire remaining gap; pearson census qp 2,004 ->
  2,006/3,173, ms 1,973 -> 1,975/3,132 (== the addendum-41 projection
  exactly). The K4 flag of addenda 36/39/40 is discharged in full;
  no queued K-class residue remains inside the Task-46 pearson scope.
- **Final verify** (`scripts/task46_41_k4_final_verify.py`): chain
  linearity on the family commit, lib-blob invariance, diff scopes
  (family == the 78 image paths; the sync commit == docs + 2 tools),
  per-dir row counts/chains/marks/stamps at HEAD, INDEX==tree at
  HEAD, the 26/26 lane census, raw.githubusercontent spot checks
  (INDEX + PNGs byte-exact vs the committed blobs) — ALL GREEN.
- Persisted recycle-reusable tools (committed with this addendum):
  `scripts/task46_41_k4_{exec,final_verify}.py` (the probe triad
  `task46_41_k4_{forensics,worker,probe}.py` landed with addendum 41);
  stage trees `wave_m_k4/{probe,stage}` (outside the repo).

Execution chain of record: `e33629a08e` (addendum-41 probe tip) ->
`bc22b2854b` (family 4hb0) -> this addendum. REMAINING of record: the
flagged-not-proposed backlog only (WPH/WBI11-16 v2->trim-v3 redo 250
dirs, legacy W*01-06 tails, CIE backlog, GCE-2008 science, old-W*
non-science lanes, Task-42-R docs rewrite) + the repo-2 SPM 640-image
gap recount (Task-25 QA flag).


## Wave N probe: the WPH/WBI11-16 residue re-classified — the "redo backlog" line discharged, 8-dir executable payload + 4 old-spec misfiles + 4 lib-work refusals (Task 46 addendum 43, 2026-12-12)

Operator directive: *"Proceed with work"* (2026-12-12, gateway trace
`1a265ee6e00680d9`) — the first directive after Wave M closed the pearson
K-class scope (addendum 42). The remaining-of-record list headed with the
"WPH/WBI11-16 v2->trim-v3 redo (250 dirs)" flagged line, so Wave N opened
as its probe. The probe DISCHARGES that backlog line as a census artifact
and replaces it with a much smaller, fully root-caused residue.

### Census resolution — the 2026-10-31 redo executed in full; the stamp-census line was a misread

Row-level format census of all 12 WPH/WBI families at origin/main
(`scripts/task46_43_wn_census.py`, report `wave_n_stage/wn_census.json`):
**278 INDEX dirs = 262 trim-v3 + 16 v2, zero mixed.** The 262 carry
13,970 trim-v3 rows — byte-exact match to the addendum-preceding
2026-10-31 redo record (262 dirs placed, 13,970 rows, 12 per-unit commits
`3610ad7a9`..`38824fed5`, all verified ancestors of origin/main). The 16
v2 dirs are exactly the recorded gate-refusal queue (wbi13 x2, wbi14,
wbi15 x2, wbi16, wph12 x2, wph14 x2, wph15 x5, wph16; 525 v2 rows,
ms-only on wbi14-2026-06/wph15-2019-06/wph16-2019-06). The addendum-31
stamp census read the first row of every INDEX and keyed on
`src.repo` — but the redo rendered while HEAD was `2f97e4621a`, so its
trim-v3 rows legitimately carry that stamp; "stamp == v2 line" was
inference, not format. The "250 dirs" count was also off (the true
first-row-stamp bucket is 262 + 16 null-stamp v2 dirs whose rows predate
the `src` schema). Every addendum from 32 to 42 inherited the false
"never redone" line; the true residue was always the 16-dir refusal
queue.

### Re-gate at the current lib (HEAD `e6c2b4b5`, lib blob `d717a4cc0a26`, unchanged since the Wave-L lineage)

The 16 refusal dirs were re-gated on the frozen standard route
(`ref_check='text'`, `body_extent_mode='widest-family'`,
`qp_text_source='pdf'`, `qp_scan='off'`, `qp_marker_mode='task44'`,
sides qp+ms, fresh interpreter per dir; `task46_43_wn_materialize.py`
staged the canonical PDFs+manifests+lib outside the repo, sha256-pinned
vs the git blobs; `task46_43_wn_probe.py` + `task46_43_wn_worker.py`).
**8/16 GREEN on the frozen route** — the lib evolution since 2026-10-31
(taskheader/msocr modes, OCR + raster frame machinery, marker/footer
gate fixes) already closes them, no lib change needed:

| dir | rows | chains qp/ms | QP footer-mark sum |
|---|---:|---|---:|
| wbi13 2020-10 WBI13-01 | 32 | 1..3 / 1..3 | 50 |
| wbi13 2023-06 WBI13-01 | 37 | 1..3 / 1..3 | 50 |
| wbi15 2025-06 WBI15-01 | 73 | 1..8 / 1..8 | 81 |
| wph12 2025-10 WPH12-01A | 72 | 1..18 / 1..18 | 80 |
| wph14 2025-10 WPH14-01A | 69 | 1..17 / 1..17 | 90 |
| wph15 2025-10 WPH15-01 | 58 | 1..21 / 1..21 | 90 |
| wph15 2025-10 WPH15-01A | 78 | 1..21 / 1..21 | 90 |
| wph15 2026-01 WPH15-01 | 61 | 1..20 / 1..20 | 90 |

OCR route (`ref_check='ratified'`, `qp_text_source='ocr'`,
`qp_scan='raster'`) on the three no-text-layer QPs:
wph15-2019-06 GREEN (62 rows, chains 1..18/1..18, sum 78) — but see the
misfile class below; wbi14-2026-06 and wph16-2019-06 refuse on the QP
marker run (root causes below).

### The misfile class — 4 of the 2019-06 refusal dirs carry old-spec papers (new discovery)

Cover-printed identity, first independent read since intake (QP text
layer for wbi16/wph14; MS text layer for all four; scanned QP covers
unreadable at psm-6, identities corroborated on the MS side):

- `wbi16 2019-06 WBI16-01`: QP + MS print **WBI06/01** ("Practical
  Biology and Investigative Skills", Summer 2019) — old-spec unit 6.
- `wph14 2019-06 WPH14-01`: QP + MS print **WPH04/01** ("Physics on the
  Move", June 2019) — old-spec unit 4.
- `wph15 2019-06 WPH15-01`: MS prints **WPH05/01** ("Physics from
  Creation to Collapse", June 2019) — old-spec unit 5; the QP is a pure
  scan (chars=0) whose OCR-route render therefore carries NO literal
  identity check — the GREEN above is a render success on a
  misidentified paper and is EXCLUDED from the executable payload.
- `wph16 2019-06 WPH16-01`: MS prints **WPH06/01** ("Experimental
  Physics", June 2019) — old-spec unit 6; QP OCR confirms a 4-question
  old-spec experimental paper (q4 "absorption of radiation by lead" on
  p13, footers 13+9+7 marks).

All four PDFs byte-differ from the old-spec lanes' own 2019-06 copies
(wph04/wph05/wph06/wbi06 2019-06 dirs exist; wph04/wph05 already
trim-v3-imaged at `@2f97e4621a`-lineage stamps... actually repo-2-era
v2 lineage, wph06/wbi06 zero-image). June 2019 ran BOTH specs (first
new-spec A2 sitting + final old-spec sitting), so the true new-spec
WPH14/15/16-01 + WBI16-01 2019-06 papers should exist and be fetchable
(the Wave K-b 4CP0-2B/2C QP-fetch precedent). The redo record's "3
scanned QPs with no text layer" is corrected: only wbi14-2026-06 is a
true scan with true identity; wph15/wph16 2019-06 are misfiles whose
QPs happen to be scans; wbi16/wph14 2019-06 have full QP text layers
and failed only the literal ref check — which was doing its job.

### The 5 genuine refusal root causes (evidence: `task46_43_wn_forensics{,2,3}.py`, `wave_n_stage/forensics*.json`)

- **wph15 2021-01 WPH15-01** ("QP: run max 2 != expected 20"): q3's
  number sits in a single REGULAR-font span with its sentence
  (`'3 The penetration of matter by radiation...'`,
  TimesNewRomanPSMT) — the only non-bold question number in the paper;
  the Bold gate rejects it and the chain breaks 1,2,[3],4..20. Footer
  structure [20] complete. One-off font quirk; fix surface = a gated
  Regular-digit fallback that completes a 1..N DP chain.
- **wbi15 2026-06 WBI15-01A** ("QP marker run not 1..N: [8]"): both
  sections' gutter runs are complete 1..8 (p2-p19, p27-47 — the 2026 01A
  section-restart variant) and footers are anonymous (structure None),
  but the QP DP refuses on duplicate body-bold candidates sharing
  question labels (up to 6 per page at x up to 557) plus the p2 marker
  x-drift (x0=72.1 vs the 48-59 gutter elsewhere). The MS-side
  same-q-repeat absorption does not exist on the QP DP path. Fix
  surface = QP duplicate/stray absorption + gutter-drift tolerance.
- **wph12 2022-01 WPH12-01** ("MS: run max 8 != expected 18"): the MS
  p5 continuation page lacks the capital `Question` header; the label
  anchor fallback misses the true label column (words `9` at (47.9,
  55.9) and `10` at (47.9, 132.3) EXIST in the text layer) while
  absorbing body `11`s; chain [1..8]+[11..18] vs expected 18 (numbered
  QP footers). Fix surface = continuation-page label-anchor window.
- **wbi14 2026-06 WBI14-01** (true scan, true identity): OCR route
  closes footers 1..8 (p5..p34) and markers 2..8; q1's number OCRs as
  `|} 1)` with ink fraction below the boldness proxy threshold —
  "no valid 1..N marker run but candidates remain". Fix surface = OCR
  marker bold-threshold relaxation (gated), or manual slicing.
- **wph16 2019-06 WPH16-01**: superseded by the misfile class (its
  marker/footer mismatch — markers 2,3,4 vs footers [3] — is the
  old-spec paper's own geometry under a wrong identity).

### Wave N proposal (awaiting operator ratify)

- **N-a (executable payload, no lib change)**: the 8 frozen-route GREEN
  dirs above, 5 families (wbi13 x2, wbi15, wph12, wph14, wph15 x3).
  Phase A: re-render both sides at HEAD into fresh stage trees (fresh
  interpreters, det2 x2), assert row-for-row equality vs the probe
  staging modulo `src.repo` head, the 10-gate QA at HEAD (schema parity
  vs the Wave-L 4IT1-02 reference keyset, provenance stamp/path/sha,
  prestate = the recorded v2 trees (replace semantics, NOT append-only
  — the math-2018 redo pattern), INDEX==tree, projections vs the probe
  summaries, chains qp/ms 1..N, three-way marks reconciliation QP OCR
  footers == MS totals == placed `q.marks`), Phase B: five per-family
  corrective commits replacing each dir's `images/` subtree (v2 blobs
  unreferenced, main never rewritten), push + ls-remote confirm, docs
  addendum-44 execution record + tools sync commit, final verify. The
  wph15 family commit covers ONLY 2025-10/2026-01 — the 2019-06 dir
  stays v2-imaged pending the misfile disposition.
- **Not proposed for execution (flagged with root causes of record)**:
  (a) the 4 old-spec misfiles — operator corpus decision: fetch the
  true new-spec 2019-06 papers into the four dirs (K-b precedent) and/
  or refile the old-spec copies into the zero-image wph06/wbi06 2019-06
  lanes; the WCH trio (wch14/15/16 2019-06) predates this class and
  stays pending; (b) wbi14-2026-06 — OCR q1-marker subclass;
  (c) wph15-2021-01, wbi15-2026-01A, wph12-2022-01 — the three
  lib-extension classes above (forensics wave or manual slicing).
- Probe tools committed with this addendum for recycle-survival:
  `scripts/task46_43_wn_{census,materialize,probe,forensics,forensics2,
  forensics3}.py` + `scripts/task46_43_wn_worker.py`; stage trees
  `wave_n_stage/` outside the repo (probe renders + reports).

Base `e6c2b4b5` (the addendum-42 tip). Probe chain of record: format
census -> re-gate matrix -> OCR-route matrix -> identity forensics ->
per-class root causes -> this proposal.


## Wave N executed: the 8-dir frozen-route placement, zero lib change (Task 46 addendum 44, 2026-12-12)

Operator directive: *"Ratify"* (2026-12-12, gateway trace
`1a2664ada1b5e3d1`, session `web-0f4fd8ca`) — ratifies the addendum-43
Wave N proposal N-a (the 8 frozen-route GREEN dirs, 5 families, replace
semantics) and it is EXECUTED IN FULL.

Session state at open: HEAD == origin == `37812141d7` (the
addendum-43 tip), lib blob `d717a4cc0a26` (no lib change in the Wave-L
lineage — the preflight assertion held), worktree clean under a
sparse-checkout discipline; the `e6c2b4b5..37812141d7`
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
  (`syllabai-pastpapers@37812141d7` stamp, `src.path` == the repo side paths,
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
  - `80efbd77d4` `images(wbi13): trim-v3 question renders replace v2 in 2 dir(s)(WBI13-01, WBI13-01)
  - `5cd0994d2c` `images(wbi15): trim-v3 question renders replace v2 in 1 dir(s)(WBI15-01)
  - `23374d93fc` `images(wph12): trim-v3 question renders replace v2 in 1 dir(s)(WPH12-01A)
  - `eb59e56a23` `images(wph14): trim-v3 question renders replace v2 in 1 dir(s)(WPH14-01A)
  - `0366cde9ec` `images(wph15): trim-v3 question renders replace v2 in 3 dir(s)(WPH15-01, WPH15-01A, WPH15-01)
  pushed and ls-remote-confirmed.
- **Post-state**: the 12 WPH/WBI families census 278 INDEX dirs =
  270 trim-v3 +
  8 v2, zero mixed (the recorded
  16-dir refusal queue halves; the remaining 8 are exactly the
  flagged-not-executed classes of addendum-43: 4 old-spec misfiles,
  wbi14-2026-06 OCR q1 subclass, 3 lib-extension dirs). pearson census
  qp 2,006 -> 2014/3,173, ms 1,975 ->
  1983/3,132 (delta == the N-a payload: 8 dirs
  both sides). The v2 residue inside the Task-46 pearson scope is now
  exactly the flagged classes with root causes of record.
- **Final verify** (`scripts/task46_44_wn_final_verify.py`): chain
  linearity on the 5 family commits + the sync commit, lib-blob
  invariance, per-family diff scopes == exactly the replaced images/
  subtrees, per-dir counts/chains/marks/stamps at HEAD, INDEX==tree at
  HEAD, the 12-family census resolution, raw.githubusercontent
  content-addressed spot checks byte-exact — ALL GREEN.
- Persisted recycle-reusable tools (committed with this addendum):
  `scripts/task46_44_wn_{exec,final_verify}.py`; stage trees
  `wave_n_stage/{exec,reports}` (outside the repo).

Execution chain of record: `37812141d7` (addendum-43 tip) -> 5
family commits -> this addendum. REMAINING of record: the addendum-43
flagged-not-proposed lines only (the 4 old-spec misfiles — operator
corpus decision pending: fetch the true new-spec 2019-06 papers (K-b
precedent) and/or refile into the zero-image wph06/wbi06 lanes; the
WCH trio predates this class and stays pending; wbi14-2026-06 OCR
q1-marker subclass; wph15-2021-01 / wbi15-2026-01A / wph12-2022-01
lib-extension classes) + the legacy W*01-06 tails, CIE backlog,
GCE-2008 science, old-W* non-science lanes, Task-42-R docs rewrite +
the repo-2 SPM 640-image gap recount (Task-25 QA flag).


## Wave O probe: the 4-dir refusal residue resolved — 2 dirs close on ratified modes zero-lib, 1 dir closes on a gated OCR normalization, 1 dir is a two-sided extension residue (Task 46 addendum 45, 2026-12-12)

Operator directive: *"proceed with next"* (2026-12-12, gateway trace
`1a269bc0bc0b3b01`, session `web-0f4fd8ca`) — the first directive after
Wave N closed the 8-dir frozen-route payload (addendum 44). The
remaining-of-record list headed with the addendum-43 flagged-not-proposed
lines, so Wave O opened as their probe: the 4 genuine refusal dirs
(wph15-2021-01 q3miss, wbi15-2026-01A dprun, wph12-2022-01 ms910,
wbi14-2026-06 ocrq1) plus the misfile corpus decision pack.

Session open: recycle #13 — local main stale at `ab92cee6`, worktree
gutted (55,277 staged deletions, sparse config lost), fetch advanced
origin/main `ab92cee6..b7c152eb` (483 commits; the addendum-44 tip incl.
its verify-tool syncs). Recovery variant of record: update-ref pure-ff +
read-tree origin/main under re-armed sparse patterns (`/*`, `!/past-papers/`)
+ surgical `git show` materialization of `scripts/` (86 files), `docs/`
(37) and the root files — `git checkout -f HEAD -- .` (the pathspec form)
timed out twice (300s/480s) walking the full 184k-entry index; the
playbook lesson is to run the pathspec-less `checkout -f HEAD` (skip-worktree
fast path) or the git-show loop. Preflight green: HEAD == origin ==
`b7c152eb`; lib blob byte-verified `d717a4cc0a26` (no lib change in the
Wave-L lineage, the preflight assertion held).

### Route matrix (probe of record, base `b7c152eb`)

`scripts/task46_45_wo_{materialize,worker,probe,forensics}.py`; stage
trees `wave_o_stage/` outside the repo (pdfs sha-pinned vs the git blobs,
lib variants, renders, forensics JSONs). Fresh interpreter per dir x
route; every frozen_text refusal reproduced VERBATIM first:

| dir | frozen_text (reproduction) | candidate closure route | result |
|---|---|---|---|
| wph15 2021-01 WPH15-01 | `QP: run max 2 != expected 20` | `qp_marker_mode='boldwaive'` (the ratified Wave-K Regular-gutter-digit mode) | **GREEN 63 rows, chains qp/ms 1..20/1..20, marks 90 per-question exact, det2 byte-identical** |
| wph12 2022-01 WPH12-01 | `MS: run max 8 != expected 18` | `ms_marker_mode='legacy24'` (the ratified low-side widening) | **GREEN 56 rows, chains qp/ms 1..18/1..18, marks 80 per-question exact, det2 byte-identical** |
| wbi14 2026-06 WBI14-01 | `page-1/2 text does not carry the paper reference` (scan: no text layer; the dir's route is ocr_raster) | ocr_raster + **gated OCR marker-word paren normalization** (lib variant, one gated branch) | **GREEN 70 rows, chains qp/ms 1..8/1..8, marks 90 per-question exact, det2 byte-identical** |
| wbi15 2026-06 WBI15-01A | `QP marker run not 1..N: [8]` | `qp_marker_mode='booklet'` (the ratified section-restart mode) | still refuses (`QP booklet run not 1..N: [1, 2, 2, 2, 2, 2, 2, 2, 3, ...]` — the same-q repeats enter the widened zone); **NOT closed** |

ms_headerrow on wph12-2022-01 still refuses verbatim (evidence that the
header-row mode does not touch this geometry); the psm-4 and dpi-600 OCR
variants on wbi14-2026-06 both FAIL differently (psm 4 loses the 2..8
gutter markers wholesale — `QP: run max 1 != expected 8`; dpi 600 recovers
the q1 marker as a regex-valid `1.` but degrades the q5 footer digits to
`°`, losing its marks payload — marks 81/90) — the stock psm6/dpi400 OCR
plus the gated normalization is the only config closing BOTH channels.

### The boldwaive closure (wph15-2021-01) — measured

q3's number sits inside the single Regular span `"3 The penetration of
matter by radiation depends on the ionising power of the radiation. "`
(TimesNewRomanPSMT, size 12.0, x0=42.7 — forensics3 of record). boldwaive
admits it: the boldwaive census counts 21 candidates total, exactly TWO
Regular-font — the true q3 and one benign Regular `0` at p5 x0=47.8 that
cannot join the strictly-increasing DP (it sorts after the 1..4 chain
openers) and is absorbed as a leftover. The DP resolves exactly 1..20.
Marks channel = the printed numbered footers (q1..q10 = 1 mark each —
the 10-MCQ lead — then 2/6/4/5/6/7/9/13/14/14), placed `q.marks`
per-question exact, sum 90 (fresh recompute twice: footer lines and
placed rows).

### The legacy24 closure (wph12-2022-01) — measured

MS p5 (the continuation page that lacked the capital `Question` header
per the addendum-43 record) resolves its anchor to 62.3 (border-anchored;
the header word found sits at x0 62.3). The true continuation labels `9`
(x0=47.9, y=55.9) and `10` (x0=47.9, y=132.3) MISS the task44 window low
side (48.3) by **0.4pt**; the ratified `legacy24` widening (low side
anchor-24 = 38.3) admits them. Under legacy24 p5 emits (9, y55.9), (10,
y132.3) plus the three body `11` strays (x0=62.3) — the DP run machinery
absorbs the strays and the chain resolves 1..18. Marks channel = numbered
QP footers (q1..q10 = 1 mark each — the 10-MCQ lead — then
8/7/6/9/8/12/10/10), placed `q.marks` per-question exact, sum 80.

### The ocrparen closure (wbi14-2026-06) — measured, with a correction of record

The QP is a true scan (raster-synthesized frames x0 23.0-29.8; no vector
frame). At the stock psm6/dpi400 OCR the q1 marker word is `1)` at
(32.4, 121.1)-(36.4, 129.6) with **ink 0.41** — ABOVE `OCR_BOLD_INK`
0.30, and scan_mode waives the Bold gate anyway. **CORRECTION of
addendum 43**: the recorded root cause "ink fraction below the boldness
proxy threshold" is wrong on the route evidence — the actual killer is
the `QP_MARKER_RE` fullmatch on the fused closing paren (`1)` is not a
valid spelling). The gated fix (lib variant `lib_ocrparen`, the proposed
O-b commit): inside `qp_markers`, ONLY on OCR-attached pages
(`_OCR_TEXT.get(pv.xref) is not None`), a word failing the base
fullmatch may retry after stripping ONE trailing `)` when the remainder
fullmatches and the word is <=4 chars. Every other gate unchanged;
non-OCR behavior bit-identical; the 2..8 markers and the 1..8 footer
channel (marks 10/9/10/9/9/12/15/16, sum 90) all ride the stock
psm6/dpi400 OCR unchanged. Visual spot check: qp_q01_p02 crop carries
the full q1 (HIV/TMV structure table) — trim-v3 ink-bounded.

### The two-sided residue (wbi15-2026-01A) — measured root causes, correction of record

QP side: every gutter candidate is a clean `MyriadPro-Bold` digit at
x0=42.5 (= fr.x0+7.5, the standard gutter; fr.x0=35.0 on all 46 framed
pages; only 1/20/26 frameless). **CORRECTION of addendum 43**: the
recorded "p2 marker x-drift (x0=72.1)" mis-read the marker's y0 as x0 —
there is no x-drift. The true QP-side failure: the template repeats each
question's gutter label on every page/block of the question (p2 five `1`
markers, p4 five `2`s, p19 six `8`s...), the DP picks first occurrences
(run 1: q8 lands p17; run 2: q8 lands p43), and the TRAILING same-q
repeats beyond each run's first-occurrence window (p18/p19 after run 1;
p43@y206 below-last-marker and p44-46 after run 2) survive both
`_absorb_window` spans and compose the refusing `[8]` chain
(`_absorb_window` bounds = the chain's first/last marker, not the
section's true end). booklet mode does not close it (the repeats enter
the widened zone and break the greedy contiguity). MS side starves
independently: task44 markers only on pages 4, 22-27 (labels at x0=48.0
admitted there, pages 5-21 emit none) — `MS: run max 1 != expected 8`
under the QP-derived expected [8, 8]. Closing this dir needs BOTH a QP
same-q stray-absorption extension (run window = section end, not chain
end) and an MS-side continuation-anchor/markers investigation — a real
lib-work wave, now with the full geometry of record.

### The misfile corpus decision pack (operator decision pending, evidence refreshed at HEAD)

The 4 old-spec misfiles (addendum-43 cover reads; manifests claim the
new-spec refs WBI16/01, WPH14/01, WPH15/01, WPH16/01): all four dirs'
qp.pdf AND ms.pdf byte-differ from the old-spec lanes' own 2019-06
copies (fresh blob-sha verification at `b7c152eb`, all 8 pairs) — they
are not duplicates of the old-spec lane files. The refile lanes: wph06
2019-06 and wbi06 2019-06 remain ZERO-IMAGE at HEAD (refile targets);
wph04/wph05 2019-06 are imaged (repo-2-era v2 lineage). June 2019 ran
both specs; the true new-spec WBI16/01 + WPH14/15/16-01 2019-06 papers
should exist and be fetchable (the Wave K-b 4CP0-2B/2C QP-fetch
precedent). Decision options unchanged: (a) fetch the true new-spec
papers into the four dirs, (b) refile the old-spec copies into the
zero-image wph06/wbi06 lanes, (c) both (a)+(b). The WCH trio
(wch14/15/16 2019-06) predates this class and stays pending.

### Wave O proposal (awaiting operator ratify)

- **O-a (executable payload, zero lib change)**: 2 dirs on ratified
  instrumentation modes — wph15-2021-01 via `qp_marker_mode='boldwaive'`,
  wph12-2022-01 via `ms_marker_mode='legacy24'` (all other parameters
  frozen-standard: `ref_check='text'`, `body_extent_mode='widest-family'`,
  `qp_text_source='pdf'`, `qp_scan='off'`). Phase A: re-render both dirs
  at HEAD into fresh stage trees (fresh interpreters, det2 x2), assert
  row-for-row equality vs the probe staging (modulo `src.repo` head) +
  the 10-gate QA at HEAD (schema parity vs the Wave-L 4IT1-02 reference
  keyset, provenance stamp/path/sha, prestate zero-image — both dirs
  carry no images at HEAD, replace semantics vacuous, INDEX==tree,
  projections vs the probe staging, chains qp/ms complete, G10 marks
  reconciliation fresh recompute per-question exact, sums 90/80, the
  MS-total channel asserted structurally absent per the addendum-44
  amendment). Phase B: two per-family commits (wph15, wph12),
  append-only (+63/-0, +56/-0), push + ls-remote confirm, docs
  addendum-46 execution record + tools sync commit, final verify.
- **O-b (one gated lib commit + 1 dir)**: the gated OCR marker-word
  paren normalization inside `qp_markers` (OCR-attached pages only,
  single trailing `)`, <=4 chars — the `lib_ocrparen` variant exactly as
  probed, default behavior bit-identical), then wbi14-2026-06 on the
  stock OCR route (`ref_check='ratified'`, `qp_text_source='ocr'`,
  `qp_scan='raster'`, `qp_marker_mode='task44'`, NO psm/dpi change) +
  Phase A gates + Phase B family commit wbi14 (+70/-0). O-b's lib commit
  precedes its family commit; both after the O-a placements.
- **Not proposed for execution (flagged with measured root causes of
  record)**: wbi15-2026-01A (the two-sided residue — QP trailing same-q
  absorption + MS-side starvation, the full geometry recorded above);
  the 4 old-spec misfiles (operator corpus decision (a)/(b)/(c) pending —
  O-a/O-b do not touch the 2019-06 misfile dirs).
- Census projection: O-a + O-b close 3 dirs both sides — pearson census
  qp 2,014 -> 2,017/3,173, ms 1,983 -> 1,986/3,132; the WPH/WBI 12-family
  format census moves 270 trim-v3 + 8 v2 -> 273 trim-v3 + 5 v2, zero mixed
  (the residue is then exactly wbi15-2026-01A + the 4 misfile dirs;
  the exact post-state recomputed at execution).
- Probe tools committed with this addendum for recycle-survival:
  `scripts/task46_45_wo_{materialize,worker,probe,forensics}.py`; stage
  trees `wave_o_stage/` outside the repo (probe renders + reports + the
  three lib variants `lib_psm4`/`lib_d600`/`lib_ocrparen` kept as
  evidence).

Base `b7c152eb` (the addendum-44 tip). Probe chain of record: recovery
preflight -> route matrix (frozen reproductions verbatim -> candidate
closures) -> det2 determinism -> per-class deep forensics (with the two
corrections of record) -> misfile pack refresh -> this proposal.
