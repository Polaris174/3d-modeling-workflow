# Benchmark 08 — 5K budget, single atlas and real analogue study

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-5k-draft9/README.md)

27 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.10**. A new user-launched Codex session with ten reference photos and the same short [prompt](prompt.md). The brief was a static assembled camera for a whole-object 4K orbit, universal BLEND + GLB, ≤5,000 export triangles, one material, 1–4 GLB primitives, 3–4 maps up to 2K, GLB ≤30 MB. This differs from Draft 9 (up to 4K textures, no fixed material, primitive or file-size cap) and the original unbudgeted control. **Not a matched-conditions A/B test.**

![Actual exported models, visible meshes and Blender statistics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 8 (06) | Draft 9 (07) | Draft 10 (08) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 9,716 | 4,970 | **4,998** |
| GLB size, decimal MB | 21.06 | 15.07 | 11.77 | **13.39** |
| Materials | — | 1 | 23 | **1** |
| GLB primitives | — | 12 | 57 | **1** |
| Embedded images | 11 | 3 | 20 | **3 × 2K** |
| Wall time | 16:40 | 17:08 | 16:12 | **18:14** |
| Uncached input + output (parent) | 85,420 | 135,894 | 124,823 | **154,090** |
| Independent reviewer, uncached input + output | — | 27,169 | 34,117 | **44,329** |
| Combined measured uncached input + output | 85,420 | 163,063 | 158,940 | **198,419** |

**Technical budget PASS:** all five limits met. The export has 97.75% fewer triangles than the unchanged control (44.51× reduction); the GLB is 36.42% smaller. The stricter material/image requirements mean these changes cannot isolate the effect of the skill. Combined measured uncached input plus output was 198,419, up 24.84% from Draft 9; parent and reviewer together recorded 7,831,529 cached input tokens and 8,029,948 total tokens. Token counters are not billing or subscription-quota measures. **External visual fidelity FAIL** despite the run's independent PASS. Target application and actual runtime performance **NOT RUN**.

## Technical and visual audit

- **Export:** binary GLB and a fresh Blender import agree on 4,998 triangles, 7,696 vertices, one mesh and one primitive. One double-sided, opaque PBR material uses three embedded 2,048 × 2,048 PNGs: base color, normal and packed metallic/roughness. The BLEND contains one mesh, 2,708 vertices, 2,349 faces, 4,998 raw/evaluated triangles and named vertex groups for major components. No missing textures, degenerate geometry or zero-area, nonfinite or out-of-range active UV triangles were found. These checks do not prove runtime performance or watertight manufacturing geometry.
- **UV:** coarse 128 × 128 sampling measured 11,992 occupied cells (73.19% occupancy), of which 731 were multiply covered (~6.1% of the occupied cells). 1,906 triangles were too small to contain a cell center. Intentional shared UV regions are documented; sampling is only a diagnostic, not exact overlap or a demonstrated defect.
- **Geometry budget:** lens 2,304 triangles (46.1%); top controls 1,076 (21.5%); chassis 518; front fittings 402; strap hardware 300; prism 256; finder/shoe 142. The lens and top controls receive 67.6% of the total budget. Their priority should be reconsidered against the fidelity of body and controls, rather than reducing the target blindly.
- **What worked:** recognizable exterior proportions, silver/black separation and material/marking appearance; rear memo-holder shape and inset material are more coherent than Draft 9. A whole-camera 4K preview exists. Component dimensions still include photo-derived estimates.
- **Front and sides:** strap clips and lugs are angular and simplified; prism shoulder/seam profiles deviate; body corners, steps and strips are too square. Side B release/button is missing. Lens surround material and mount skirt profiles differ; reflections alone are not optical validation.
- **Rear, top and bottom:** rear finder trim and rim profile differ; advance lever is chunky, dial/rewind crank profiles and roof ridge are simplified, underside mount contours are too angular. Full-frame recognition is good, but strict replica fidelity is not demonstrated. Open internal compartments, real lens optics, functional mechanisms and target-app import were not tested.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

Sculta was used for a real parametric blockout; the final mesh was built separately in Blender. Two human-authored native Blender analogues were opened and numerically measured, the 10,168-triangle Boombox and the 58,526-triangle Drill Press (Poly Haven). Neither is close to the agreed 5K budget, and there is no evidence their actual wireframes or UV maps were visually studied. Context Mode was not invoked. No exact-target donor reuse was observed in the session.

**No genuine high-to-low geometry transfer bake was performed:** the connected normal map was generated from a height field; this is a valid surface-detail technique but not equivalent to a high-to-low bake. The next revision should budget geometry according to silhouette, contact and visual importance, and use appropriately selected human topology/UV examples rather than rely on counts alone.

The locked criteria contained 26 rows (6 blockout, 20 final) with paired evidence. The independent reviewer found three errors on its first pass, then checked six updated view pairs and the final export hash, and reported PASS. However, 18 out of 20 individual observations were carried over from its earlier report. The later sweep continued to note angular lever geometry, missing fasteners, differing underside and rewind-crank contours; these were omitted from the issues list despite no pre-approved deviations. Several criteria tested presence rather than exact contour. The separate visual audit failed. Hashes establish evidence identity, not visual correctness; the next revision should ensure fresh, feature-specific evidence and prevent unresolved critical discrepancies from being hidden by a summary PASS.

[Fresh Blender import statistics](assets/draft10-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
