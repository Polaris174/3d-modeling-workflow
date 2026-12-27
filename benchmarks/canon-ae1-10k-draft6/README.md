# Benchmark 04 — 10K budget / fidelity regression

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-10k-draft5/README.md)

27 December 2026 · GPT-6.3 Astra · unreleased **6.3-draft.6** · same ten reference photos. One new isolated skill-equipped run; the Benchmark 01 control is unchanged and had no supplied numerical ceiling. [Prompt and agreed brief](prompt.md): closed Canon AE-1 camera, After Effects, full-object 4K framing and 360° turn, BLEND + GLB, ≤10,000 export triangles, ≤40 MB, ≤4K maps.

![Actual exported GLB comparison](assets/benchmark-summary.jpg)

## Results

| Metric | No skill | draft.5 | draft.6 |
|---|---:|---:|---:|
| Actual GLB triangles | 222,444 | 9,936 | **9,826** |
| GLB size (decimal MB) | 21.06 | 8.98 | **13.28** |
| Embedded images | 11 | 18 | **3** |
| Wall time | 16:40 | 14:14 | **16:26** |
| Tool calls including waits | 38 | 70 | **62** |
| Uncached input + output | 85,420 | 119,687 | **137,443** |
| Total tokens including cached | 1,903,466 | 5,252,915 | **4,732,148** |

Compared with draft.5: 1.1% fewer triangles, 48.0% larger GLB, 14.8% more uncached input + output, 9.9% fewer total tokens including cached input. The workflow used 62 instead of 70 calls, but wall time increased.

## Independent verification

- **PASS — numerical budget:** 9,826 triangles in clean Blender reimport, 10,838 exported vertices, 1 mesh/primitive/material, three packed 4096² images (Color, Normal, ORM). Editable source has 52 objects, 9,826 raw/evaluated triangles and 51 modifiers.
- **FAIL — reference fidelity; regression versus draft.5.** The lower front mounting panel was invented as silver where the reference indicates dark material. The earlier assessment of draft.6 as visually best was withdrawn after correction and fresh independent review. Draft.5 is preferred for fidelity. Lens markings and overall recognizability are present; numerical savings do not outweigh this visible material error.
- Fresh independent review also identified an overly straight, blocky winding lever; angular strap loops and solid buckle slot; thick black rear memo-holder frame; missing asymmetric lower rear trim step and simplified underside fitting; harsh prism/side transitions and broad black stripe. The strap boss has 20 radial segments rather than 12 in draft.5. Shoe channels are modeled but mating fit was not tested.
- **Workflow:** 14 ledger records report PASS, but the observation generator assigns MATCH/PASS unconditionally; evidence files alone do not verify semantic fidelity. **After Effects NOT RUN**.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

The unchanged control remains **222,444 triangles**; this run has 95.6% fewer. Single runs are not statistical evidence or a matched-budget A/B comparison. Token instrumentation does not establish billing or subscription consumption. Camera perspectives are uncalibrated; artistic optical appearance is not an optical simulation. The results describe the actual binary and verified Blender import, not runtime in After Effects. No model files or session logs are included.

[Metrics](metrics.json) · [Reusable GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py) · [Original control Blender screenshot](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png)

Photo references: [Green Mountain Camera gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/) and [Canon Camera Museum](https://global.canon/en/c-museum/product/film93.html).

[Native Blender statistics / Статистика Blender](assets/draft6-blender-statistics.png).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
