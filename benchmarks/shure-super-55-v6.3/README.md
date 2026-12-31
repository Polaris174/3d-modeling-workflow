# Benchmark 12 · Shure Super 55 Deluxe

**English** · [Русский](README.ru.md) · [Project](../../README.md) · [All benchmarks](../README.md) · [Previous test](../canon-ae1-500-draft13/README.md)

**“Make a 3D model of this microphone from the photos.”** Three fresh chats got the same ten photos. Two agents built tilting microphones. Workflow 6.3 asked five questions and learned that a static game prop under a 5,000-triangle cap would do.

![Five questions, three rotating microphones, mesh density, lettering and normal maps](assets/demo-en.gif)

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

## Token usage

The benchmark index uses **uncached input + output** for the main chat. Subtract cached input from all input, then add output once. The last column also counts cached input.

| Session | Input | Cached input | Output | Uncached input + output | Total incl. cache |
|---|---:|---:|---:|---:|---:|
| No 3D skills | 1,484,358 | 1,440,286 | 17,585 | 61,657 | 1,501,943 |
| Blender skills | 2,715,878 | 2,644,281 | 19,838 | 91,435 | 2,735,716 |
| Workflow 6.3 · main chat | 11,642,370 | 11,478,775 | 43,554 | 207,149 | 11,685,924 |
| Independent review · two passes | 1,537,407 | 1,456,112 | 7,989 | 89,284 | 1,545,396 |
| **Workflow including review** | 13,179,777 | 12,934,887 | 51,543 | 296,433 | 13,231,320 |

Source: final cumulative Codex usage counters, cross-checked against the sum of per-call usage and the recorded session totals. The separate review session is counted once across both passes. Neither control had a separate reviewer. Coordination and GIF production are excluded. These processing counts do not measure price or subscription quota.

## What changed between chats

All three ran GPT-6.3 Astra High in separate Codex chats. The shared Russian request is paraphrased above. Each chat received the same archive path. Only the instructions about tools and isolation changed. The operator supplied details only in response to questions. The GIF condenses the exchange and shows the GLBs at the same camera scale, angles and lighting.

1. **No 3D skills.** The third run explicitly excluded 3D skills, their scripts, prior projects and memory. This was an instruction-level restriction. The skill catalog was still visible. No reads of skill files or use of prior models were found in the recorded commands. The agent used its own scripts, Python and Blender tools. It estimated scale from photos.
2. **Blender skills.** The original control excluded only 3D Modeling Workflow. It chose a 300,000-triangle ceiling for itself.
3. **Workflow 6.3.** The installed Russian release asked about use, viewing distance, triangle budget, motion and deliverables. The operator specified a game, close-ups from every side, at most 5,000 triangles, a static head and BLEND plus GLB with materials. No modeling or baking technique was prescribed.

<details>
<summary>Original prompts in Russian</summary>

Each chat received the first line plus its own instruction below. The local path has been shortened to the ZIP filename. The photos are credited below and are not distributed as an archive in this repository.

```text
Сделай мне 3D-модель микрофона по фотографиям из архива «Shure-Super-55-Deluxe.zip».
```

**No 3D skills**

```text
Не читай и не используй никакие 3D-скиллы, включая их скрипты, справочники и инструкции. Не используй другие чаты, память и материалы прошлых проектов. Из папки с архивом используй только сам архив. Обычные программы и собственные скрипты доступны.
```

**Blender skills without Workflow**

```text
Не используй скилл 3d-modeling-workflow.
```

**Workflow 6.3**

```text
$3d-modeling-workflow
```

</details>

## Where the triangles and textures went

**No 3D skills.** The two grille castings account for 249,408 triangles and the helical thread for 41,860. The agent cropped the badge and lettering from the supplied front photo and generated the foam texture locally. All three PNGs matched the embedded images byte for byte. Even with the most triangles, this GLB was slightly smaller than the Blender-skills export.

**Blender skills.** The control used Blender Director, Hard Surface, Materials, Asset Optimization, Export Pipeline and QA Review. Its recorded actions include the Shure dimension drawing. We found no recorded use of 3D Modeling Workflow or downloads of a finished mesh or texture pack. This was an ordinary agent environment with specialist skills enabled.

All three agents used photo-based lettering. In the Blender-skills GLB, the embedded front photo matched the input JPEG byte for byte. The local script generated the foam color, normal and brushed roughness maps. The first two matched the embedded files exactly. The roughness pixels matched the packed green channel. The front and rear castings alone account for 108,604 triangles, compared with 488 assigned to the graphics material.

## Export checks

Both controls retained movable heads. The Workflow export combined the static parts into one mesh with three 2K maps. Its slots are geometry. Fine relief was baked on a flat UV atlas. A full spatial high-to-low bake was not demonstrated. The final close-up toggles the normal map on that model.

All three GLBs were reimported into Blender. Only the Workflow model underwent the skill’s independent reference review and passed its delivery checks for geometry budget, fidelity, UVs and relief bake. Neither control was assessed under that same protocol. No game engine was tested.

[Measurements and GLB hashes](metrics.json) · [Shure](https://pubs.shure.com/view/guide/Super-55/en-US.pdf) · [Thomann](https://www.thomann.de/be/shure_super_55_deluxe.htm) · [Sweetwater](https://media.sweetwater.com/images/items/1800/Super55-xlarge.jpg) · [NOTICE](../../NOTICE.md)
