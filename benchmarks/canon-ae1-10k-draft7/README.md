# Benchmark 05 — 10K budget, independent acceptance

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous benchmark](../canon-ae1-10k-draft6/README.md)

27 December 2026 · GPT-6.3 Astra High · experimental **6.3-draft.7**. New user-launched Codex session with the same ten reference photos and a short [prompt](prompt.md). Closed camera for After Effects, 4K full-object framing, 360° turn, BLEND + GLB; ≤10,000 export triangles, ≤40 MB and maps up to 4K. The no-skill model is the unchanged visual control from Benchmark 01, not a new matched-budget test.

![Actual GLB studio comparison, Blender statistics and metrics](assets/benchmark-summary.jpg)

## Results

| Metric | No skill (01) | Draft 5 (03) | Draft 6 (04) | Draft 7 (05) |
|---|---:|---:|---:|---:|
| GLB triangles | 222,444 | 9,936 | 9,826 | **9,990** |
| GLB size, decimal MB | 21.06 | 8.98 | 13.28 | **9.78** |
| Embedded images | 11 | 18 | 3 | 26 |
| Wall time | 16:40 | 14:14 | 16:26 | 16:55 |
| Top-level tool calls | 38 | 70 | 62 | 69 |
| Uncached input + output | 85,420 | 119,687 | 137,443 | **144,417** |
| Total tokens incl. cache | 1,903,466 | 5,252,915 | 4,732,148 | 5,740,503 |

**Budget PASS**: 95.51% fewer triangles than the unchanged control (22.27× reduction), 53.6% smaller GLB. Draft 7 used 5.1% more uncached input + output than Draft 6, 20.7% more than Draft 5. Token counters describe the parent session, not aggregate subagent use, billing, or subscription quota. Visual fidelity remains **FAIL** under our reference audit; the run's own independent reviewer marked PASS.

## Technical and visual audit

- **Export:** binary and fresh Blender import agree on 9,990 triangles; 13,724 exported vertices, 1 mesh, 24 primitives/materials, 26 embedded images (6 normal, 2 metallic/roughness and 18 color images). No near-zero geometry/UV triangles at the stated audit thresholds. 1,294 boundary edges and 16 >2-face edges after approximate position welding (1 µm tolerance); not a watertight-print validation. The 130 named meshes in the BLEND are organized components, with 8,982 raw / 9,990 evaluated triangles; the export joins them into one mesh. A low triangle count does not guarantee low material/draw-call cost. Draft 6 used one primitive/material, unlike this export. After Effects runtime and compatibility **NOT RUN**.
- **What improved:** front material boundaries are closer than Draft 6 (dark lower mount, silver breech ring); the lens has legible distance/aperture scales and concentric markings. The textured body and metal remain convincing at whole-object scale. The lower rear step was corrected after reviewer feedback. The original serial markings are reproduced, but numerical fit of all individual components is unmeasured.
- **Front:** strap rings and keepers are noticeably angular, the mounting eye is a stepped cubic approximation, the battery door and adjacent controls are heavy rectangular forms, and the prism transitions remain sharp. The front optical coating is a stylized base-color texture: the dark hexagon is painted into the embedded optic map, not a lighting artifact. This differs from the bright rounded reflection in the reference; physical optics were not verified.
- **Rear:** memo holder should be a subtly curved grey frame with a raised grey insert; the GLB has nearly black separate straight rails, visible seams and a recessed center. Reinforced black full-width strip and abrupt body transitions differ; the real eyepiece is framed by more detailed trim. Its perceived brightness is not an optical test.
- **Sides:** body ends and lower cutouts should be more rounded and asymmetric; real metal transitions are smoother. Low-segment angular hardware and unusually broad vertical trim remain evident; lens aperture-ring fine knurl and small screw/controls were simplified.
- **Top:** advance lever outline and thickness are too blocky, silver dial and shoe profiles are approximate, prism shoulders too angular. The accessory shoe rails exist but functional fit and actual contact tolerances were not tested.
- **Bottom:** tripod opening rim, small socket's sculpted metallic surround, elliptical double-contact recess and central mount screw differ or are missing. Shallow recesses expressly remained as a limitation. Closed film/battery compartments were in scope; internal geometry and actual mechanics were not required or validated.

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

## Workflow and lessons

Sculta was actually used to generate a rough parametric assembly; Blender imported that GLB, completed geometry/materials and exported/re-imported the final artifact. An independent reviewer saw the final evidence, requested/identified corrections; the final review hash matches the delivered file. Its first report listed rear lower trim, bottom plate and leatherette as non-critical discrepancies. The agent revised trim, texture grain and stamp; a shallow lower socket stayed. The gate recorded both ledger and independent PASS; it verifies status/evidence consistency and export hash, not visual truth. Our later external visual audit still found the issues above, especially the rear frame and hardware. **Independent acceptance improves the process but did not yet solve fidelity.**

Before another full run, define evidence and severity for silhouette, real openings, visible material boundaries, shape of characteristic details and the agreed framing. Require unresolved visibly incorrect parts to be reported, not silently downgraded. Evaluate on a second unrelated object before claiming generalization. No change to the downloadable release is implied by these experimental results.

[Native Blender statistics](assets/draft7-blender-statistics.png) · [Measured JSON](metrics.json) · [Prompt](prompt.md) · [GLB counter](../canon-ae1-10k-triangle-budget/verify_glb.py). Model files and raw private logs are not included. Reference photos were supplied by the user; comparison views are not camera-calibrated. [Reference sources (Benchmark 01)](../canon-ae1-target-polygon-budget/README.md#references).

[Original no-skill Blender statistics](../canon-ae1-target-polygon-budget/assets/without-skill-blender-statistics.png).
