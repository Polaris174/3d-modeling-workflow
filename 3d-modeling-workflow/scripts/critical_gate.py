"""Validate locked per-feature evidence/coverage and verdict consistency, not visual truth.
Usage: python critical_gate.py critical-checks.json --phase blockout --delivery-lock .3d-delivery-lock.json
Prepare: --phase prepare --asset EXPORT --views views.json --packet NEW_PACKET.json
Final: --phase final --asset EXPORT --packet SAME_PACKET.json --review independent-review.json
Evidence paths are relative to the ledger folder or --root (QA workspace).
"""
import argparse
import hashlib
import json
import math
import re
from functools import lru_cache
from pathlib import Path


FIELDS = ("id", "phase", "part", "reference", "region", "attribute", "criterion",
          "tolerance", "view", "expected", "reference_evidence")
ATTRIBUTES = {"silhouette", "shape", "proportion", "placement", "depth", "opening", "material", "marking", "function"}
WAIVER_FIELDS = ("id", "region", "attribute", "limit", "reason")
STATUSES = {"PASS", "FAIL", "NOT RUN"}
FINDINGS = {"MATCH": "PASS", "MISMATCH": "FAIL", "UNVERIFIED": "NOT RUN"}


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def file_path(root, value):
    if not nonempty(value):
        return None
    path = Path(value)
    if path.is_absolute():
        return None
    path = (root / path).resolve()
    return path if path.is_relative_to(root) and path.is_file() and path.stat().st_size else None


@lru_cache(maxsize=256)
def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def pair_errors(row, root, label):
    reference = file_path(root, row.get("reference_evidence"))
    model = file_path(root, row.get("model_evidence"))
    if reference is None or model is None:
        return [f"{label}: separate reference/model evidence missing or outside root"]
    if reference == model or digest(reference) == digest(model):
        return [f"{label}: reference and model evidence must be different files/content"]
    return []


def waiver_errors(ledger):
    waivers = ledger.get("allowed_deviations", [])
    if not isinstance(waivers, list):
        return ["allowed_deviations must be a list"]
    errors, ids = [], set()
    for i, row in enumerate(waivers, 1):
        if not isinstance(row, dict) or any(not nonempty(row.get(k)) for k in WAIVER_FIELDS):
            errors.append(f"waiver {i}: incomplete predefined deviation")
            continue
        if row["id"] in ids or row["attribute"] not in ATTRIBUTES:
            errors.append(f"waiver {i}: duplicate ID or invalid attribute")
        ids.add(row["id"])
    return errors



# The delivery brief, not the builder's checklist, determines fidelity coverage.
# It is locked before creating the output; hashes cannot verify user agreement
# or classify the real photographed object, so the recorded scope is still a
# human/procedural obligation.
DELIVERY_GENERATOR = '3d-modeling-workflow/finalize-delivery-v2'
SCOPE_EXTENTS = {'all_visible_sides', 'target_views'}
SCOPE_REQUIRED = ('id', 'region', 'attribute', 'expected')
LOCAL_PROFILE = 'local-evidence-v1'
LOCAL_GEOMETRY = {'shape', 'opening', 'depth', 'proportion', 'placement'}


def observation_error(row, seen):
    # Reject exact boilerplate/copying only; semantic judgment still belongs
    # to the person or independent reviewer who examined the paired evidence.
    def key(value):
        return re.sub(r'[^\w]+', ' ', str(value).casefold()).strip()
    generic = {'pass','match','matches','ok','good','correct','looks good',
               'matches reference','matches the reference','same as reference',
               'совпадает','соответствует','норма','верно','хорошо','ок',
               'совпадает с референсом','соответствует референсу'}
    expected=key(row.get('expected',''))
    observed=key(row.get('observed',''))
    comparison=key(row.get('observation',''))
    if (not observed or not comparison or observed in generic or comparison in generic
            or observed == expected or comparison in (expected, observed) or comparison in seen):
        return 'local geometry needs distinct, concrete observed feature/comparison (not echoed expectation or boilerplate)'
    seen.add(comparison)
    return None


def locked_contour(value):
    from contour_screen import segments, in_frame
    if not isinstance(value,dict) or set(value) != {'frame','tolerance_px','reference_xy','closed'}:
        raise ValueError('quantitative contour needs frame, tolerance_px, reference_xy and closed')
    frame=value['frame']
    if (not isinstance(frame,dict) or set(frame)!={'width_px','height_px'} or
            any(type(n) is not int or n <= 0 for n in frame.values())):
        raise ValueError('quantitative contour requires positive integer frame dimensions')
    t=value['tolerance_px']
    if type(t) not in (int,float) or not math.isfinite(t) or t<=0 or type(value['closed']) is not bool:
        raise ValueError('quantitative contour requires positive finite tolerance and boolean closed')
    verts,_=segments(value['reference_xy'],value['closed'])
    if not in_frame(verts,frame['width_px'],frame['height_px']):
        raise ValueError('locked reference contour outside declared target frame')
    return value


