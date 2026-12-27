# Benchmark 02 — 10K exported triangles

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-target-polygon-budget/README.md)

27 December 2026 · GPT-6.3 Astra High · unreleased **6.3-draft.4** · same ten reference photos (each image hash matched Benchmark 01). One new skill-equipped run; no new control. The user manually launched Codex with a short, natural [prompt](prompt.md), explicitly invoked the installed skill, and answered its three clarifying questions. Agreed deliverable: closed Canon AE-1 camera, 4K full-object framing and 360° turn, BLEND + GLB, ≤10,000 export triangles, ≤40 MB, ≤4K maps.

![Actual GLB studio render, native Blender mesh statistics and results](assets/benchmark-summary.jpg)

## Results

| Metric | Benchmark 01: no skill | Benchmark 01: draft.2 | Benchmark 02: draft.4 |
|---|---:|---:|---:|
| Export triangle ceiling | Not supplied | 60,000 | **10,000** |
| Actual GLB triangles | 222,444 | 43,976 | **9,958** |
| GLB size (decimal MB) | 21.06 | 7.42 | 13.10 |
| Embedded images | 11 | 11 | 26 |
| Wall time | 16:40 | 28:29 | **13:24** |
| Top-level tool calls | 38 | 125 | **50** |
| Uncached input + output | 85,420 | 165,513 | **112,358** |
| Total tokens (including cached) | 1,903,466 | 11,742,026 | 3,301,442 |

Against the unchanged no-skill control: **95.5% fewer triangles, 37.8% smaller GLB, but 31.5% more uncached input + output**. The [original control Blender screenshot](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png) is reused in the summary card.

Against the prior skilled run: **77.4% fewer triangles, 32.1% fewer uncached input + output tokens, 60% fewer top-level calls, 52.9% shorter time**; GLB bytes increased 76.6%. The new run still used 31.5% more uncached input + output than the old no-skill result. Changed budget, brief, prompt, and target-app QA scope mean this is a stress test, **not a controlled A/B demonstration of causality**. Token figures are session instrumentation, not billed cost or subscription-quota debit.

## Independent verification

- **PASS — GLB budget:** 9,958 triangles, 12,042 exported vertices, 1 mesh, 28 primitives/materials, 13,099,680 bytes, 26 embedded images (16 Base Color, 8 Normal, 2 packed Metallic/Roughness; 8 narrow strips have a 4096 px side). Reimport verified; native [Blender screenshot](assets/draft4-blender-statistics.png), [metrics](metrics.json), [repeatable GLB counter](verify_glb.py): `python verify_glb.py model.glb --max-tris 10000 --max-bytes 40000000`. No near-zero geometry triangles at area <1e-14 m²; 24 near-zero UV triangles on the thin battery-door grip sidewalls. Indices valid, normals and tangents finite and normalized. The counter is a metadata check, not full mesh or visual validation.
- **Master is not 10K:** BLEND contains 111 meshes, 22,242 raw / 80,222 evaluated triangles, 104 Bevel and 104 Weighted Normal modifiers. Export used Triangulate, with a successful retry after a tangent-related failure. The master has 340 evaluated near-zero geometry triangles and 298 near-zero UV triangles under the audit thresholds. A separate editable master is allowed by the brief; do not confuse it with the export.
- **FAIL — visual fidelity:** the silver mount material is improved, body texture and lens lettering are present. Strap eyelets and rings remain visibly faceted; the buckle slot is imitated by a dark mesh, not a physical opening. The body and prism are too angular, rear eyepiece and memo holder simplified; lens front depth/curvature and optical appearance differ. The flash-shoe base intersects the sloped prism by approximately 3.6 mm at its front in the master; independent GLB component checks confirmed overlap. Rails, walls and contacts do not intersect the prism (at least ~0.99 mm vertical clearance to its top); no exact real mating-part dimensions or functional fit test. Lower profile of the base warrants refinement, but intentional seating/contact is not itself proof of a functional defect.
- **Workflow:** draft.4 and relevant Blender specialist skills loaded, Context Mode and GLB counter used. Blockout plus reference render checks, local edits, textures, export/reimport evidenced. Sculta invocation not evidenced (optional, not mandatory); no Decimate invocation found. No clear separate critical-part table or quantified screen-space check before detailing, so only partial adherence to the fidelity gate. **After Effects NOT RUN**; no runtime claim.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

Reference images and orthographic review are not camera-calibrated. The optical coating is an artistic texture, not an optical simulation. The results are for the exported artifact measured in Blender and its actual binary; neither the model files nor private session logs are included here.

Photo references: [Green Mountain Camera gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/) and [Canon Camera Museum](https://global.canon/en/c-museum/product/film93.html). See [Benchmark 01 sources](../canon-ae1-target-polygon-budget/README.md#references).
