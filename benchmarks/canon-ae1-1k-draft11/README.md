# Benchmark 09 — 1K game-ready brief and atlas efficiency

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-5k-draft10/README.md)

28 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.11**. A new user-launched Codex session with ten reference photographs and a game-ready [prompt](prompt.md). The agreed brief was a static closed exterior for PC games, whole-object views from every side up to 1024p, BLEND with separate body and lens, GLB ≤1,000 export triangles, one material, one primitive, maps up to 4K, GLB ≤30 MB. This differs from the 5K editing brief of Draft 10 (2K maps), earlier drafts and unbudgeted control. **Not a matched-conditions A/B test.**

![Actual exported models, visible meshes and Blender statistics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 9 (07) | Draft 10 (08) | Draft 11 (09) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 4,970 | 4,998 | **1,000** |
| GLB size, decimal MB | 21.06 | 11.77 | 13.39 | **17.59** |
| Materials | — | 23 | 1 | **1** |
| GLB primitives | — | 57 | 1 | **1** |
| Embedded images | 11 | 20 | 3 × 2K | **3 × 4K** |
| Wall time | 16:40 | 16:12 | 18:14 | **15:53** |
| Uncached input + output (parent) | 85,420 | 124,823 | 154,090 | **135,644** |
| Independent reviewer, uncached input + output | — | 34,117 | 44,329 | **60,914** |
| Combined measured uncached input + output | 85,420 | 158,940 | 198,419 | **196,558** |

**Technical budget PASS:** 1,000 triangles, one material, one primitive, 4K maps, 17.59 MB. The export has 99.55% fewer triangles than the unchanged control (222.44× reduction) and 16.48% smaller GLB. The file grew versus Draft 10 despite fewer triangles because the texture budget is different; polygon count alone does not determine file size or runtime cost. Combined uncached input plus output was 196,558, down 0.94% from Draft 10; combined cached input was 6,883,901 and total token count was 7,080,459. Token counters are not billing or subscription-quota measures. **External strict visual fidelity FAIL; actual game-engine import and runtime performance NOT RUN.** A recognizable low-poly rendition is not proof of game-readiness in a specific engine.

## Technical and visual audit

- **Export:** binary GLB and a fresh Blender import agree on 1,000 triangles, 1,341 vertices, one mesh, one material and one primitive. The three embedded 4,096 × 4,096 PNGs are base color, normal and packed metallic/roughness. The BLEND contains 22 separately editable mesh objects, 577 vertices, 482 faces and 1,000 raw/evaluated triangles. The GLB consolidates them; the original master preserves separate body/lens geometry.
- **UV:** measured atlas area 66.179%, zero overlapping rasterized pixels in the recorded audit. This does not imply distortion-free UVs. At the lens's steep front rim, a measured area ratio of 0.444 corresponds to approximately 2.25× radial stretching; the circular artwork crosses the polygonal rim. The final GLB preserves the BLEND mapping; this is a source UV/artwork-to-geometry mismatch, not export UV corruption.
- **Geometry budget:** the FD 50 mm lens takes 458 of 1,000 triangles and the top controls take 170; the front lens rim has 23 segments. The remaining 372 triangles cover the body, prism, strap hardware and other details. The profile is necessarily simplified, but redistribution and silhouette-aware modeling could improve key contours.
- **Visual:** recognizable black/silver exterior, lens barrel markings, and the general body silhouette. At closer inspection the lens ring art and polygonal rim disagree, with localized stretching; lightweight geometry also simplifies controls, strap hardware and small recesses. Extreme zoom exceeds the agreed whole-object 1024p display brief, so it is not itself proof of failure at that framing, but the demonstrated local distortion and shape differences rule out a strict fidelity PASS. It is not justified to claim a numeric resemblance percentage.
- **Scope:** no target-game-engine import, platform-specific material, memory, frame-time, draw-call or collision/LOD test was performed. Closed exterior was agreed; real optics, open mechanisms and manufacturing geometry were outside scope.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

Sculta was used for blockout; Context Mode was invoked. Two human-authored analogues were studied: a 676-triangle Stool and a 10,168-triangle Boombox (Poly Haven). The former fits the budget scale but is less functionally comparable; the latter is closer in asset category but over ten times the target mesh budget. Balancing asset similarity and budget relevance remains important.

The connected normal map was procedurally derived from height, not transferred from high-poly geometry. **Genuine high-to-low bake NOT RUN.** A single atlas reduces primitives/material definitions but does not guarantee local fidelity; inspect UV distortion, projected art and silhouette before adding detail or texture resolution.

The actual independent reviewer examined six current views and the delivered GLB hash; the critical gate and candidate-bound evidence packet were skipped. The technical export passed but strict external visual fidelity did not. The principal lesson is to make the gate executable and mandatory for critical reviews, not just another prose reminder, and to test the fidelity claim rather than trust the existence of a report. Retain the single-material technical gains, fix localized mapping, and calibrate acceptance at the intended screen framing plus localized diagnostic crops.

[Fresh Blender import statistics](assets/draft11-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