def scope_snapshot(scope, root):
    """Validate a pre-agreed scope and bind all full-view/criterion references."""
    if not isinstance(scope, dict) or scope.get('coverage_extent') not in SCOPE_EXTENTS or not nonempty(scope.get('agreement')):
        raise ValueError('fidelity scope requires agreed coverage extent/source')
    views = scope.get('views')
    if not isinstance(views, list) or not views:
        raise ValueError('fidelity scope requires explicitly enumerated full views')
    profile=scope.get('review_profile')
    if 'review_profile' in scope and profile!=LOCAL_PROFILE:
        raise ValueError('unknown fidelity review profile')
    local=profile==LOCAL_PROFILE
    view_ids, orientation_ids, source_hashes, requirement_ids = set(), set(), set(), set()
    crop_refs=set()
    frozen = []
    for row in views:
        if not isinstance(row, dict) or any(not nonempty(row.get(k)) for k in ('view','orientation','reference_evidence')):
            raise ValueError('fidelity scope view missing ID, orientation or reference file')
        view, orientation = row['view'], row['orientation'].strip().casefold()
        if view in view_ids or orientation in orientation_ids:
            raise ValueError('fidelity scope view IDs/orientations must be unique')
        view_ids.add(view)
        orientation_ids.add(orientation)
        ref = file_path(root, row['reference_evidence'])
        if ref is None:
            raise ValueError(f'{view}: missing scoped reference file or outside evidence root')
        ref_sha = digest(ref)
        if ref_sha in source_hashes:
            raise ValueError(f'{view}: scoped full-view reference bytes reused across views; split a composite into distinct source crops first')
        source_hashes.add(ref_sha)
        requirements = row.get('required')
        if not isinstance(requirements, list) or not requirements:
            raise ValueError(f'{view}: scope requires explicit criteria')
        locked = []
        seen_features = set()
        for req in requirements:
            if not isinstance(req, dict) or any(not nonempty(req.get(k)) for k in SCOPE_REQUIRED):
                raise ValueError(f'{view}: scope criterion missing ID, region, attribute or expected feature')
            ident, region, attr = req['id'], req['region'], req['attribute']
            if ident in requirement_ids or attr not in ATTRIBUTES or (region, attr) in seen_features:
                raise ValueError(f'{view}: duplicate scope criterion or invalid attribute')
            requirement_ids.add(ident)
            seen_features.add((region,attr))
            rpath = req.get('reference_evidence', row['reference_evidence'])
            reference = file_path(root, rpath)
            if reference is None:
                raise ValueError(f'{view}/{ident}: missing scoped criterion reference')
            rsha = digest(reference)
            if attr == 'silhouette' and (region != 'whole-view' or rsha != ref_sha or rpath != row['reference_evidence']):
                raise ValueError(f'{view}/{ident}: silhouette requires whole-view region and exact full-view source')
            result={**{k:req[k] for k in SCOPE_REQUIRED},
                    'reference_evidence':rpath,'reference_sha256':rsha}
            if local and attr in LOCAL_GEOMETRY:
                if region=='whole-view' or req.get('evidence_mode')!='crop' or rsha in crop_refs:
                    raise ValueError(f'{view}/{ident}: local geometry requires explicit unique reference crop')
                crop_refs.add(rsha)
                result['evidence_mode']='crop'
            elif local and 'evidence_mode' in req:
                raise ValueError(f'{view}/{ident}: crop profile only applies to characteristic local geometry')
            if local and 'contour' in req:
                if attr!='silhouette' and result.get('evidence_mode')!='crop':
                    raise ValueError(f'{view}/{ident}: quantitative contour requires geometric criterion')
                result['contour']=locked_contour(req['contour'])
            locked.append(result)
        if not any(r['attribute']=='silhouette' and r['region']=='whole-view' for r in locked):
            raise ValueError(f'{view}: missing whole-view silhouette criterion')
        if not any(r['attribute']=='shape' and r['region']!='whole-view' for r in locked):
            raise ValueError(f'{view}: missing distinct characteristic shape criterion')
        item={'view':view,'orientation':row['orientation'],
              'reference_evidence':row['reference_evidence'],'reference_sha256':ref_sha,
              'required':sorted(locked,key=lambda r:r['id'])}
        if local:
            space=row.get('negative_space')
            if (not isinstance(space,dict) or set(space)!={'status','reason'} or
                    space.get('status') not in ('required','not_applicable') or not nonempty(space.get('reason'))):
                raise ValueError(f'{view}: explicitly classify visible meaningful negative spaces and give specific reason')
            opening=any(r['attribute']=='opening' and r.get('evidence_mode')=='crop' for r in locked)
            if (space['status']=='required')!=opening:
                raise ValueError(f'{view}: negative-space decision must match actual scoped opening criteria')
            item['negative_space']=space
        frozen.append(item)
    if local and crop_refs & source_hashes:
        raise ValueError('local geometry crop references cannot duplicate any whole-view reference')
    pairs = scope.get('opposed_pairs')
    if not isinstance(pairs, list):
        raise ValueError('fidelity scope must explicitly declare opposed_pairs (possibly [] for target views)')
    if scope['coverage_extent']=='all_visible_sides' and not pairs:
        raise ValueError('all-visible-sides fidelity requires explicitly named opposing views')
    frozen_pairs = set()
    for pair in pairs:
        if not isinstance(pair, list) or len(pair)!=2 or not all(nonempty(v) for v in pair) or pair[0]==pair[1] or not set(pair)<=view_ids:
            raise ValueError('opposed pair must name two distinct scoped view IDs')
        ordered = tuple(sorted(pair))
        if ordered in frozen_pairs:
            raise ValueError('duplicate scoped opposed pair')
        frozen_pairs.add(ordered)
    exclusions = scope.get('exclusions')
    if not isinstance(exclusions,list):
        raise ValueError('fidelity scope must explicitly record exclusions (possibly [])')
    frozen_exclusions, seen_regions = [], set()
    for item in exclusions:
        if not isinstance(item,dict) or any(not nonempty(item.get(k)) for k in ('region','reason','agreement')):
            raise ValueError('fidelity scope exclusion requires specific region/reason/user agreement')
        if item['region'] in seen_regions:
            raise ValueError('duplicate fidelity scope exclusion')
        seen_regions.add(item['region'])
        frozen_exclusions.append({k:item[k] for k in ('region','reason','agreement')})
    result={'coverage_extent':scope['coverage_extent'],'agreement':scope['agreement'],
            'views':sorted(frozen,key=lambda r:r['view']),
            'opposed_pairs':[list(p) for p in sorted(frozen_pairs)],
            'exclusions':sorted(frozen_exclusions,key=lambda r:r['region'])}
    if local: result['review_profile']=profile
    return result


