# Locked delivery and executable acceptance

A report written by the model is not an acceptance result. Use [finalize_delivery.py](../scripts/finalize_delivery.py) for real requested deliverables, before claiming they passed. It runs the actual [critical gate](validation-and-export.md) and computes current export metadata. It checks consistency of evidence, not visual truth or reviewer authenticity. Never silently change brief budgets/requirements to achieve PASS.

## 1. Lock after brief, before actual output files exist

Write `.3d-delivery-contract.json` in the exact task workspace `WORK`, with all paths relative to it. Example (use the actual agreed scope, not these example budgets):

```json
{
  "schema": 2,
  "asset": "outputs/asset.glb",
  "expected_files": ["outputs/asset.glb", "outputs/master.blend"],
  "budget": {"max_tris": 1000, "max_bytes": 30000000, "max_materials": 1,
    "max_primitives": 1, "max_images": 3, "max_texture_size": 4096},
  "required": {"fidelity": true, "uv": true, "bake": true, "runtime": false},
  "fidelity_scope": {
    "review_profile": "local-evidence-v1",
    "coverage_extent": "target_views",
    "agreement": "User approved fixed front shot, not all-around fidelity",
    "views": [{
      "view": "front", "orientation": "front shot",
      "reference_evidence": "refs/front.png",
      "negative_space": {"status": "not_applicable", "reason": "closed rim has no visible through opening"},
      "required": [
        {"id": "front-outline", "region": "whole-view", "attribute": "silhouette",
          "expected": "complete projected contour, including visible recesses"},
        {"id": "front-rim", "region": "rim cross-section", "attribute": "shape",
          "evidence_mode": "crop", "reference_evidence": "refs/rim-crop.png",
          "expected": "rounded profile and characteristic rim thickness"}
      ]
    }],
    "opposed_pairs": [], "exclusions": []
  },
  "bake_scope": {"regions": [
    {"id": "rim", "scope": "surface_relief",
      "target_description": "small surface relief, not outline", "max_source_distance": null}
  ]},
  "evidence_root": "work",
  "evidence": {"ledger": "work/critical-checks.json", "packet": "work/delivery-packet.json",
    "review": "work/independent-review.json", "uv_audit": "work/uv-audit.json",
    "uv_checker": "work/checker.png", "uv_texture": "work/actual-texture-view.png",
    "uv_review": "work/uv-review.json", "bake_receipt": "work/bake-receipt.json",
    "bake_validation": "work/bake-validation.json",
    "runtime_report": null}
}
```

**Fidelity scope is fixed from the agreed viewing requirement, not the builder's checklist.** For required fidelity enumerate actual distinct full-view reference IDs and orientation, with full reference paths relative to `evidence_root` (copy authorized originals or split a composite into distinct source crops before lock). Each view requires at least one `silhouette` criterion with canonical region `whole-view`, and a separate `shape` criterion for a named characteristic local contour/profile; include all visible identity-defining regions and useful additional proportion/depth/opening/material/placement/marking/function criteria. Each `required` entry has unique ID, specific region, attribute and expected actual geometry/appearance; for local geometric criteria set `evidence_mode: "crop"` with an authorized pre-prepared unique local reference crop. A missing shape cannot be replaced by checking if a part exists. `all_visible_sides` requires explicitly enumerated opposing views (include both profiles where applicable), plus the other agreed visible directions: put their IDs in `opposed_pairs`. Use `target_views` for explicitly limited fixed-shot/partial tasks, with only relevant directions and optional pairs. Record excluded regions with `{region,reason,agreement}` only when genuinely agreed; absent reference coverage of any required side remains unverified, not an assumed match or new exclusion. No fixed count of views applies to all assets. Do not silently downgrade an all-around brief to a fixed shot. `fidelity_scope: null` only if fidelity was not required. The scope declaration cannot prove the user really approved it or that a photo contains the named side: obtain proper evidence/brief agreement and do not invent entries.

