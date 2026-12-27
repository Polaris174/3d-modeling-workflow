# Example prompts

**English** · [Русский](examples.ru.md) · [Project](README.md)

Illustrative requests and expected behavior, not recorded test results. Select `$3d-modeling-workflow` in Codex or invoke the skill using the supported method in your agent.

| Purpose | Example request | Expected behavior |
|---|---|---|
| Video editing | Create a realistic vintage microphone for a close-up. I need BLEND and GLB. | Clarify framing and target, research references, create geometry and PBR materials, verify the agreed export. |
| Game asset | Create a wooden game crate, FBX with collision and PBR. | Clarify engine, dimensions, budget and collision; create meaningful topology and maps. |
| 3D printing | Make a decorative headphone stand for FDM printing in 3MF. | Clarify physical dimensions, material and printer limits; check manifold geometry, wall thickness and slicing where possible. |
| Retopology | Optimize this BLEND steering wheel without changing its shape or materials. | Measure the baseline; target excess geometry and compare appearance, topology and attributes. |
| Missing modeling tool | Create a 3D chair in this chat. | If no 3D tool is available, state the limitation and provide a useful brief instead of claiming a model file. |

Attach useful references if you have them. Ten informative views are the released skill's starting guideline for new detailed models, not a guarantee of reference coverage. The agent should clarify unresolved requirements.
