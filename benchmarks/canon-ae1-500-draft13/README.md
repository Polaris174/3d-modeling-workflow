# Benchmark 11 — 500-triangle budget, spatial relief bake and six-view acceptance

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-500-draft12/README.md)

28 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.13**. A new user-launched Codex session with ten original reference photographs and the same game-ready [initial prompt](prompt.md). The brief was a static closed exterior for PC/consoles, close framing at 1024p, BLEND + GLB, ≤500 export triangles, one opaque material and primitive, at most three images up to 4K, GLB ≤30 MB. No game-engine runtime testing requested. The user supplied additional implementation hints at intake; a previous interrupted run is separate and not counted. **Assisted intake; not a clean autonomous or matched-conditions A/B test.**

![Actual exported models, visible meshes and Blender statistics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 11 (09) | Draft 12 (10) | Draft 13 (11) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 1,000 | 498 | **500** |
| GLB size, decimal MB | 21.06 | 17.59 | 19.60 | **14.13** |
| Materials | — | 1 | 1 | **1** |
| GLB primitives | — | 1 | 1 | **1** |
| Embedded images | 11 | 3 × 4K | 3 × 4K | **3 × 3072²** |
| Wall time | 16:40 | 15:53 | 19:15 | **26:04** |
| Uncached input + output (parent) | 85,420 | 135,644 | 143,504 | **174,553** |
| Independent reviewers, uncached input + output | — | 60,914 | 34,056 | **125,100** |
| Combined measured uncached input + output | 85,420 | 196,558 | 177,560 | **299,653** |

**Technical budget PASS:** 500 triangles, one opaque material, one GLB primitive, three 3072 × 3072 maps, 14.13 MB. 99.78% fewer triangles than the unchanged control (444.888× reduction), and 32.90% smaller GLB. The GLB is 27.89% smaller than Draft 12. Combined measured uncached input plus output was 299,653 (+68.76% vs Draft 12); three independent review sessions were needed. Token counters are not billing or subscription-quota measures. **External visual fidelity PARTIAL:** the run's machine report is ACCEPTED; independent external inspection does not establish close-up replica accuracy. Runtime was **NOT REQUESTED**, not a demonstrated game-engine PASS.

## Technical and visual audit

- **Export:** binary GLB and fresh Blender 4.5.18 import agree on 500 triangles, 708 exported vertices, one mesh, material and primitive. Fresh import: 1,104 edges and 500 faces. Editable BLEND: 314 vertices, 799 edges, 500 faces, one object and material, no active modifiers and 98 open/non-manifold edges. A closed visual exterior is not a watertight mesh or print certification.
- **UV:** coarse sampled atlas occupancy 74.58%; geometric triangle-intersection test found no positive-area overlaps at its tolerance. Global anisotropy p95/max ≈ 1.166/1.166 vs Draft 12's 1.101/1.664. Peak distortion improves, p95 rises slightly; this is not proof of visual accuracy everywhere.
- **Scope and bake:** actual selected-to-active tangent normal transfer on spatial receiver surfaces, not Draft 12's planar atlas approach. Source: 3,871,950 high triangles derived from low surfaces using raster displacement and analytic curves; actual receiver: 500 triangles. The receiver's map association and world/UV correspondence matched 500/500, all 2,000 nearest-source samples within locked 0.003 m, max 0.0004299 m. A workspace modification used a batched BVH adapter over all high triangles, verified against Blender's FromObject. These checks do not prove source/reference fidelity, full bake-ray coverage or independently modeled high-poly shape.
- **External visual review:** final six paired views and the hero render were inspected. Both sides are now documented. The lens inscription, color separation and relief are legible, with useful normal on/off changes. The hot shoe is too slab-like compared with the characteristic open rail/channel shape; prism transitions, winding crank and body corners remain angular. Strap loops are now open but simplified; rear eyepiece and trim remain approximate. Bottom controls are identifiable. Orthographic renders are paired with slightly perspective photographs, not calibrated for exact dimensional comparison. A 500-triangle ceiling requires prioritization, not unlimited detail.
- **Scope:** runtime engine, platform collision, LODs, real draw calls, frame time, optics, interior and disassembly outside requested checks. The user-supplied interior views do not make interior geometry a requirement.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

The new delivery contract included six views. Independent review 1 failed the prism crest; review 2 failed the filled strap openings and an extra red mark; review 3 passed after revision. The final machine report was ACCEPTED (technical, fidelity, UV and bake PASS; runtime not requested). This is progress in catching and correcting errors, not proof that all visual defects are resolved.

Local gate generation still filled PASS/MATCH judgments programmatically, the contour measurement helper was not invoked, and the flash shoe had no separate locked local shape check. A generic full-view PASS did not capture that characteristic shape discrepancy. To improve: ask short plain-language intake questions, lock separately observable critical features and require a matched-angle local comparison at the same intended screen size; allocate geometric budget to silhouette and negative spaces before microdetail. Keep scope explicit and avoid repeated speculative reruns.

[Fresh Blender import statistics](assets/draft13-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included; original source photos are linked, not copied.

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