All cap keys must be present; use null for genuinely unagreed individual caps. Explicit true/false for all required checks: exact replicas normally require fidelity; textured deliveries require UV where meaningful; high-to-low route requires a bake receipt; runtime required only if agreed. Nonrequired is `NOT REQUESTED`, not PASS. List the real planned files up front. Use unique, relative paths inside WORK, including evidence; existing expected files cannot be retroactively locked. If re-exporting under an approved changed brief, use a fresh agreed contract/workspace; preserve the first result. Keep every reviewed packet immutable (e.g. `candidate-01.json`, `candidate-02.json`). The contract path `delivery-packet.json` is a delivery copy of the exact selected immutable packet; update that copy and corresponding report only after the new packet is reviewed, keep prior versions. Do not edit the packet contents.

```text
python scripts/finalize_delivery.py lock --root WORK --require-local-evidence
```

The immutable `.3d-delivery-lock.json` records exact contract bytes and a hashed fidelity-scope snapshot (including all referenced sources) before expected outputs exist. This is a task-level lock; the critical gate independently locks the detailed shape plan at blockout using that exact delivery lock. Run all three gate phases with `--delivery-lock WORK/.3d-delivery-lock.json` and the same evidence root. Legacy schema1/D12 contracts cannot be accepted by schema2; preserve historical reports and assess as NOT RUN/CANDIDATE if rechecked using newer tooling, never retrofit old evidence.

## 2. Current evidence and single finalization

- Fidelity: the final ledger, frozen candidate packet and independent report must refer to the current export and exact pre-locked coverage, full-view reference IDs, expected feature/category rows and source hashes. A dropped side or missing silhouette/characteristic shape is NOT RUN/CANDIDATE. Follow [the gate contract](validation-and-export.md). The finalizer runs `critical_gate.py --phase final` itself; it ignores an HTML/PDF/freeform PASS from the builder.
- UV: run [blender_mesh_audit.py](../scripts/blender_mesh_audit.py) against the actual exported file with its actual atlas width/height, then inspect representative **local** checker AND actual texture views at the agreed camera/framing. Save distinct evidence screenshots. Record `uv-review.json` with `artifact_sha256`, `checker_sha256`, `texture_sha256`, `status` (`PASS`/`FAIL`/`NOT RUN`), `observation` (specific local finding), `issues` (list of unresolved material discrepancies). Current FAIL or nonempty issues block acceptance. A measured distortion ratio is a diagnostic, not a universal visual threshold. Stale hashes, absent/incomplete stretch data (including discarded degenerate or missing UV triangles), or mismatched actual map dimensions give NOT RUN; nonfinite UV/world triangles fail. Negative orientation is not a universal defect. The program validates a bound human/agent judgment, not the photograph's correctness.
- Bake: if required, use genuine [high-to-low baking](uv-and-baking.md). For each locked bake region choose `surface_relief` (planar/UV-atlas source is legitimate; claims only mapped relief) or `spatial_shape_transfer` (actual corresponding high/low physical surfaces). A genuine operation receipt with `--region-id` and `--transfer-scope`, exact PNG and final material association is necessary, not sufficient. For spatial, lock positive `max_source_distance` in Blender world units; for surface use null. Use Blender background `blender -b --factory-startup --disable-autoexec --python scripts/bake_validation.py -- --root WORK --output work/bake-validation.json --review work/bake-review.json`. Fresh GLB import establishes used normal-map faces and UV; spatial checks receiver's world+UV triangle-corner multiset against final triangles plus sampled proximity to actual named high, surface checks sampled receiver UV coverage on final normal-linked triangles. Unsupported/missing evidence NOT RUN; known mismatch FAIL. Review JSON is bound to `artifact_sha256`, `contract_sha256`, `receipt_manifest_sha256` and each region id/scope/status/observation/issues, with `high_view`, `normal_off`, `normal_on` each `{path,sha256}`; matched views, current actual GLB normal off/on, independent visual transfer judgment. The validation report binds review path/hash. For multiple regions use receipt manifest schema2 receipts list. Never claim geometry correspondence from same PNG or triangle count; old receipts do not satisfy new scopes. If bake is not required, `bake_scope: {"regions":[]}` and no PASS claim.
- Runtime: the portable script cannot authenticate target-engine execution. Report any actual runtime test separately with target/version/settings/results; if explicitly required, report remains CANDIDATE until a target-specific acceptance adapter or independent verification is available. Non-GLB geometry budgets are also deliberately NOT RUN; do not claim portable metadata validated every 3D format.