def scope_from_delivery_lock(path, qa_root):
    if path is None or not path.is_file():
        raise ValueError('current schema2 delivery lock with fidelity scope required')
    delivery_root = path.resolve().parent
    if path.resolve() != delivery_root / '.3d-delivery-lock.json':
        raise ValueError('use original .3d-delivery-lock.json')
    lock = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(lock,dict) or lock.get('generator') != DELIVERY_GENERATOR:
        raise ValueError('legacy or malformed delivery lock lacks current fidelity scope')
    cpath = file_path(delivery_root, lock.get('contract_path'))
    if cpath is None or digest(cpath) != lock.get('contract_sha256'):
        raise ValueError('delivery contract missing or changed after lock')
    contract = json.loads(cpath.read_text(encoding='utf-8-sig'))
    if not isinstance(contract,dict) or contract.get('schema') != 2 or contract != lock.get('contract') or contract.get('required',{}).get('fidelity') is not True:
        raise ValueError('locked delivery contract lacks required fidelity scope')
    qpath = contract.get('evidence_root','.')
    if not nonempty(qpath) or Path(qpath).is_absolute():
        raise ValueError('invalid locked evidence root')
    expected_root = (delivery_root / qpath).resolve()
    if not expected_root.is_relative_to(delivery_root) or qa_root != expected_root:
        raise ValueError('critical gate root does not match locked evidence root')
    snapshot = scope_snapshot(contract.get('fidelity_scope'),qa_root)
    if snapshot != lock.get('fidelity_scope_snapshot'):
        raise ValueError('scoped fidelity reference bytes or coverage changed after delivery lock')
    return {'contract_sha256':lock['contract_sha256'],'snapshot':snapshot}


