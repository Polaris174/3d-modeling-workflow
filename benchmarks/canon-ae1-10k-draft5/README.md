# Benchmark 03 — 10K master and export

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-10k-triangle-budget/README.md)

27 December 2026 · GPT-6.3 Astra High · unreleased **6.3-draft.5** · same ten reference photos. One new isolated skill-equipped run; the Benchmark 01 control is unchanged and had no supplied numerical ceiling. [Prompt and agreed brief](prompt.md): closed Canon AE-1 camera, After Effects, full-object 4K framing and 360° turn, BLEND + GLB, ≤10,000 export triangles, ≤40 MB, ≤4K maps.

![Actual exported GLB comparison](assets/benchmark-summary.jpg)

## Results

| Metric | No skill | draft.4 | draft.5 |
|---|---:|---:|---:|
| Actual GLB triangles | 222,444 | 9,958 | **9,936** |
| GLB size (decimal MB) | 21.06 | 13.10 | **8.98** |
| Embedded images | 11 | 26 | **18** |
| Wall time | 16:40 | 13:24 | **14:14** |
| Tool calls including waits | 38 | 50 | **70** |
| Uncached input + output | 85,420 | 112,358 | **119,687** |
| Total tokens including cached | 1,903,466 | 3,301,442 | **5,252,915** |

Compared with draft.4: 31.5% smaller GLB, 6.5% more uncached input + output, 40% more total calls (including 11 waits), 6.2% longer wall time. The master now also meets the export budget.

## Independent verification

- **PASS — budget and editable master:** 9,936 triangles in both GLB and BLEND (raw/evaluated), 17,318 exported vertices, 1 GLB mesh, 22 materials/primitives, 18 embedded images (10 Base Color, 6 Normal, 2 Metallic/Roughness). No active modifiers or near-zero geometry/UV triangles at thresholds of 1e-14 m² and 1e-12; one tiny lower-label triangle has reversed normals. Closed exterior appearance does not establish a watertight mesh.
- **FAIL — visual fidelity:** better rounded body, readable lettering, deeper lens recess (~2.28 mm), but angular prism, oversized dark upper insert, simplified rear and rear trim step on the wrong side. Strap eyelets still have 12 radial segments and wire cross-section 7; dark buckle slot is a proxy, not a hollow passage.
- **Partial construction improvement:** flash-shoe base overlap decreased from ~3.6 to ~0.1 mm, but duplicate/coplanar plates can cause z-fighting; functional fit not tested. Tripod socket now has a real recessed wall and floor.
- **Workflow:** blockout gate and 15 final ledger rows were executed. Blanket PASS from structural checks was not a semantic review; remaining defects were not flagged. No Sculta invocation evidenced; Blender used directly. Repeated presentation renders and corrected script/export steps contributed extra work. **After Effects NOT RUN**.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

The unchanged control remains **222,444 triangles**; this run has 95.5% fewer. Single runs are not statistical evidence or a matched-budget A/B comparison. Token instrumentation does not establish billing or subscription consumption. Camera perspectives are uncalibrated; artistic optical appearance is not an optical simulation. The results describe the actual binary and verified Blender import, not runtime in After Effects. No model files or session logs are included.

[Metrics](metrics.json) · [Reusable GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py) · [Original control Blender screenshot](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png)

Photo references: [Green Mountain Camera gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/) and [Canon Camera Museum](https://global.canon/en/c-museum/product/film93.html).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
[Native Blender statistics / Статистика Blender](assets/draft5-blender-statistics.png).
