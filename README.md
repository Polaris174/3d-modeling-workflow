<h1 align="center"><img src="assets/workflow-banner.svg" alt="3D Modeling Workflow" width="100%"></h1>

<p align="center"><a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-en.zip"><b>Download EN ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/download/v6.3/3d-modeling-workflow-ru.zip"><b>Скачать RU ↓</b></a> &nbsp; · &nbsp; <a href="https://github.com/Polaris174/3d-modeling-workflow/releases/tag/v6.3">v6.3</a> &nbsp; · &nbsp; <a href="README.ru.md">Русский</a></p>

**3D Modeling Workflow** helps an AI agent ask for missing requirements, build the asset and check the exported file. Tested with Codex and Blender. The agent needs access to a 3D tool.


[Quick start](#get-started-with-codex) · [Prompt examples](#what-to-ask-the-agent) · [FAQ](#faq)

## [Benchmark 12 · Shure Super 55 Deluxe](benchmarks/shure-super-55-v6.3/README.md)

**“Make a 3D model of this microphone from the photos.”** Three chats got the same ten photos. Watch what happens when the agent asks where the model will be used.

[![Five questions, three rotating microphones, mesh density, lettering and normal maps](benchmarks/shure-super-55-v6.3/assets/demo-en.gif)](benchmarks/shure-super-55-v6.3/README.md)

### What the three runs showed

**Workflow 6.3** asked five questions and learned that the game needed a static microphone with a 5,000-triangle limit. The exported GLB used **4,996 triangles and one material**. After reimport into Blender, the model measured **188.02 mm** tall against 188 mm in the [Shure drawing](https://pubs.shure.com/view/guide/Super-55/en-US.pdf). It passed an independent review of the agreed views and details.

Neither of the other agents asked for the budget, so neither received it. Both built tilting heads.

- **No 3D skills** — 451,710 triangles. This agent estimated dimensions from photos. Its model measured **176.4 mm** tall. The black handle plate was nearly rectangular, while the plate in the photo tapers toward the base.
- **Blender skills without Workflow** — 207,956 triangles. This agent consulted the Shure drawing and matched the **188 mm** height.

### How Workflow allocates triangles

The skill guides the agent to study the topology and UV layouts of available professional models with similar uses and budgets. This helps the agent decide which details need geometry to preserve the silhouette and which can be represented with textures.

On the Workflow microphone, the grille slots and connector openings are modeled in geometry. A normal map adds fine surface detail to the blue foam. The final close-up shows the same model with the map off and on.

<details>
<summary>Compare GLB exports and token usage</summary>

| GLB | No 3D skills | Blender skills | Workflow 6.3 |
|---|---:|---:|---:|
| Questions before modeling | 0 | 0 | 5 |
| Triangles | 451,710 | 207,956 | **4,996** |
| Mesh objects | 120 | 136 | 1 |
| Materials | 10 | 8 | 1 |
| Embedded images | 3 | 4 | 3 |
| Size (MB) | 11.05 | 11.39 | 6.08 |
| Height (mm) | 176.4 | 188 | 188.02 |
| Head | Tilting | Tilting | Static |
| Main chat tokens¹ | 61,657 | 91,435 | 207,149 |
| Including independent review¹ | 61,657 | 91,435 | **296,433** |

¹ Uncached input plus output. In test 12, the Workflow main chat used 236% more than the no-3D-skills chat and 127% more than the Blender-skills chat. Only Workflow had a separate review. These are counts for this task, not billing estimates.

</details>

[Test conditions and texture audit](benchmarks/shure-super-55-v6.3/README.md) · [All 12 benchmarks](benchmarks/README.md) · [Canon AE-1 · № 11](benchmarks/canon-ae1-500-draft13/README.md)

## Get started with Codex

The ZIP contains the skill, its reference guides and scripts. Install Blender separately and make sure Codex can launch it or connect to it.

1. **Download one ZIP** using the links above. Both languages use the same folder name. Back up any existing installation.
2. **Extract the entire `3d-modeling-workflow/` folder** into one of the locations below. Keep `SKILL.md`, `references/` and `scripts/` together.

| Installation | Destination |
|---|---|
| Windows | `%USERPROFILE%\.agents\skills\` |
| macOS / Linux | `~/.agents/skills/` |
| Project only | `.agents/skills/` |

3. **Open a new Codex session** with access to Blender. Attach your reference photos if you have them. Start with one of the prompts below.

## What to ask the agent

Give the agent the constraints you already know. If you are unsure about the rest, ask it to suggest settings.

**Game prop**

```text
$3d-modeling-workflow
Make a microphone for a PC game from these photos.
Players can inspect it from all sides. Keep the GLB at or below 5,000 triangles.
```

**Video editing**

```text
$3d-modeling-workflow
Model this microphone for a slow close-up in a 4K video.
I need an editable Blender scene and a head that tilts on its hinge.
```

**3D printing**

```text
$3d-modeling-workflow
Make a 12 cm tall display model of this microphone for FDM printing.
I need an STL. Help me choose wall thickness and decide where to split the model.
```

[English source](editions/en/3d-modeling-workflow/) · [Russian source](3d-modeling-workflow/) · [Example prompts](examples.md) · [Changelog](CHANGELOG.md)

## FAQ

<details>
<summary>Where do I install this?</summary>

Install the skill in your AI agent. In Codex, check that the extracted path ends in `3d-modeling-workflow/SKILL.md`. Blender runs separately.

</details>

<details>
<summary>Do I need MCP or any other skills?</summary>

MCP is optional. The agent needs a way to control a 3D tool, such as running Blender from the command line. The extra Blender skills in the demo are optional.

</details>

<details>
<summary>Will the agent always ask five questions?</summary>

It asks about missing decisions. A complete brief may need no follow-up. If you do not know a triangle budget, describe the platform and how close the viewer gets.

</details>

<details>
<summary>Do I need ten photos?</summary>

Ten was the input for this test. Start with clear views of the same version from the front, back and sides. Include close-ups of distinctive parts and one known dimension when possible.

</details>

<details>
<summary>Can I use a game model for printing?</summary>

A game mesh can contain open surfaces and details drawn in textures. For printing, request real dimensions, solid geometry and checks for wall thickness and fit.

</details>

<details>
<summary>Does a successful export guarantee performance?</summary>

No. Check the asset in your target application. The microphone was reimported into Blender and was not tested in a game engine.

</details>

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
