# Benchmark 06 — 10K budget, single material and locked acceptance

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-10k-draft7/README.md)

27 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.8**. A new user-launched Codex session with the same ten reference photos and [prompt](prompt.md). Closed camera for After Effects, 360° turn and close-ups up to 4K, BLEND + GLB; ≤10,000 export triangles, ≤40 MB and **one material**. Texture resolution was budget-dependent; the run selected 4K maps. The unchanged no-skill model is the control from Benchmark 01, not a new matched-budget test. The Draft 8 benchmark explicitly required one material and separately rotatable lens rings; comparisons with earlier drafts are descriptive, not isolated single-variable tests.

![Actual GLB studio comparison, Blender statistics and metrics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 5 (03) | Draft 6 (04) | Draft 7 (05) | Draft 8 (06) |
|---|---:|---:|---:|---:|---:|
| GLB triangles | 222,444 | 9,936 | 9,826 | 9,990 | **9,716** |
| GLB size, decimal MB | 21.06 | 8.98 | 13.28 | 9.78 | **15.07** |
| Embedded images | 11 | 18 | 3 | 26 | **3** |
| Wall time | 16:40 | 14:14 | 16:26 | 16:55 | **17:08** |
| Top-level tool calls | 38 | 70 | 62 | 69 | 73 |
| Uncached input + output (parent) | 85,420 | 119,687 | 137,443 | 144,417 | **135,894** |
| Total tokens incl. cache (parent) | 1,903,466 | 5,252,915 | 4,732,148 | 5,740,503 | 6,025,614 |

**Budget PASS:** 95.63% fewer triangles than the unchanged control (22.89× reduction), 28.45% smaller GLB. Draft 8 has 2.74% fewer triangles and a 54.11% larger GLB than Draft 7, with one rather than 24 materials. Parent-session uncached input + output decreased by 5.9% versus Draft 7; separate reviewer usage was 27,169 uncached input + output (458,157 total incl. cache). Combined measured Draft 8 usage: **163,063 uncached input + output**, 6,483,771 total incl. cache. Parent counters in the table exclude subagents; neither token counts nor polygon counts establish cost or runtime performance.

**Visual fidelity FAIL** under the separate reference audit; the run's independent reviewer and automated gate recorded PASS.

## Technical and visual audit

- **Export:** binary GLB directly verified: 9,716 triangles, 14,155 exported vertices, 12 meshes/12 primitives, one material and three embedded 4,096 × 4,096 PNGs (base color, tangent normal and packed metallic/roughness). A subsequent clean Blender 4.5.18 import independently agrees on 12 meshes, 14,155 vertices, 21,643 edges, 9,716 faces/triangles. The run reports no degenerate triangles or collapsed UVs and an editable BLEND with 12 mesh objects, 6,010 source vertices and 4,178 polygon faces; triangulation yields the same 9,716 triangles. The GLB material count decreased, but 12 primitives are not one guaranteed draw call. After Effects compatibility/performance **NOT RUN**.
- **What improved:** rear memo holder has a more coherent frame and raised center than Draft 7, and front lettering, lens scale and textured surface retain recognizable appearance. Focus and aperture groups have separate pivots; the run reports local rotation checks in Blender, not actual optical or After Effects behavior.
- **Front and side:** strap eye/keeper shapes remain angular and hardware geometry approximate. Top and lower body/shoe transitions are sharper than the photographs; side connector and lower trim shapes are simplified. Material appearance is plausible at whole-object distance, not proven exact in close-up. The lens is an opaque reflective simulation, not physical optics.
- **Rear and top:** memo-holder proportions/gray tone and finder trim still differ; the advance lever is too flat/angular, control shapes and small details differ. The accessory shoe exists, but functional flash fit and contact tolerances were not established.
- **Bottom:** shapes and placement of metal surrounds, socket details and small mount screws are simplified or missing; the result does not reproduce those close-up details faithfully. Internal mechanisms and disassembly are outside the agreed scope. No print/manufacturing validation was required.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

The run established the brief before modeling, used Sculta for an initial parametric stock shape and Blender for production and export, then re-imported the GLB and supplied multi-view evidence to a separate reviewer. It locked acceptance criteria after blockout and recorded seven final criteria as MATCH; the independent review digest matches the actual delivered GLB. The reviewer noted wordmark, rear trim and hardware simplifications as noncritical. The automated gate checked completion/status/evidence consistency and the artifact hash, not the truth of visual observations.

The later visual audit finds fidelity still insufficient under the agreed 360° and close-up requirement. Broad criteria (for example several controls grouped into one position check) can pass by presence even when precise silhouettes, relief, material boundaries or fittings differ. **Optimizing the export and validating a checklist is not equivalent to reproducing the physical subject.** A useful next revision should design each characteristic shape first, allocate topology by projected importance, validate actual openings and consider high-to-low detail transfer where appropriate. This run used authored maps; a high-to-low geometry bake was not independently established.

No new control run, runtime test or claim of generalization to other object types is implied. These are experimental results, not a change to the downloadable release.

[Native Blender import statistics (JSON)](assets/draft8-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