def coverage_errors(ledger, binding, root):
    scope = binding['snapshot']
    wanted = {r['id']:(v['view'],r) for v in scope['views'] for r in v['required']}
    finals = {r['id']:r for r in ledger.get('checks',[]) if isinstance(r,dict) and r.get('phase')=='final' and isinstance(r.get('id'),str)}
    observed_views = {r.get('view') for r in finals.values() if isinstance(r.get('view'),str)}
    required_views = {v['view'] for v in scope['views']}
    errors = []
    if observed_views != required_views:
        errors.append('final check views must match pre-agreed scope: missing '+str(sorted(required_views-observed_views))+'; unexpected '+str(sorted(observed_views-required_views)))
    for v in scope["views"]:
        view=v["view"]
        required_silhouette=next(r for r in v["required"] if r["attribute"]=="silhouette" and r["region"]=="whole-view")
        candidates=[r for r in ledger.get("checks",[]) if isinstance(r,dict) and r.get("phase")=="blockout" and r.get("view")==view and r.get("attribute")=="silhouette" and r.get("region")=="whole-view"]
        if len(candidates)!=1:
            errors.append(f"{view}: exactly one scoped whole-view blockout silhouette criterion required")
            continue
        row=candidates[0]
        if any(row.get(k)!=required_silhouette[k] for k in ("expected","reference_evidence")):
            errors.append(f"{view}: blockout silhouette does not match scoped whole-view expectation/source")
            continue
        try:
            manifest_row(row,root,f"blockout {view}",("id","view","expected","part","region","attribute"))
        except ValueError as exc:
            errors.append(str(exc))
    for ident,(view,req) in wanted.items():
        row = finals.get(ident)
        if row is None:
            errors.append(f'{view}/{ident}: missing scoped final criterion')
            continue
        if row.get('view') != view or any(row.get(k)!=req[k] for k in ('region','attribute','expected','reference_evidence')):
            errors.append(f'{view}/{ident}: scoped final criterion changed/does not match locked feature/category/source')
            continue
        ref = file_path(root,row.get('reference_evidence'))
        if ref is None or digest(ref)!=req['reference_sha256']:
            errors.append(f'{view}/{ident}: scoped criterion reference bytes unavailable/changed')
    if scope.get('review_profile')==LOCAL_PROFILE:
        # Bind the same characteristic geometry at neutral blockout, before
        # texture hides volume errors, and in the final exported appearance.
        full_hashes={p for r in ledger['checks'] if r.get('attribute')=='silhouette'
                     for field in ('reference_evidence','model_evidence','evidence')
                     if (f:=file_path(root,r.get(field))) is not None
                     for p in (digest(f),)}
        seen_assets={'blockout':set(),'final':set()}
        crop_reference_hashes={req['reference_sha256'] for _,req in wanted.values() if req.get('evidence_mode')=='crop'}
        seen_comparisons={'blockout':set(),'final':set()}
        for ident,(view,req) in wanted.items():
            if req.get('evidence_mode')!='crop':
                continue
            block=[r for r in ledger['checks'] if r.get('phase')=='blockout' and r.get('view')==view
                   and r.get('region')==req['region'] and r.get('attribute')==req['attribute']]
            if len(block)!=1 or any(block[0].get(k)!=req[k] for k in ('expected','reference_evidence')):
                errors.append(f'{view}/{ident}: one matching neutral blockout crop for locked local geometry required')
                continue
            for r in (block[0],finals.get(ident)):
                if not r or r.get('status')=='NOT RUN': continue
                phase=r['phase']
                try:
                    manifest=manifest_row(r,root,f'{phase} local {ident}',('id','view','expected','part','region','attribute'))
                    hashes={manifest['model_sha256'],manifest['evidence_sha256']}
                    if hashes & (full_hashes | seen_assets[phase] | crop_reference_hashes):
                        errors.append(f'{phase} local {ident}: model/comparison crop reuses whole-view or another local feature')
                    seen_assets[phase].update(hashes)
                except ValueError as exc:
                    errors.append(str(exc))
                err=observation_error(r,seen_comparisons[phase])
                if err: errors.append(f'{phase} local {ident}: {err}')
    return errors


def plan_from(ledger, root, binding):
    checks = []
    for row in ledger["checks"]:
        planned = {k: row[k] for k in FIELDS}
        planned["reference_sha256"] = digest(file_path(root, row["reference_evidence"]))
        checks.append(planned)
    blockout_views = [manifest_row(r, root, f"blockout {r['id']}", ("id","view","expected","part","region","attribute"))
                      for r in ledger["checks"] if r["phase"]=="blockout" and r["attribute"]=="silhouette" and r["region"]=="whole-view"]
    plan={"schema": 3, "fidelity_scope_binding": binding, "checks": checks,
          "blockout_view_evidence": sorted(blockout_views,key=lambda r:r["view"]),
          "allowed_deviations": [{k: row[k] for k in WAIVER_FIELDS}
                                 for row in ledger.get("allowed_deviations", [])]}
    if binding['snapshot'].get('review_profile')==LOCAL_PROFILE:
        wanted={(v['view'],r['region'],r['attribute']) for v in binding['snapshot']['views']
                for r in v['required'] if r.get('evidence_mode')=='crop'}
        plan['blockout_local_evidence']=sorted([manifest_row(r,root,f"blockout local {r['id']}",
            ('id','view','expected','part','region','attribute')) for r in ledger['checks']
            if r['phase']=='blockout' and (r['view'],r['region'],r['attribute']) in wanted],key=lambda r:r['id'])
    return plan


def lock_plan(ledger, phase, lock, root, binding):
    plan = plan_from(ledger, root, binding)
    if lock.is_file():
        saved = json.loads(lock.read_text(encoding="utf-8-sig"))
        return [] if saved == plan else ["locked criteria/reference evidence/allowed deviations changed; preserve old plan and agree a new scope"]
    if phase != "blockout":
        return ["blockout acceptance plan not locked"]
    with lock.open("x", encoding="utf-8") as handle:
        json.dump(plan, handle, ensure_ascii=False, indent=2)
    return []


