# Benchmark 01 — target triangle budget: Canon AE-1

**English** · [Русский](README.ru.md) · [All benchmarks](../README.md) · [Project](../../README.md)

![A/B summary: two GLB renders, Blender statistics, triangle counts, file sizes and time](assets/benchmark-summary.jpg)

**Optimization passed; reference fidelity did not pass.** Tested the unreleased `6.3-draft.2`, not the downloadable `v6.2`. Both independent runs used GPT-6.3 Astra High (`gpt-6.3-astra`, `high`) and the same ten reference photos. See the [single common prompt and branch conditions](prompt.md). The numeric budget was requested by the skilled branch only; this is not a matched-budget or equal-quality claim.

## Measurements

| Metric | With skill | Without skill |
|---|---:|---:|
| Exported GLB triangles | 43,976 | 222,444 |
| GLB size | 7.42 MB | 21.06 MB |
| GLB meshes / primitives | 2 / 22 | 276 / 276 |
| Blender source mesh objects | 157 | 276 |
| Embedded textures | 11 | 11 |
| Time | 28:29 | 16:40 |
| Input tokens (total) | 11,705,091 | 1,880,503 |
| Cached input | 11,576,513 | 1,818,046 |
| Uncached input | 128,578 | 62,457 |
| Output | 36,935 | 22,963 |
| Uncached input + output | 165,513 | 85,420 |
| Total tokens, including cache | 11,742,026 | 1,903,466 |

**−80.2% triangles, −64.8% GLB size.** Uncached input + output was 1.94× the control. Token counts are processing counts, not billing or quota measurements. One extra After Effects command alone took 8:04; the control was not tested in AE.

## Materials and accuracy

Reference photography used for workflow development and evaluation: [Green Mountain Camera original product gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/). The original photographs are not included in the repository.

![Actual exported model views and embedded texture maps](assets/benchmark-materials.jpg)

The skilled run produced convincing texture grain, metallic finish and fine surface treatment, with printed body markings in textures instead of geometry. It assigned the wrong black material to the front panel surrounding the lens and simplified some exterior lens details. The control preserves stronger physical rim detail but models body lettering as geometry. Both are approximations, not measured replicas. Four normal maps and two packed roughness/metallic maps are present in the skilled GLB; the control contains two normal maps and uses scalar roughness/metallic factors. Neither includes an AO texture. The skill-enabled asset re-imported and rendered in After Effects; both re-imported in Blender. Actual texture images are shown, not hypothetical maps.

## Reproducibility and evidence

- [With-skill native Blender screenshot](assets/with-skill-blender-statistics.png) · [Control native Blender screenshot](assets/without-skill-blender-statistics.png). Pixel contents preserved; file metadata stripped. Blender 4.5.3 displays 43,976 and 222,444 triangles respectively. The 3/277 viewport object counts include one empty root; 2/276 are mesh objects. Wire overlay is on; X-ray off.
- [GLB checker](verify_glb.py) · [Measured JSON and SHA-256 hashes](metrics.json). Run `python verify_glb.py model.glb` on the original exported file. The model binaries and third-party photographs are not included.
- All exported primitives include UVs and normals. Invalid indices and normals were not detected; 0 vs 4 near-zero-area triangles (threshold 5 × 10⁻¹⁵ m²).
- Both reference ZIPs have SHA-256 `dbfde4875fc50ac6505ce3f5d093bc43035e9c312cc585d7e63db302b04fa0a9`. Logs showed no tool calls referencing the opposite branch or earlier result paths, or the prohibited skill in the control. This supports isolation but does not prove absence of all indirect context.

## Conclusion

Keep export validation and polygon-budget enforcement. Treat the budget as a ceiling. Require reference-matched silhouette, materials and close-ups before accepting optimization. Make a full target-application launch optional when a validated round-trip is sufficient. Do not generalize one benchmark into a universal performance claim.

## References

- [Original camera gallery](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/)
- [Canon Camera Museum: FD 50mm f/1.8 S.C. II](https://global.canon/en/c-museum/product/fd155.html)
- [Canon Camera Museum: camera body](https://global.canon/en/c-museum/product/film93.html)

The lens II revision is a strong inference from the reference photographs, not an absolute identification.