```text
python scripts/finalize_delivery.py finalize --root WORK
python scripts/finalize_delivery.py verify --root WORK
```

The script writes reserved `.3d-delivery-report.json` and `.3d-delivery-report.md` from input bytes/hashes, actual GLB metadata and current gates; does not modify models, source evidence or an old manual report. It refuses to overwrite unrelated files at reserved paths. The verified report must be current for the exact artifact. Missing lock, missing evidence, actual FAIL or required NOT RUN leave a CANDIDATE; only the fully checked, required scopes may yield ACCEPTED (exit 0). GLB texture sizes are parsed from embedded PNG/JPEG headers; unknown/external types cannot satisfy a texture-size cap without an independent adapter. Read the actual reason, do not convert the candidate to PASS by editing a report. A candidate may still be delivered honestly with limitations; do not loop solely to force acceptance. Link the canonical report in the final reply rather than substituting a hand-written PASS. No script makes the agent impossible to bypass: the standard install remains portable and this report is the acceptance authority, not the text of the final response.

## 3. Optional actual Codex Stop guard (local, opt-in)

[Official Codex hook docs](https://learn.chatgpt.com/docs/hooks): a non-managed hook runs only after user review/trust and may request a continuation. A portable skill cannot install or trust it automatically. For a chosen project, make an explicit `.3d-delivery-stop-guard` marker in the **exact working directory**. In the supported project hook configuration, add a Stop command pointing to the installed [stop_guard.py](../scripts/stop_guard.py), e.g. adapt the command paths for your own Python and installed skill; do not blindly copy placeholders. Review/trust through Codex `/hooks`. No global configuration changes are required or supplied by the skill.

```json
{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"python PATH_TO_SKILL/scripts/stop_guard.py"}]}]}}
```

The guard reads Stop input from stdin, checks exact `cwd` marker, declared expected files and current canonical report. Unrelated projects/clarification/pre-output turn: no-op. Missing/stale report after output: request one continuation, no new modeling; if `stop_hook_active` is already true, only warn, never loop. A current CANDIDATE report is honest and not a reason to burn tokens forcing PASS. Hook activation/trust in the app must be verified separately; the portable script alone is not enforcement of Codex or of all clients.


## 6.3 profile for new fidelity contracts

Use the new prelock command `python scripts/finalize_delivery.py lock --root WORKSPACE --contract PATH --require-local-evidence` before production. Existing schema 2 historical locks remain readable under their original contract; new faithful jobs must use `fidelity_scope.review_profile: "local-evidence-v1"`. Each view declares `negative_space: {"status":"required"|"not_applicable","reason":"specific feature or reason"}`. Every local geometric criterion (`shape`, `opening`, `depth`, `proportion`, `placement`) must set `evidence_mode: "crop"`, unique actual `reference_evidence` crop and concrete expected feature; an `opening` is obligatory when meaningful negative space is declared required. Make one matching blockout row per crop (new ID, same view/region/attribute/expected/reference), then final rows with unique actual model/comparison crop files, preserving whole-view evidence separately.

Only when a quantitative contour metric is agreed, add a locked criterion `contour: {"frame":{"width_px":1024,"height_px":768},"tolerance_px":2,"reference_xy":[[100,200],[300,200]],"closed":false}` (illustrative values, not defaults). The final ledger row adds `contour_plan: "local-trace.json"` relative to QA root. That file uses contour_screen schema 1 with the exact locked frame, one check (`id`, `region`, `view_id`, `kind: "paired_polylines"`, `closed`, `reference_xy`, `candidate_xy`, `tolerance_px`) and top-level `reference_sha256`, `model_sha256` for the actual paired reference/model evidence, and `artifact_sha256` for the current exported asset. Trace separately at matched target framing. The gate recomputes the original contour diagnostic during prepare/final and embeds result plus trace hash in the packet. Missing/incomplete tracing is NOT RUN, a measured excess is FAIL even against reviewer PASS. Estimates never count as measurements. Qualitative scope needs no numerical trace, no invented threshold or 1024p claim from a smaller render.

A repaired export requires a new packet and current full-asset review binding. Reuse an independent reviewer for one focused correction review if justified, but sweep every required whole view and freshly affirm every required criterion on new evidence. If further work is not justified, deliver a candidate instead of repeated favorable-verdict attempts.