def verify(ledger, phase, root):
    rows = ledger.get("checks")
    if not isinstance(rows, list) or not rows:
        return ["missing checks"], 0
    errors = waiver_errors(ledger)
    counts = {"blockout": 0, "final": 0}
    parts = {p: set() for p in counts}
    keys, ids = set(), set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            errors.append(f"row {i}: not object")
            continue
        p, name = row.get("phase"), row.get("part")
        if p not in counts or not nonempty(name):
            errors.append(f"row {i}: invalid phase/part")
            continue
        label = f"row {i} {name}"
        counts[p] += 1
        parts[p].add(name)
        for field in FIELDS:
            if not nonempty(row.get(field)):
                errors.append(f"{label}: missing {field}")
        ident = row.get("id")
        if isinstance(ident, str):
            if ident in ids:
                errors.append(f"{label}: duplicate id")
            ids.add(ident)
        if row.get("attribute") not in ATTRIBUTES:
            errors.append(f"{label}: invalid attribute")
        key = (p, name, str(row.get("region")), str(row.get("attribute")), str(row.get("view")))
        if key in keys:
            errors.append(f"{label}: duplicate part/region/attribute/view")
        keys.add(key)
        if file_path(root, row.get("reference_evidence")) is None:
            errors.append(f"{label}: locked reference evidence missing/outside root")
        status = row.get("status")
        if status not in STATUSES:
            errors.append(f"{label}: invalid status")
            continue
        finding, deviation = row.get("finding"), row.get("deviation")
        if not isinstance(finding, str) or FINDINGS.get(finding) != status:
            errors.append(f"{label}: status contradicts or lacks finding")
        if not isinstance(deviation, str):
            errors.append(f"{label}: missing deviation field")
        elif status == "PASS" and deviation.strip():
            errors.append(f"{label}: unresolved deviation cannot PASS")
        elif status == "FAIL" and not deviation.strip():
            errors.append(f"{label}: FAIL requires discrepancy")
        if (p == "blockout" or phase == "final") and status != "PASS":
            errors.append(f"{label}: {status}")
        if status in {"PASS", "FAIL"}:
            if not nonempty(row.get("observed")) or not nonempty(row.get("observation")):
                errors.append(f"{label}: missing observed feature/comparison")
            errors += pair_errors(row, root, label)
            if file_path(root, row.get("evidence")) is None:
                errors.append(f"{label}: comparison/measurement evidence missing/outside root")
    if not counts["blockout"]:
        errors.append("no blockout checks")
    if not counts["final"]:
        errors.append("no planned/final checks")
    missing = parts["blockout"] - parts["final"]
    if missing:
        errors.append("blockout parts without final row: " + ", ".join(sorted(missing)))
    return errors, sum(counts.values())



# The frozen input packet binds each observation to a specific export, locked
# reference plan, and evidence bytes. It cannot prove the evidence was rendered
# from that export or that any visual judgment is truthful.
EVIDENCE_FIELDS = ("reference_evidence", "model_evidence", "evidence", "view_settings")
SHA_FIELDS = {"reference_evidence": "reference_sha256",
              "model_evidence": "model_sha256", "evidence": "evidence_sha256"}


