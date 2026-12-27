---
name: 3d-modeling-workflow
description: Research, create, adapt, texture, optimize, and export 3D assets for games, video editing, VFX, visualization, animation, 3D printing, props and mechanical assemblies; prioritize reference accuracy, meaningful topology, PBR materials, and verified deliverables. Use to plan and execute a new asset or improve an existing one.
compatibility: Any agent that supports Agent Skills; practical modeling requires authorized access to a suitable 3D application, CLI or modeling tools. Web research and specialist skills are optional capabilities; use alternatives or state limitations.
metadata:
  version: "6.2"
---

# 3D Modeling Workflow

One universal production skill. Works independently, using additional capabilities only as needed. It is not tied to any particular computer, AI model, game, project, subscription, or MCP server.

## Getting started

1. If the answers are not already known, ask the user: **What is the 3D model for, where will it be imported, and what export format is required?** Clarify the essential parameters: scale, style, on-screen visibility, deadline, animation, textures, and source-file requirements. Use the specified format; if the user does not know which format to use, recommend one compatible with their target application. Do not repeat questions already answered.
2. For a new detailed model, request **at least 10 useful references from different angles**. Do not count duplicates. Choose front, side, rear, top, three-quarter views, and close-ups of the shape, materials, and significant details suited to the object. If photographs are scarce, help find them yourself. Minor edits or suitable existing assets do not require ten references. In urgent mode, agree on a reduced set if ten are unavailable.
3. Research the object and comparable examples using available sources: construction, materials, proportions, dimensions, and other distinguishing features. Prefer reliable photographs and documentation; do not confuse different versions. Keep sources and mark assumptions. If web access is unavailable, work with the available materials and explicitly report what was not verified. Do not invent missing facts.
4. Choose a workflow: an existing legally usable asset/donor, creation from scratch, partial modification, retopology, or review. Resolve only material uncertainties; agree on complex design before generating. For briefing, research, and the fast editing/VFX route, see [research-and-brief.md](references/research-and-brief.md).

## Production

1. **References → blockout.** Establish scale, proportions, and approved shape; compare against multiple views. Perform intermediate QA. Establish the primary forms first, then medium-scale details.
2. **Detail allocation.** Use geometry for silhouette, real volume, functional openings, joints, and moving parts. Use textures for microrelief, knurling, minor seams, wear, and material properties. Do not proliferate meshes and arbitrary primitives merely to add detail.
3. **Mesh.** Preserve agreed silhouette, shape, openings, thickness, normals, and functional surfaces. Use deliberate retopology rather than blindly applying global Decimate. Avoid unnecessary edges on rigid areas; retain distributed topology where deformation occurs. For complex surfaces verify triangulation and deviations; for assemblies check actual clearances and axes. See [geometry-and-topology.md](references/geometry-and-topology.md).
4. **UV → textures and materials.** Creating maps that are actually used is a full production stage. From materials and references, generate, bake, or select a coherent set of PBR maps: Base Color, Normal/Height, Roughness, AO, Metallic, and where needed Alpha, Emissive, or Displacement. Do not add each map just for completeness. Normal simulates microrelief, Roughness controls highlights, AO represents shading; none replaces volume that changes the silhouette. Check UVs, settings, connections, seams, and appearance under different lighting. See [materials-and-textures.md](references/materials-and-textures.md).
5. **Adapt to purpose.** Editing/VFX: on-screen quality and time; games: target engine, performance, LOD/animation and collision when needed; printing: real dimensions, watertightness, minimum wall thickness, tolerances and slicer checks; rendering: material, on-screen appearance and image quality. For printing, normal/AO maps do not replace physical relief. See target-specific criteria in [validation-and-export.md](references/validation-and-export.md). Do not impose mechanical or game requirements where irrelevant.
6. **QA → export.** Compare form, wireframe, materials, dimensions, and functionality against references. Check the actual final export, not just the source. When possible, reimport and test in the target environment. Do not present static checks as runtime testing. Preserve source files, agreed changes, and rollback options; do not overwrite unrelated resources. See [validation-and-export.md](references/validation-and-export.md).

## Using tools

Check which tools and specialist skills are actually available in the current environment. Use the relevant ones by stage instead of loading everything at once. Blender/Python, CLI, MCP, procedural tools, and texture generators are alternative approaches depending on availability and requirements. For parametric mechanical geometry, consider Sculta first. For Blender, use relevant available specialist skills: Blender Director, Hard Surface, Vehicle Artist, Asset Optimization, UV Workflow, Materials, QA Review, and Export Pipeline. Full routing: [specialized-skills.md](references/specialized-skills.md).

If any optional skill is missing, use available tools; do not treat them as required dependencies or install them automatically. Without actual access to a modeling or export tool, do not claim a file was created. Instead, where possible, produce a precise brief, instructions, and agreed materials, clearly stating the missing capability.

## Deliverables

Deliver the model in the agreed format, required textures, editable source if requested, and a concise QA summary. Distinguish candidate output, static checks, visual approval, and actual testing in the target application; state limitations. Do not treat reduced polycount as success if shape, fit, materials, or intended use are compromised.

Read detailed references only for the current stage, not all at once.