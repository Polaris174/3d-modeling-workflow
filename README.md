<h1 align="center"><img src="assets/workflow-banner.svg" alt="3D Modeling Workflow" width="100%"></h1>

<p align="center"><a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-en.zip"><b>Download EN ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-ru.zip"><b>Скачать RU ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/tag/v6.3">v6.3</a> &nbsp; · &nbsp; <a href="README.ru.md">Русский</a></p>

**Give your AI agent a triangle budget, reference photos and an export format.** 3D Modeling Workflow guides the agent through modeling, UVs and texturing, then asks it to reopen the export and check what actually shipped.

The skill runs inside a compatible agent. To create files, the agent needs access to a 3D tool. **Tested with Codex and Blender.**

## Canon AE-1 in 500 triangles

Can a game prop keep its silhouette on a tight budget? In [benchmark 11](benchmarks/canon-ae1-500-draft13/README.md), the experimental **6.3-draft.13** export met the 500-triangle limit with one material. The camera matched the reference photos only partially.

[![Benchmark 11: 500 triangles, meshes and original control](benchmarks/canon-ae1-500-draft13/assets/benchmark-summary.jpg)](benchmarks/canon-ae1-500-draft13/README.md)

The earlier control used 222,444 triangles. The runs had different conditions. The downloadable v6.3 has yet to complete a full modeling benchmark.

## Get started with Codex

1. **Download one ZIP** using the links above. Both languages use the same folder name. Back up any existing installation.
2. **Extract the entire `3d-modeling-workflow/` folder** into one of the locations below. Keep `SKILL.md`, `references/` and `scripts/` together.
3. **Start a new session** with access to Blender. Attach your photos if available and try this prompt.

| Installation | Destination |
|---|---|
| Windows | `%USERPROFILE%\.agents\skills\` |
| macOS / Linux | `~/.agents/skills/` |
| Project only | `.agents/skills/` |

```text
$3d-modeling-workflow
Create a vintage microphone for a PC game. Keep the GLB under 1,000 triangles.
Deliver the editable BLEND and the GLB. Report the exported triangle count.
```

[English source](editions/en/3d-modeling-workflow/) · [Russian source](3d-modeling-workflow/) · [Example prompts](examples.md) · [Changelog](CHANGELOG.md)

## How it works

| Stage | What the agent does |
|---|---|
| Brief & research | Short numbered questions for missing decisions; target use/platform, framing, constraints, outputs and reference coverage. Research exact version, scale, shape and materials. |
| Geometry | Study suitable human-made technical examples where available; lock distinctive shapes, profiles and openings. Use matched views and allocate geometry by visible contribution, not arbitrary detail. |
| UVs & materials | Choose suitable UV/atlas/material budgets, measure stretch and check actual texture placement. Use real high-to-low baking when justified; distinguish spatial transfer from surface relief. |
| Adapt & optimize | Optimize actual exports to target constraints: triangles, primitives, materials, texture memory, file size, or physical fit and deformation as appropriate. |
| Verify & export | Compare current exports to locked reference views and separate local shape crops; measure agreed contours where applicable, use discrepancy-first independent review and executable delivery checks. Report unresolved deviations and untested runtime separately. |

For games and mods, editing/VFX, product visualization, animation, and 3D printing. The scope and checks adapt to the intended use.

## Benchmark 11 · Results and limitations

Input references: [original product photographs](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/) · 10 views selected from the Green Mountain Camera gallery.

| Metric | Draft 13 | No-skill control |
|---|---:|---:|
| Triangles | 500 / 500 | 222,444 |
| GLB materials / primitives / maps | 1 / 1 / 3 × 3072² | — |
| GLB size | 14.13 MB | 21.06 MB |
| Wall time | 26:04 | 16:40 |
| Uncached input + output (parent session) | 174,553 | 85,420 |

<details>
<summary>Test conditions, review costs and release checks</summary>

All agreed technical budgets passed. External visual fidelity is PARTIAL despite the run's ACCEPTED delivery verdict. Actual spatial relief transfer and six paired views were established, not independent high-poly source fidelity or camera-calibrated replica accuracy. Three independent reviews used another 125,100 uncached-input-plus-output tokens (combined 299,653). The intake contained implementation hints; the unchanged control is not a new paired test. Runtime was not requested.

The benchmark section records the development drafts. The final v6.3 changes passed focused regression and intake checks; a new full modeling benchmark of the release has not been run.

</details>

[All eleven benchmarks, version comparison and test conditions →](benchmarks/README.md)

## Compatibility

Designed for the [Agent Skills standard](https://agentskills.io/specification), not a particular AI model. The modeling workflow has been tested in Codex with Blender; other compatible agents (such as Claude Code) require their own installation and authorized modeling tools and have not yet been benchmarked.

## Optional tools

[Blender Skills](https://github.com/arjun988/blender-skills) and [Sculta](https://github.com/wrong-nebula/sculta) may be used when relevant and available. They are optional, not bundled, not automatically installed, and governed by their own licenses.

## Format and attribution

Developed with AI assistance by Polaris174. [MIT License](LICENSE) for the original skill, code and documentation by Polaris174. [Third-party and benchmark imagery exclusions](NOTICE.md). Contributions are welcome: fork the repository, propose changes via pull requests, and include reproducible evidence for claimed improvements.
