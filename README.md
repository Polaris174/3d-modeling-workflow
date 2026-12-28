<p align="center"><img src="assets/workflow-banner.svg" alt="3D Modeling Workflow" width="100%"></p>

# 3D Modeling Workflow

**English** · [Русский](README.ru.md)

A practical Agent Skill for creating, adapting, and delivering 3D assets with AI. It guides reference research, geometry, UVs and materials, optimization, validation, and export. It is an instruction package, not a standalone mesh generator; creating model files requires a suitable 3D tool.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-37b5a2)](https://agentskills.io/specification) [![Blender](https://img.shields.io/badge/Blender-workflow-e87d0d)](https://www.blender.org/) [![Release](https://img.shields.io/badge/release-v6.2-0969da)](https://github.com/Polaris174/3d-modeling-workflow/releases)

## Quick start

**Downloadable release: [v6.2](https://github.com/Polaris174/3d-modeling-workflow/releases/tag/v6.2).** The benchmark section records experimental 6.3 drafts, not the released version.

1. Download one edition: [English ZIP](https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.2/3d-modeling-workflow-en.zip) · [Russian ZIP](https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.2/3d-modeling-workflow-ru.zip). The archives are self-contained and use the same skill name; install only one.
2. Copy the inner `3d-modeling-workflow/` folder, including `references/`, into the skill directory supported by your agent. For Codex: `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills\`) or the project's `.agents/skills/`. Back up an existing version before replacing it.
3. Open a new Codex session, invoke `$3d-modeling-workflow`, and attach your reference images if available.

```text
$3d-modeling-workflow
Create a realistic vintage microphone for a close-up video edit.
I need a BLEND source and a GLB export.
```

[English source](editions/en/3d-modeling-workflow/) · [Russian source](3d-modeling-workflow/) · [Example prompts](examples.md) · [Changelog](CHANGELOG.md)

## Compatibility

Designed for the [Agent Skills standard](https://agentskills.io/specification), not a particular AI model. The modeling workflow has been tested in Codex with Blender; other compatible agents (such as Claude Code) require their own installation and authorized modeling tools and have not yet been benchmarked.

## How it works

| Stage | What the agent does |
|---|---|
| Brief & research | Establish purpose, target software, formats, scope and dimensions. For a new detailed asset, request at least ten useful references unless a smaller set is agreed. |
| Geometry | Block out the form; preserve meaningful silhouette and topology. |
| UVs & materials | Use meaningful PBR maps for surface detail; use geometry for volume, contact and functional details. |
| Adapt & optimize | Apply constraints appropriate to the asset's purpose. |
| Verify & export | Inspect actual exports, re-import where possible, distinguish limitations from confirmed tests. |

For games and mods, editing/VFX, product visualization, animation, and 3D printing. The scope and checks adapt to the intended use.

## Latest benchmark

**[Benchmark 11 — 6.3-draft.13: 500 triangles, spatial relief bake and six-view acceptance](benchmarks/canon-ae1-500-draft13/README.md)**

Input references: [original product photographs](https://www.gmcamera.com/product/used-canon-ae-1-35mm-slr-silver-camera-w-50mm-f-1-8-lens/) · 10 views selected from the Green Mountain Camera gallery.

[![Benchmark 11: 500 triangles, meshes and original control](benchmarks/canon-ae1-500-draft13/assets/benchmark-summary.jpg)](benchmarks/canon-ae1-500-draft13/README.md)

| Metric | Draft 13 | No-skill control |
|---|---:|---:|
| Triangles | 500 / 500 | 222,444 |
| GLB materials / primitives / maps | 1 / 1 / 3 × 3072² | — |
| GLB size | 14.13 MB | 21.06 MB |
| Wall time | 26:04 | 16:40 |
| Uncached input + output (parent session) | 174,553 | 85,420 |

All agreed technical budgets passed. External visual fidelity is PARTIAL despite the run's ACCEPTED delivery verdict. Actual spatial relief transfer and six paired views were established, not independent high-poly source fidelity or camera-calibrated replica accuracy. Three independent reviews used another 125,100 uncached-input-plus-output tokens (combined 299,653). The intake contained implementation hints; the unchanged control is not a new paired test. Runtime was not requested. Experimental draft, not the downloadable release.

[All eleven benchmarks, version comparison and test conditions →](benchmarks/README.md)

## Optional tools

[Blender Skills](https://github.com/arjun988/blender-skills) and [Sculta](https://github.com/wrong-nebula/sculta) may be used when relevant and available. They are optional, not bundled, not automatically installed, and governed by their own licenses.

## Format and attribution

Packaged according to the [Agent Skills specification](https://agentskills.io/specification). Developed with AI assistance from practical 3D asset work. The installable packages contain only the workflow and five references for each language. [MIT License](LICENSE) for the original skill, code and documentation by Polaris174; [third-party and benchmark imagery exclusions](NOTICE.md). Contributions are welcome: fork the repository, propose changes via pull requests, and include reproducible evidence for claimed improvements.
