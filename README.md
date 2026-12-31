<h1 align="center"><img src="assets/workflow-banner.svg" alt="3D Modeling Workflow" width="100%"></h1>

<p align="center"><a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-en.zip"><b>Download EN ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-ru.zip"><b>Скачать RU ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/tag/v6.3">v6.3</a> &nbsp; · &nbsp; <a href="README.ru.md">Русский</a></p>

## [Benchmark 12 · Shure Super 55 Deluxe](benchmarks/shure-super-55-v6.3/README.md)

**“Make a 3D model of this microphone from the photos.”** Three fresh chats got the same ten photos. Two agents built tilting microphones. Workflow 6.3 asked five questions and learned that a static game prop under a 5,000-triangle cap would do.

[![Five questions, three rotating microphones, mesh density, lettering and normal maps](benchmarks/shure-super-55-v6.3/assets/demo-en.gif)](benchmarks/shure-super-55-v6.3/README.md)

| GLB | No 3D skills | Blender skills | Workflow 6.3 |
|---|---:|---:|---:|
| Questions before modeling | 0 | 0 | 5 |
| Triangles | 451,710 | 207,956 | **4,996** |
| Mesh objects | 120 | 136 | 1 |
| Materials | 10 | 8 | 1 |
| Embedded images | 3 | 4 | 3 |
| Size (MB) | 11.05 | 11.39 | 6.08 |
| Height (mm) | 176.4 | 188 | 188 |
| Head | Tilting | Tilting | Static |

Only the agent that asked received the limit. The comparison shows how questions changed the brief. The three runs had different constraints, so their triangle counts cannot isolate optimization performance.

[Test conditions and texture audit](benchmarks/shure-super-55-v6.3/README.md) · [All 12 benchmarks](benchmarks/README.md) · [Canon AE-1 · № 11](benchmarks/canon-ae1-500-draft13/README.md)

**3D Modeling Workflow** helps an AI agent ask for missing requirements, build the asset and check the exported file. Tested with Codex and Blender. The agent needs access to a 3D tool.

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

## Compatibility

Designed for the [Agent Skills standard](https://agentskills.io/specification), not a particular AI model. The modeling workflow has been tested in Codex with Blender; other compatible agents (such as Claude Code) require their own installation and authorized modeling tools and have not yet been benchmarked.

## Optional tools

[Blender Skills](https://github.com/arjun988/blender-skills) and [Sculta](https://github.com/wrong-nebula/sculta) may be used when relevant and available. They are optional, not bundled, not automatically installed, and governed by their own licenses.

## Format and attribution

Developed with AI assistance by Polaris174. [MIT License](LICENSE) for the original skill, code and documentation by Polaris174. [Third-party and benchmark imagery exclusions](NOTICE.md). Contributions are welcome: fork the repository, propose changes via pull requests, and include reproducible evidence for claimed improvements.
