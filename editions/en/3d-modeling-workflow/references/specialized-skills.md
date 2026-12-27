## Orchestrating specialist skills

This skill manages the full process and selects specialist skills according to object type and stage. Check the skills actually available in the environment and their exact names; read only the instructions needed now and use them at their appropriate stage. Do not merely advise the user to invoke a skill instead of performing the stage. Do not load all skills at once.

| Stage | Skill | When and why |
|---|---|---|
| Planning, references, production workflow | `$blender-director` | For complex Blender tasks: coordinate the pipeline, source files, criteria and agreed results. For a new detailed model, request at least 10 useful references and supplement them with research; exceptions for ready-made assets, targeted changes, urgent work and lack of access are described in the main skill. |
| Parametric geometry | `$sculta` | First consider for new mechanical/hard-surface parts: dimensions, Boolean shapes, profiles, fillets and complex joints. Do not use when organic modeling or retopology calls for another technique. |
| Hard-surface modeling | `$hard-surface` | For solid objects, machinery, architectural and industrial elements: form, bevels, Booleans, panels, and clean models. Use maps for microrelief unless physical volume is needed. |
| Vehicles | `$vehicle-artist` | Only for vehicles: proportions, panels, separate components and LODs. Do not impose vehicle constraints on other objects. |
| Topology and optimization | `$asset-optimization` | Check meshes, density, materials, names and budget. Apply local optimizations, check silhouette/deformation; do not start with global Decimate. |
| UV unwrapping | `$uv-workflow` | Create suitable UVs, seams, texel density and packing; lightmaps/UDIM only when needed. |
| Textures and materials | `$materials` | Create and connect physically meaningful PBR/stylized materials, procedural shaders and bakes; use suitable available map generation or original sources as needed. Check actual saved maps and final appearance. |
| QA | `$qa-review` | Regardless of modeling method, perform visual and numerical checks before delivery; correct substantial defects identified. |
| Export | `$export-pipeline` | When export is needed: agreed format, transforms, pivot, UVs, normals, materials, animation, collision; verify the actual export and reimport when necessary. |

For a task with multiple stages: research → blockout/form → geometry/retopology → UVs → materials, texture generation and baking → final optimization → QA → export and target-environment verification. Review between stages as well as at the end.

If a required specialist skill is absent, choose an appropriate available tool and briefly note the absence; do not invent successful invocation or automatically install components without permission. The existence of SKILL.md does not prove that an external MCP/CLI works: check actual availability when using it. Do not duplicate specialist instructions in this skill.