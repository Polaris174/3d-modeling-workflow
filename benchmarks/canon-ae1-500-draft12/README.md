# Benchmark 10 — 500-triangle budget, planar relief bake and UV correction

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-1k-draft11/README.md)

28 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.12**. A new user-launched Codex session with ten reference photographs and the same game-ready [prompt](prompt.md). The agreed brief was a static closed exterior for PC/consoles, close framing at 1024p, BLEND + GLB, ≤500 export triangles, one opaque material, one primitive, at most three images up to 4K, GLB ≤30 MB. Geometry and texture checks were required; game-engine runtime testing was not requested. The 500-triangle ceiling differs from Draft 11's 1K brief and earlier versions. **Not a matched-conditions A/B test.**

![Actual exported models, visible meshes and Blender statistics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 10 (08) | Draft 11 (09) | Draft 12 (10) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 4,998 | 1,000 | **498** |
| GLB size, decimal MB | 21.06 | 13.39 | 17.59 | **19.60** |
| Materials | — | 1 | 1 | **1** |
| GLB primitives | — | 1 | 1 | **1** |
| Embedded images | 11 | 3 × 2K | 3 × 4K | **3 × 4K** |
| Wall time | 16:40 | 18:14 | 15:53 | **19:15** |
| Uncached input + output (parent) | 85,420 | 154,090 | 135,644 | **143,504** |
| Independent reviewer, uncached input + output | — | 44,329 | 60,914 | **34,056** |
| Combined measured uncached input + output | 85,420 | 198,419 | 196,558 | **177,560** |

**Technical budget PASS:** 498 triangles, one material, one GLB primitive, three 4K maps, 19.60 MB. The export has 99.78% fewer triangles than the unchanged control (446.67× reduction), and the GLB is 6.95% smaller. The file is larger than Draft 11 despite fewer triangles: the texture payload matters. Combined uncached input plus output was 177,560, down 9.67% from Draft 11; cached input was 7,782,109 and the combined total was 7,959,669. Token counters are not billing or subscription-quota measures. **External visual fidelity PARTIAL:** technical and UV improvements are genuine, but strict replica fidelity was not established. The run's own final delivery report marked ACCEPTED. Runtime was **NOT REQUESTED**, not a demonstrated game-engine PASS.

## Technical and visual audit

- **Export:** binary GLB and fresh Blender import agree on 498 triangles, 630 vertices, one mesh, one material and one primitive. The BLEND contains 316 vertices, 498 triangles and 13 named vertex groups. The embedded 4,096 × 4,096 PNGs are Enamel (base color), ORM (metallic/roughness channels used) and Normal. The GLB preserves the supplied atlas and normal map.
- **UV:** measured geometric overlap test returned no overlapping triangle pairs. One 256 × 256 cell sampling measured 45,698 occupied cells (69.73%). Global UV anisotropy p95 is 1.101, maximum 1.664. The local front annulus is approximately 1.021, bevel 1.101, compared with Draft 11's approximately 2.253 stretch on its steep front rim. The local distortion strongly improved; this is not a warrant of visual correctness in every region.
- **Geometry budget:** lens 214 triangles; body and prism 100; timer/shutter/rewind discs 96; remaining small details 88, total 498. The front render and lettering show better alignment than Draft 11, while the lens circumference remains faceted. Consider character-defining profiles first rather than relying on excess texel resolution.
- **External visual review:** recognizable exterior proportions and black-silver materials, with improved rendering of the lens-ring graphic. At detailed inspection the lens is angular, the crank is simplified, the rear trim is approximate and the knurling differs from the original. The opposite-side reference was supplied but no corresponding final paired view is recorded; only five sides were reviewed. The comparison board explicitly marks that view as NOT REVIEWED, rather than fabricating evidence. Strict accuracy remains incomplete under the agreed framing.
- **Scope:** runtime engine, platform-specific collision, LODs, real draw calls, frame time, optics, interior and disassembly were outside the requested checks.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

Sculta was used for initial massing. Two human-authored Poly Haven samples were studied: Painted Wooden Stool (676 triangles; closer budget) and Boombox (10,168 triangles; closer construction type), with topology and UV study recorded. No geometry or textures from those examples were transferred.

**Actual selected-to-active tangent normal bake was executed** in Cycles: 4,051,234 evaluated high-relief triangles to 498 receiver triangles in a flattened atlas, 4K normal map, with a matching normal-map hash in the final export. This is a genuine planar relief geometry transfer for microdetails and **not** a bake of a complete high-poly 3D camera onto a complete low-poly 3D camera. It does not validate curved geometry, silhouette or reference fidelity. The final normal map and checker were examined; the local UV improvement is measured separately.

The locked delivery contract was executed, and the final machine report was ACCEPTED (technical, fidelity, UV and bake marked PASS; runtime not requested). This is progress in exercising the validation gate, but the external audit remains PARTIAL because the final independent review missed visible differences and had incomplete view coverage. A machine-checked verdict and evidence hashes are not proof that the visual judgment itself is correct. The next revision should require critical view coverage and shape-specific evidence and distinguish planar relief bake from 3D high-to-low geometry transfer.

[Fresh Blender import statistics](assets/draft12-blender-statistics.json) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
