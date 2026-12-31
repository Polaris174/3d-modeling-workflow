# Benchmark 12 · Shure Super 55 Deluxe

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous test](../canon-ae1-500-draft13/README.md)

**“Make a 3D model of this microphone from the photos.”** The agent using Workflow 6.3 asked five questions and learned the game asset had a 5,000-triangle limit. The other agent chose a tilting head and its own budget.

![Five questions, two rotating Blender models, wireframes, labels and normal maps](assets/demo-en.gif)

| GLB | Without Workflow | With Workflow 6.3 |
|---|---:|---:|
| Questions before modeling | 0 | 5 |
| Triangles | 207,956 | **4,996** |
| Materials | 8 | 1 |
| Embedded images | 4 | 3 × 2048² |
| File size | 11.39 MB | 6.08 MB |
| Head | Tilting | Static |

Only the agent that asked received the limit. Other Blender skills were available in both chats. This pair illustrates how asking questions changed the brief. It cannot isolate optimization performance under equal constraints.

## What each agent knew

Two fresh Codex chats used GPT-6.3 Astra High, Blender and the same ten reference photos. Both received the Russian request translated above, with the archive path. One explicitly excluded `3d-modeling-workflow`. The other invoked the installed Russian v6.3 skill. The GIF condenses the dialogue and renders both GLBs from matching angles under the same lights.

The test operator answered only what was asked, using a predefined scenario. The five questions established a game prop, close inspection from all sides, a 5,000-triangle ceiling, a static head and BLEND plus GLB with materials. Neither chat received modeling or baking instructions in the prompt. The control chose its own ceiling of 300,000 triangles.

## Where the textures came from

The control used Blender Director, Hard Surface, Materials, Asset Optimization, Export Pipeline and QA Review. Its recorded actions include the Shure dimension drawing. We found no recorded use of 3D Modeling Workflow or downloads of a finished mesh or texture pack. This was an ordinary agent environment with specialist skills enabled.

Both agents used photo-based lettering. In the control GLB, the embedded front photo matched the input JPEG byte for byte. The local script generated the foam color, normal and brushed roughness maps. The first two matched the embedded files exactly. The roughness pixels matched the packed green channel. The front and rear castings alone account for 108,604 triangles, compared with 488 assigned to the graphics material.

## What the export checks show

The control GLB has 136 mesh objects. The Workflow GLB combines the static parts into one mesh. Its grille openings are geometry. A relief bake on a flat UV atlas adds fine surface detail. This test does not demonstrate a full spatial high-to-low bake. The last close-up toggles the normal map on the same Workflow model.

Both files were reimported into Blender and measured at approximately 188 mm tall. The Workflow delivery checks passed for budget, reference review, UVs and the specified relief bake. The control did not undergo the same independent review. No game engine was tested. The difference in triangle count alone does not establish visual quality or frame rate.

[Measurements and GLB hashes](metrics.json) · [Shure](https://pubs.shure.com/view/guide/Super-55/en-US.pdf) · [Thomann](https://www.thomann.de/be/shure_super_55_deluxe.htm) · [Sweetwater](https://media.sweetwater.com/images/items/1800/Super55-xlarge.jpg) · [NOTICE](../../NOTICE.md)