def canonical_sha(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def manifest_row(row, root, label, keys):
    """Prepare a compact evidence binding, refusing missing or duplicated pairs."""
    if not isinstance(row, dict):
        raise ValueError(f"{label}: malformed manifest row")
    if any(not nonempty(row.get(k)) for k in (*keys, *EVIDENCE_FIELDS)):
        raise ValueError(f"{label}: missing view settings or actual evidence path")
    paths = {k: file_path(root, row[k]) for k in SHA_FIELDS}
    if any(p is None for p in paths.values()):
        raise ValueError(f"{label}: evidence missing or outside root")
    hashes = {SHA_FIELDS[k]: digest(v) for k, v in paths.items()}
    if len(set(paths.values())) != len(paths) or len(set(hashes.values())) != len(hashes):
        raise ValueError(f"{label}: reference/model/comparison evidence must be distinct paths and content")
    return {**{k: row[k] for k in (*keys, *EVIDENCE_FIELDS)}, **hashes}


def measured_contour(row, manifest, definition, asset_sha, root):
    # Recompute the provided paired polylines, never trust a report PASS or
    # circle estimate. Hashes bind the traced input, not its extraction truth.
    from contour_screen import evaluate
    path=file_path(root,row.get('contour_plan'))
    if path is None:
        raise ValueError(f"{row['id']}: locked quantitative contour plan missing")
    plan=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(plan,dict) or plan.get('frame')!=definition['frame']:
        raise ValueError(f"{row['id']}: contour frame differs from prelocked target")
    for field in ('reference_sha256','model_sha256'):
        if plan.get(field)!=manifest[field]:
            raise ValueError(f"{row['id']}: contour trace evidence binding stale")
    if plan.get('artifact_sha256')!=asset_sha:
        raise ValueError(f"{row['id']}: contour trace export binding stale")
    checks=plan.get('checks')
    if not isinstance(checks,list) or len(checks)!=1 or not isinstance(checks[0],dict):
        raise ValueError(f"{row['id']}: exactly one paired quantitative trace required")
    c=checks[0]
    expected={'id':row['id'],'region':row['region'],'view_id':row['view'],'kind':'paired_polylines',
              'reference_xy':definition['reference_xy'],'tolerance_px':definition['tolerance_px'],
              'closed':definition['closed']}
    if any(c.get(k)!=v for k,v in expected.items()):
        raise ValueError(f"{row['id']}: contour kind, reference trace or tolerance differs from locked criterion")
    result=evaluate(plan)['checks'][0]
    return {'plan':row['contour_plan'],'plan_sha256':digest(path),**result}


def make_packet(ledger, views, asset, root, binding):
    if asset is None or not asset.is_file():
        raise ValueError("actual export unavailable")
    final_rows = [r for r in ledger["checks"] if r["phase"] == "final"]
    checks = [manifest_row(r, root, f"check {r['id']}", ("id", "view", "expected", "part", "region", "attribute"))
              for r in final_rows]
    scoped = {r["view"]:r for r in binding["snapshot"]["views"]}
    required = set(scoped)
    if not isinstance(views, list):
        raise ValueError("required whole-view manifest missing")
    view_rows, seen = [], set()
    for r in views:
        if not isinstance(r, dict):
            raise ValueError("malformed whole-view manifest row")
        view = r.get("view")
        if not nonempty(view) or view in seen or view not in required:
            raise ValueError("duplicate or unexpected whole-view manifest row")
        seen.add(view)
        row = manifest_row(r, root, f"view {view}", ("view",))
        if any(row[k]!=scoped[view][k] for k in ("reference_evidence","reference_sha256")):
            raise ValueError(f"{view}: whole view reference does not match locked delivery scope")
        view_rows.append(row)
    if required != seen:
        raise ValueError("whole-view manifest does not cover every required view")
    asset_sha=digest(asset.resolve())
    if binding['snapshot'].get('review_profile')==LOCAL_PROFILE:
        required_local={r['id']:r for v in binding['snapshot']['views'] for r in v['required']}
        ledger_rows={r['id']:r for r in final_rows}
        full_hashes={r[k] for r in view_rows for k in SHA_FIELDS.values()}
        for row in checks:
            req=required_local.get(row['id'],{})
            if req.get('evidence_mode')=='crop':
                if {row[k] for k in SHA_FIELDS.values()} & full_hashes:
                    raise ValueError(f"{row['id']}: local crop duplicates a full-view manifest file")
                row['evidence_mode']='crop'
            if 'contour' in req:
                row['contour']=measured_contour(ledger_rows[row['id']],row,req['contour'],asset_sha,root)
    packet = {"schema": 1, "artifact_sha256": asset_sha,
              "plan_sha256": canonical_sha(plan_from(ledger, root, binding)),
              "scope_sha256": canonical_sha(binding),
              "checks": sorted(checks, key=lambda x: x["id"]),
              "views": sorted(view_rows, key=lambda x: x["view"])}
    packet["packet_id"] = canonical_sha(packet)
    return packet


def bind_errors(item, row, packet, label):
    if not isinstance(item, dict):
        return [f"{label}: malformed row"]
    for k in ("artifact_sha256", "packet_id"):
        if item.get(k) != packet[k]:
            return [f"{label}: missing/stale {k}"]
    for k, v in row.items():
        if item.get(k) != v:
            return [f"{label}: missing/stale packet row field {k}"]
    return []


def issue_binding(item, view_row, packet, label):
    # The issue inherits the entire frozen full-view evidence binding.
    return bind_errors(item, view_row, packet, label)


def review_issue(row, waivers, label):
    """Reduce an explicitly declared current issue; unknown data cannot pass."""
    if not isinstance(row.get("critical"), bool):
        return "NOT RUN", [f"{label}: malformed review issue severity"]
    if any(not nonempty(row.get(k)) for k in
           ("region", "reference", "expected", "observed", "attribute")) or row["attribute"] not in ATTRIBUTES:
        return ("FAIL" if row["critical"] else "NOT RUN"), [f"{label}: issue missing reference/expected/observed/attribute"]
    if row["critical"]:
        return "FAIL", [f"{label}: critical issue: {row['region']}"]
    waiver = waivers.get(row.get("waiver_id")) if isinstance(row.get("waiver_id"), str) else None
    if not waiver or waiver["region"] != row["region"] or waiver["attribute"] != row["attribute"] or not nonempty(row.get("out_of_scope_reason")):
        return "FAIL", [f"{label}: noncritical deviation lacks matching prelocked waiver and explicit justification"]
    return "PASS", []


def review_check(report, packet, ledger):
    """Derive fidelity outcome from bound current observations, not reviewer summary."""
    numeric_failures=[f"{r['id']}: current quantitative contour FAIL" for r in packet['checks']
                      if r.get('contour',{}).get('status')=='FAIL']
    def incomplete(reason):
        return ("FAIL" if numeric_failures else "NOT RUN"),numeric_failures+[reason]
    if not isinstance(report, dict) or report.get("mode") != "independent":
        return incomplete("independent reviewer unavailable or not used")
    if report.get("artifact_sha256") != packet["artifact_sha256"]:
        return incomplete("review hash does not match delivered export")
    if report.get("packet_id") != packet["packet_id"]:
        return incomplete("review missing/stale candidate packet_id")
    errors, results = [], []
    def add(status, notes):
        results.append(status)
        errors.extend(notes)
    if not isinstance(report.get("status"), str) or report.get("status") not in STATUSES or not nonempty(report.get("coverage")):
        add("NOT RUN", ["review summary malformed or missing coverage"])

    required = {r["id"]: r for r in packet["checks"]}
    checks = report.get("checks")
    seen = set()
    local_comparisons=set()
    for r in required.values():
        contour=r.get('contour')
        if contour:
            state=contour.get('status')
            if state!='PASS':
                add("FAIL" if state=="FAIL" else "NOT RUN",[f"{r['id']}: current quantitative contour {state}"])
    if not isinstance(checks, list):
        add("NOT RUN", ["missing independent per-criterion checks"])
        checks = []
    for item in checks:
        if not isinstance(item, dict) or not nonempty(item.get("id")):
            add("NOT RUN", ["malformed independent criterion"])
            continue
        ident = item["id"]
        if ident not in required:
            add("NOT RUN", [f"{ident}: unexpected independent criterion"])
            continue
        if ident in seen:
            add("NOT RUN", [f"{ident}: duplicate independent criterion"])
        seen.add(ident)
        binding = bind_errors(item, required[ident], packet, f"check {ident}")
        if binding:
            add("NOT RUN", binding)
            continue
        finding, deviation = item.get("finding"), item.get("deviation")
        if not isinstance(finding, str) or finding not in FINDINGS or not isinstance(deviation, str):
            add("FAIL" if finding == "MISMATCH" else "NOT RUN", [f"{ident}: malformed finding/deviation"])
            continue
        if finding in ("MATCH", "MISMATCH") and (
                not nonempty(item.get("observed")) or not nonempty(item.get("observation"))):
            add("NOT RUN", [f"{ident}: independent comparison missing observed feature"])
            # An explicit current MISMATCH still blocks PASS, even if its
            # supporting description is incomplete.
        if finding == "MISMATCH":
            add("FAIL", [f"{ident}: current independent mismatch" + (f": {deviation}" if deviation.strip() else " (missing discrepancy description)")])
        elif deviation.strip():
            add("FAIL", [f"{ident}: unresolved deviation contradicts finding"])
        elif finding == "UNVERIFIED":
            add("NOT RUN", [f"{ident}: independent comparison unverified"])
        elif nonempty(item.get("observed")) and nonempty(item.get("observation")):
            err=observation_error(item,local_comparisons) if required[ident].get('evidence_mode')=='crop' else None
            add("NOT RUN",[f"{ident}: {err}"] ) if err else add("PASS",[])
    if set(required) - seen:
        add("NOT RUN", ["independent review did not cover all required criteria"])

    views = {r["view"]: r for r in packet["views"]}
    waivers = {r["id"]: r for r in ledger.get("allowed_deviations", [])}
    sweep = report.get("view_sweep")
    covered = set()
    if not isinstance(sweep, list):
        add("NOT RUN", ["missing independent whole-view discrepancy sweep"])
        sweep = []
    for row in sweep:
        if not isinstance(row, dict) or not nonempty(row.get("view")):
            add("NOT RUN", ["malformed view sweep"])
            continue
        view = row["view"]
        if view not in views:
            add("NOT RUN", [f"{view}: unexpected whole-view sweep"])
            continue
        if view in covered:
            add("NOT RUN", [f"{view}: duplicate whole-view sweep"])
        covered.add(view)
        binding = bind_errors(row, views[view], packet, f"sweep {view}")
        if binding:
            add("NOT RUN", binding)
            continue
        status = row.get("status")
        if not isinstance(status, str) or status not in STATUSES or not nonempty(row.get("observation")):
            add("NOT RUN", [f"{view}: malformed sweep status/observation"])
        if status == "FAIL":
            add("FAIL", [f"{view}: current whole-view FAIL"])
        elif status == "NOT RUN":
            add("NOT RUN", [f"{view}: whole view unverified"])
        deviations = row.get("deviations")
        if not isinstance(deviations, list):
            add("NOT RUN", [f"{view}: missing structured sweep deviations (use [] only when none)"])
            continue
        if status == "FAIL" and not deviations:
            add("NOT RUN", [f"{view}: failing sweep lacks structured discrepancy"])
        for issue in deviations:
            errors_for_issue = issue_binding(issue, views[view], packet, f"sweep issue {view}")
            if errors_for_issue:
                add("NOT RUN", errors_for_issue)
            else:
                add(*review_issue(issue, waivers, f"sweep issue {view}"))
        if status == "PASS" and nonempty(row.get("observation")):
            add("PASS", [])
    if set(views) - covered:
        add("NOT RUN", ["a required view was not swept independently"])

    issues = report.get("issues")
    if not isinstance(issues, list):
        add("NOT RUN", ["missing independent extra issues list"])
        issues = []
    for row in issues:
        if not isinstance(row, dict) or not nonempty(row.get("view")) or row["view"] not in views:
            add("NOT RUN", ["extra issue missing required whole-view binding"])
            continue
        view = row["view"]
        binding = issue_binding(row, views[view], packet, f"extra issue {view}")
        if binding:
            add("NOT RUN", binding)
        else:
            add(*review_issue(row, waivers, f"extra issue {view}"))

    # A verified current FAIL has priority over stale/missing/duplicate rows.
    outcome = "FAIL" if "FAIL" in results else "NOT RUN" if "NOT RUN" in results or not results else "PASS"
    if report.get("status") != outcome:
        errors.append(f"summary {report.get('status')!r} contradicts derived fidelity {outcome}")
        if outcome == "PASS":
            outcome = "NOT RUN"
    return outcome, errors


def print_result(phase, ledger_status, independent, count, issues, packet_id=None):
    data = {"phase": phase, "ledger": ledger_status,
            "independent_review": independent, "fidelity": independent,
            "rows": count, "issues": issues[:20], "issue_count": len(issues),
            "scope": "locked criteria, packet/export and evidence hashes, coverage and derived fidelity verdict only; not visual truth, evidence provenance, tolerance semantics, reviewer identity, technical budget or runtime"}
    if packet_id:
        data["packet_id"] = packet_id
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("--phase", choices=("blockout", "prepare", "final"), required=True)
    p.add_argument("--root", type=Path)
    p.add_argument("--delivery-lock", type=Path)
    p.add_argument("--asset", type=Path)
    p.add_argument("--views", type=Path)
    p.add_argument("--packet", type=Path)
    p.add_argument("--review", type=Path)
    a = p.parse_args()
    root = (a.root or a.ledger.parent).resolve()
    ledger_status, independent, count = "NOT RUN", "NOT RUN", 0
    try:
        binding = scope_from_delivery_lock(a.delivery_lock, root)
        data = json.loads(a.ledger.read_text(encoding="utf-8-sig"))
        errors, count = verify(data, "blockout" if a.phase == "blockout" else "final", root)
        if not errors:
            errors += coverage_errors(data, binding, root)
        if not errors:
            errors += lock_plan(data, a.phase, a.ledger.with_suffix(".lock.json"), root, binding)
        ledger_status = "PASS" if not errors else "FAIL"
        if errors:
            print_result(a.phase, ledger_status, independent, count, errors)
            return 1
        if a.phase == "blockout":
            print_result(a.phase, ledger_status, independent, count, [])
            return 0
        if a.packet is None:
            print_result(a.phase, ledger_status, independent, count, ["current candidate packet required"])
            return 1
        if a.phase == "prepare":
            if a.views is None or not a.views.is_file():
                raise ValueError("whole-view manifest required for prepare")
            view_data = json.loads(a.views.read_text(encoding="utf-8-sig"))
            packet = make_packet(data, view_data["views"], a.asset, root, binding)
            # Immutable packet; caller must use a new filename after any change.
            with a.packet.open("x", encoding="utf-8") as handle:
                json.dump(packet, handle, ensure_ascii=False, indent=2)
            print_result(a.phase, ledger_status, independent, count, [], packet["packet_id"])
            return 0
        if not a.packet.is_file():
            raise ValueError("current candidate packet unavailable")
        saved = json.loads(a.packet.read_text(encoding="utf-8-sig"))
        calculated = make_packet(data, saved["views"], a.asset, root, binding)
        if saved != calculated:
            print_result(a.phase, ledger_status, independent, count, ["candidate packet stale or modified: export, locked plan, evidence or settings changed; prepare a new packet"])
            return 1
        report = json.loads(a.review.read_text(encoding="utf-8-sig")) if a.review and a.review.is_file() else None
        independent, errors = review_check(report, saved, data)
        print_result(a.phase, ledger_status, independent, count, errors, saved["packet_id"])
        return int(independent != "PASS")
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print_result(a.phase, ledger_status, independent, count, [str(exc)])
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
