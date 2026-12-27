## 6. Animation, deformation and game physics (where applicable)

- Design the visual mesh together with rig/skin, collision and the physical framework. Deformable surfaces need sufficiently distributed edges in bending/crumpling regions; the physical framework does not need a node for every visual vertex.
- Verify bones, pivots, actual rotation/translation axes, sign, range of motion and mesh binding membership. Keep parts with their own animations or breakability separate.
- Compare visual vertices and physical nodes in the same coordinate system. Do not change mass, stiffness, force, strength or travel limits for a visual task without separate justification and agreement.
- For game assets, check the actual export, selected configuration, deformation groups, pivot/prop bindings, materials and actual engine transforms. Select physical structure and formats for the project; do not transfer one engine's rules to another.
- For defects, identify the root cause: mesh, incorrect grouping/weights, nodes, transforms or collision. Change one factor at a time and compare against an unchanged baseline.
- Distinguish static checks, motion calculations and actual runtime testing. A controlled test uses the same version, starting conditions, settings and control mode. In nondestructive testing, any new damage invalidates the attempt; retain data, establish the cause and retry from a clean state. Keep destructive tests separate.

## Criteria by purpose

- Games and AR/VR: clarify target engine, platform, on-screen size, geometry/texture budget, LOD, collision and format requirements. Verify performance and import in the actual environment; do not promise a universal polygon budget.
- Editing, VFX, motion design, advertising and visualization: prioritize visual quality at required shot scales and angles, materials and lighting, correct shadows/transparency, and pivot for animation. If the model rotates, check previously hidden sides. Choose a format based on the actual importer.
- 3D printing: ask for dimensions in explicit units, process/material, printer/slicer settings and tolerances (if unknown, do not guess critical values). Check watertightness and normals, absence of self-intersections, minimum wall thickness, suitable gaps, orientation and overhangs/supports; check the file in a slicer when possible. Ordinary single-color printing does not use PBR maps; tactile relief must be real geometry. Do not claim physical strength or a successful print without corresponding tests.
- Educational/stylized models: prioritize the requested style, readable forms and editability; do not impose realistic PBR or physics production where unnecessary.

## 7. Export, integration and QA

- Select a format for the project and verify units, axes, world transforms, pivot/origin, object names, materials, UVs, normals, mesh IDs, groups, animation and collision. Preserve active resource names; verify uniqueness in the target engine's namespace.
- Check the actual exported file and selected configuration/resource, not just the presence of a mesh in the Blender source. When necessary, reimport in a clean scene or open in the target engine; verify the texture package from a new directory rather than the original machine/scene.
- Account for format limitations: OBJ carries static geometry, typically requires MTL and separate maps, and does not preserve rigs; STL does not reliably store physical units or PBR, so verify import scale; GLB/glTF supports PBR and animation within the specification, but actual support depends on the importer; for FBX, DAE, USD and others, verify actual tool settings. Package dependencies or use portable relative paths. Do not promise to preserve unsupported features.
- Do not install an unapproved candidate over a working result. For integration, use staging, a list of changed resources, verified backup, narrow replacement and version/hash checks where warranted. Do not overwrite source or unaffected files.
- Compare before/after using matching cameras: silhouette, wireframe (with final triangulation), material view and assembly fit. Keep review cameras and lights in a separate review scene when the user's working scene must remain unchanged.
- Use real measurements as evidence (e.g. dimensions, triangle counts, surface deviations, clearances, angles, UV/materials, degenerate faces). For substantial work, obtain an independent review against original source and references, not only the modeler's self-report.
- Check all affected variants; do not transfer validation results from old to new versions. Claim runtime PASS only after actual testing. Explicitly state when no test occurred or the data are insufficient. Do not weaken requirements to achieve PASS.

## 8. Concise summary and handoff

- List changed files/meshes, preserved design, before/after measurements, verification results and visual evidence. For each substantial check, state criterion, observation/measurement, and PASS, FAIL, NOT RUN or N/A status. Identify sources of dimensions/references, maps baked/generated by you and reused materials; do not hide assumptions.
- Distinguish draft candidate, static acceptance, visual approval, verified integration and runtime testing. Report limitations/open questions as well as successes.
- For long projects, keep a compact handoff: goal, accepted and rejected decisions, version, sources, changed resources, QA results and next unresolved step. Turn recurring errors into preventive rules; keep precise values of one iteration in history rather than treating them as general standards.
- Conserve context: read only required sections and files, measure geometry with short Python/bpy scripts, output summaries and a few representative lines instead of an entire DAE/log.

## Final checklist (apply only relevant items)

- [ ] For a new detailed model, at least 10 useful references were requested, the object and materials researched, missing views located or the reduced set/assumptions agreed. The same request is unnecessary for a ready-made asset or targeted edit. Blockout checked if new form was created.
- [ ] Model purpose, target format(s), required properties and usage conditions were agreed; final file was checked in the required format.
- [ ] Shape, scale, functionality and approved details were preserved.
- [ ] Geometry matches references; mounting axes, clearances, neighboring parts and variants were checked.
- [ ] Topology is sensible for rigid and deformable areas; triangles and surface were checked after export.
- [ ] Deliberate choices were made about geometry versus texture detail; an actual PBR set was created and connected where included in scope.
- [ ] Normals, UVs, materials, bake, seams and dependencies are correct.
- [ ] Moving/removable parts, pivots, animation and physics bindings are not broken.
- [ ] Source assets and user edits were preserved; rollback is possible.
- [ ] Visual, static and runtime statuses were confirmed separately or explicitly marked unverified.

Further reading where needed: the official Blender manual (https://docs.blender.org/manual/) and documentation for the chosen engine/tool. Check engine-specific rules against the version actually used and the model's intended purpose.