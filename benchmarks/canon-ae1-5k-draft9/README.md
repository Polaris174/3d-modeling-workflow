# Benchmark 07 — 5K budget and technical-analogue research

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-10k-draft8/README.md)

27 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.9**. A new user-launched Codex session with ten reference photos and the same short [prompt](prompt.md). The user changed the target to an assembled static camera for a close 4K orbit, universal BLEND + GLB, ≤5,000 export triangles, PBR images up to 4K; no separate moving parts, target application or fixed file-size cap. **Not a matched-budget A/B** against the 10K drafts or original no-skill model.

![Actual exported models, visible meshes and Blender statistics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 7 (05) | Draft 8 (06) | Draft 9 (07) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 9,990 | 9,716 | **4,970** |
| GLB size, decimal MB | 21.06 | 9.78 | 15.07 | **11.77** |
| Materials | — | 24 | 1 | 23 |
| Embedded images | 11 | 26 | 3 | 20 |
| Wall time | 16:40 | 16:55 | 17:08 | 16:12 |
| Top-level tool calls | 38 | 69 | 73 | 60 |
| Uncached input + output | 85,420 | 144,417 | 135,894 | **124,823** |
| Total tokens incl. cache | 1,903,466 | 5,740,503 | 6,025,614 | 4,401,918 |

**Triangle budget PASS** (4,970 / 5,000): 97.77% fewer triangles than the unchanged control (44.76× reduction); the GLB is 44.11% smaller. The 5K target differs from the 10K runs, so these changes do not isolate the effect of Draft 9. Parent token counts exclude the separately metered independent reviewer (34,117 uncached input + output, 289,913 total); the measured combined uncached input + output is 158,940. Token counters are not billing or subscription-quota measures. **Visual fidelity FAIL** under the external reference audit despite the run's independent PASS on 18/18 criteria. Target application and actual runtime performance **NOT RUN**.

## Technical and visual audit

- **Export:** binary GLB and Blender re-import agree on 4,970 triangles; 5,920 exported vertices, 12 meshes, 57 primitives, 23 materials, 20 embedded images (12 base-color, 5 normal, 3 metallic/roughness). PNG dimensions range from 128 to 4,096 px per side. All 23 material definitions use OPAQUE alpha mode. BLEND has 12 meshes and 2,421 faces, 4,970 raw/evaluated triangles; all 12 meshes have UVs and the import audit found zero degenerate triangles. The GLB is within the triangle cap and texture-side cap, but a separate file-byte budget was not requested. No watertight-print validation or measured draw calls, memory, or target-application performance. More primitives/materials than the one-material Draft 8 export remain a concern; triangle reduction alone does not demonstrate lower render cost.
- **What worked:** identifiable exterior silhouette, black/silver separation, lens barrel texture/markings, and the closed camera configuration. The 4K preview and GLB exist. Real source dimensions were consulted, but exact dimensions of individual components still include photo-derived estimates.
- **Front:** strap rings/keepers are simplified and angular, controls and battery door outlines too blocky, prism transitions and lens collar approximated. The optical highlight differs from the source; physical optics were not tested.
- **Rear:** memo holder darkened and recessed rather than the lighter raised inset panel; the black strip and straight bottom edge lack the reference's local step/cutout. Viewfinder/trim profile differs. Brightness comparisons alone do not prove optical behavior.
- **Sides:** body ends and seams are too straight and geometric, metal cutouts and small controls simplify the actual contours. Strap hardware and lens mount details are approximate.
- **Top and bottom:** advance lever and dial profiles are simplified, small auxiliary markings omitted, accessory-shoe geometry and bottom fasteners/recesses lack the reference contours and depth. Functional flash fit and real mechanisms are not validated; open compartments and separately animated parts were outside scope.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

The run selected a 5K target before geometry, recorded a component budget with headroom, used Sculta for blockout and completed the model with Blender. It recorded two metadata-only construction analogues reported at 27.7K and 167.8K triangles. Neither was a comparable 5K asset, and the actual mesh/wireframe, LODs, or maps were not inspected directly. No external geometry or textures were reported reused. Analogue search therefore does not demonstrate professional topology study.

Generated normal/roughness/base-color textures are present. **A genuine high-poly to low-poly transfer bake was not performed**; procedural/generated relief maps must not be presented as evidence of high-to-low baking. The procedural texture route and low-poly construction were sufficient to reach the numeric ceiling, not the intended high-fidelity result.

The locked ledger and independent review recorded PASS, with 18 MATCH checks; the reviewer also listed two differences as non-critical (missing auxiliary film-plane mark and angular advance-lever thumb pad). The review hash matches the delivered export. Our separate reference audit found material/shape/contour and recess discrepancies outside the reviewer conclusions. **More explicit criteria alone did not establish fidelity.** The next improvement should distinguish confirmed observations from approximation, measure useful shape before simplifying, retain characteristic contours, verify real high-to-low mapping if chosen, and estimate target render cost. Validate on a second unrelated object and comparable budgets before claiming generalization.

[Fresh Blender import statistics](assets/draft9-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
