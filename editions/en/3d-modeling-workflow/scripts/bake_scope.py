"""Portable validation of locked bake regions and current evidence; no Blender dependency.
Checks records and provenance, not authenticity of human judgments or visual fidelity.
"""
import hashlib
import json
import math
from pathlib import Path
import struct

GENERATOR = '3d-modeling-workflow/bake-validation-v1'
SCOPES = {'surface_relief', 'spatial_shape_transfer'}


def result(status, reason, **data):
    return {'status': status, 'reason': reason, **data}


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inside(root, value):
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
        raise ValueError('bake evidence path must be relative')
    p = (root / value).resolve()
    if p == root or not p.is_relative_to(root):
        raise ValueError('bake evidence outside delivery root')
    if not p.is_file() or not p.stat().st_size:
        raise ValueError(f'bake evidence missing/empty: {value}')
    return p


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def is_sha(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def finite_positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def positive_int(value):
    return type(value) is int and value > 0


def checked_file(root, record):
    p = inside(root, record['path'])
    if not is_sha(record.get('sha256')) or digest(p) != record['sha256']:
        raise ValueError(f'bake evidence bytes changed: {record["path"]}')
    return p


def validate_contract_scope(root, contract):
    """Schema 2 locks intended regions and route before geometry; no inference from a map."""
    scope = contract.get('bake_scope')
    if not isinstance(scope, dict) or set(scope) != {'regions'} or not isinstance(scope['regions'], list):
        raise ValueError('bake_scope must contain a regions list')
    regions = scope['regions']
    if bool(regions) != contract.get('required', {}).get('bake'):
        raise ValueError('required bake needs nonempty locked regions; not-required needs empty regions')
    if regions and any(not isinstance(contract.get('evidence', {}).get(k), str) or not contract['evidence'][k].strip() for k in ('bake_receipt','bake_validation')):
        raise ValueError('required bake needs receipt/manifest and validation evidence paths')
    ids = set()
    for r in regions:
        if not isinstance(r, dict) or set(r) != {'id','scope','target_description','max_source_distance'}:
            raise ValueError('each bake region needs id, scope, target_description and max_source_distance')
        ident = r['id']
        if not isinstance(ident,str) or not ident.strip() or ident in ids or r['scope'] not in SCOPES or not isinstance(r['target_description'],str) or not r['target_description'].strip():
            raise ValueError('invalid/duplicate bake region ID, description or scope')
        if r['scope'] == 'spatial_shape_transfer' and not finite_positive(r['max_source_distance']):
            raise ValueError('spatial region needs locked positive max_source_distance in Blender world units')
        if r['scope'] == 'surface_relief' and r['max_source_distance'] is not None:
            raise ValueError('surface relief max_source_distance must be null (no spatial claim)')
        ids.add(ident)
    return scope


def read_receipts(root, receipt_path):
    """A single helper receipt or a manifest of distinct single-region receipts."""
    p = inside(root, receipt_path)
    data = read(p)
    if data.get('schema') == 2:
        paths = data.get('receipts')
        if not isinstance(paths,list) or not paths:
            raise ValueError('bake receipt manifest missing entries')
        refs = [inside(root, v) for v in paths]
        if p in refs or len(set(refs)) != len(refs):
            raise ValueError('recursive/duplicate bake receipt manifest')
    else:
        refs = [p]
    result = {}
    for path in refs:
        rec = read(path)
        ident = rec.get('region_id')
        if not isinstance(ident,str) or not ident or ident in result:
            raise ValueError('receipt has missing/duplicate locked region ID (legacy receipt proves only operation)')
        result[ident] = (path, rec)
    return p, result


def operation_check(root, rec, normal_hashes):
    """A valid operation and exact current PNG binding are necessary, not sufficient."""
    if rec.get('schema') != 1 or rec.get('method') != 'cycles_selected_to_active_tangent_normal':
        return result('NOT RUN','not an evidenced high-to-low normal operation')
    if rec.get('status') == 'FAIL':
        return result('FAIL','current receipt records bake failure')
    if rec.get('status') != 'PASS' or rec.get('operation',{}).get('result') != ['FINISHED']:
        return result('NOT RUN','bake operation did not complete')
    src = checked_file(root, rec['input']); png = checked_file(root, rec['normal'])
    hi,lo,cfg,normal = (rec[k] for k in ('high','low','configuration','normal'))
    ht,lt = hi.get('evaluated_triangles'),lo.get('evaluated_triangles')
    hobs=hi.get('objects')
    if not positive_int(ht) or not positive_int(lt) or ht<=lt or not isinstance(hobs,list) or not hobs:
        return result('NOT RUN','separate detailed source and receiver not established')
    if any(not positive_int(x.get('evaluated_triangles')) or not is_sha(x.get('geometry_sha256')) or not x.get('name') for x in hobs) or sum(x['evaluated_triangles'] for x in hobs)!=ht or not is_sha(lo.get('geometry_sha256')) or not is_sha(lo.get('uv_sha256')) or not lo.get('name') or not lo.get('uv_name'):
        return result('NOT RUN','incomplete geometry/UV fingerprint evidence')
    blob=png.read_bytes()
    dim=list(struct.unpack_from('>II',blob,16)) if len(blob)>=24 and blob[:8]==b'\x89PNG\r\n\x1a\n' and blob[12:16]==b'IHDR' else None
    if not dim or dim!=[normal.get('width'),normal.get('height')] or normal.get('nontrivial') is not True or cfg.get('engine')!='CYCLES' or cfg.get('normal_space')!='TANGENT' or cfg.get('normal_swizzle')!=['POS_X','POS_Y','POS_Z']:
        return result('NOT RUN','nontrivial +Y tangent-space PNG/configuration not established')
    if normal['sha256'] not in normal_hashes:
        return result('NOT RUN','PNG bytes not present among used GLB normal textures (transcoding unsupported)')
    return result('PASS','executed geometry-only bake and exact normal PNG in export; scoped correspondence still required',high_triangles=ht,low_triangles=lt,source_sha256=rec['input']['sha256'],normal_sha256=normal['sha256'])


def by_id(items):
    if not isinstance(items,list):
        raise ValueError('missing region evidence list')
    result={}
    for item in items:
        ident=item.get('id')
        if not isinstance(ident,str) or not ident or ident in result:
            raise ValueError('invalid/duplicate evidence region ID')
        result[ident]=item
    return result


def check_review(root, report, binding, regions):
    rec=report.get('review')
    if not isinstance(rec,dict):
        raise ValueError('missing matched high/final normal on/off review')
    path=checked_file(root,rec)
    review=read(path)
    for k,v in binding.items():
        if review.get(k)!=v:
            raise ValueError('bake visual review stale for artifact, contract or receipt manifest')
    evidence=by_id(review.get('regions'))
    if set(evidence)!=set(regions):
        raise ValueError('visual review does not cover every locked region')
    return evidence


def validate_scope(root, contract, records, asset, normal_hashes, metrics):
    """Canonical gate adapter. Returns FAIL for known current mismatch, NOT RUN for missing proof."""
    root=Path(root).resolve()
    try:
        locked=validate_contract_scope(root,contract)
        regions=by_id(locked['regions'])
        if not regions:
            return result('NOT REQUESTED','no locked bake regions')
        if not records.get('bake_receipt') or not records.get('bake_validation'):
            return result('NOT RUN','required scoped receipt/manifest or correspondence validation missing')
        evidence=contract['evidence']; manifest,receipts=read_receipts(root,evidence['bake_receipt'])
        if set(receipts)!=set(regions):
            return result('NOT RUN','receipt region set differs from locked scope')
        lock=read(inside(root,'.3d-delivery-lock.json'))
        locked_contract=inside(root,lock['contract_path'])
        if digest(locked_contract)!=lock.get('contract_sha256') or read(locked_contract)!=contract:
            return result('NOT RUN','contract changed after lock')
        binding={'artifact_sha256':digest(asset),'contract_sha256':lock['contract_sha256'],'receipt_manifest_sha256':digest(manifest)}
        path=inside(root,evidence['bake_validation']); report=read(path)
        if report.get('generator')!=GENERATOR or report.get('schema')!=1 or any(report.get(k)!=v for k,v in binding.items()):
            return result('NOT RUN','correspondence validation is missing, malformed or stale')
        measured=by_id(report.get('regions'))
        if set(measured)!=set(regions):
            return result('NOT RUN','validation does not cover all locked regions')
        try:
            visual=check_review(root,report,binding,regions); visual_error=None
        except (OSError,ValueError,TypeError,AttributeError,KeyError) as exc:
            visual={}; visual_error=str(exc)
        outputs=[]
        for ident,region in regions.items():
            rpath,rec=receipts[ident]; m=measured[ident]; scope=region['scope']
            op=operation_check(root,rec,normal_hashes)
            row={'id':ident,'scope':scope,'receipt':{'path':rpath.relative_to(root).as_posix(),'sha256':digest(rpath)},'operation':op}
            if rec.get('transfer_scope')!=scope or m.get('scope')!=scope:
                row.update(result('FAIL','receipt/validation scope differs from locked requirement'))
            elif m.get('receipt_sha256')!=digest(rpath) or m.get('normal_sha256')!=rec['normal']['sha256'] or m.get('source_sha256')!=rec['input']['sha256']:
                row.update(result('NOT RUN','region correspondence evidence stale for receipt or source/map'))
            elif op['status']!='PASS':
                row.update(result(op['status'],op['reason']))
            elif m.get('status')=='FAIL':
                row.update(result('FAIL','current correspondence validation reports mismatch',diagnostic=m))
            elif m.get('status')!='PASS':
                row.update(result('NOT RUN','current correspondence not established',diagnostic=m))
            else:
                bind=m.get('export_binding',{}); corr=m.get('correspondence',{}); valid=False
                if bind.get('status')=='PASS' and bind.get('normal_sha256')==rec['normal']['sha256'] and positive_int(bind.get('triangles_with_map')) and bind.get('triangles_with_map')<=metrics.get('triangles',0):
                    if scope=='spatial_shape_transfer':
                        samples=corr.get('source_samples'); close=corr.get('source_samples_within_locked_distance'); mx=corr.get('max_source_distance_observed')
                        valid=(corr.get('status')=='PASS' and corr.get('kind')=='world_triangle_uv_multiset_and_source_proximity' and corr.get('matched_low_triangles')==corr.get('expected_low_triangles')==rec['low']['evaluated_triangles'] and positive_int(samples) and close==samples and type(mx) in (int,float) and math.isfinite(mx) and 0<=mx<=region['max_source_distance'] and corr.get('max_source_distance_locked')==region['max_source_distance'])
                    else:
                        n=corr.get('uv_samples'); covered=corr.get('uv_samples_covered'); valid=(corr.get('status')=='PASS' and corr.get('kind')=='sampled_receiver_uv_coverage' and positive_int(n) and covered==n and corr.get('spatial_correspondence')=='NOT REQUESTED')
                if not valid:
                    row.update(result('NOT RUN','region map binding/correspondence numeric proof is incomplete',diagnostic=m))
                else:
                    v=visual.get(ident)
                    if not v:
                        row.update(result('NOT RUN',visual_error or 'region visual transfer review missing',diagnostic=m))
                    elif v.get('scope')!=scope or v.get('status') not in ('PASS','FAIL','NOT RUN') or not isinstance(v.get('issues'),list) or not isinstance(v.get('observation'),str) or not v['observation'].strip():
                        row.update(result('NOT RUN','malformed visual transfer review',diagnostic=m))
                    else:
                        for k in ('high_view','normal_off','normal_on'):
                            checked_file(root,v[k])
                        if v['normal_off']['sha256']==v['normal_on']['sha256']:
                            row.update(result('NOT RUN','normal off/on evidence identical',diagnostic=m))
                        elif v['status']=='FAIL' or v['issues']:
                            row.update(result('FAIL','visual review reports current unresolved transfer defect',diagnostic=m,review=v))
                        elif v['status']!='PASS':
                            row.update(result('NOT RUN','matched visual transfer review not passed',diagnostic=m,review=v))
                        else:
                            row.update(result('PASS','locked scoped correspondence and associated visual transfer review passed (not independent proof of source truth)',diagnostic=m,review=v))
            outputs.append(row)
        states=[x['status'] for x in outputs]
        overall='FAIL' if 'FAIL' in states else 'NOT RUN' if 'NOT RUN' in states else 'PASS'
        return result(overall,'all required bake regions evaluated under their locked scope; operation, correspondence and visual fidelity are distinct',regions=outputs,validation_sha256=digest(path),review=report.get('review'))
    except (OSError,ValueError,TypeError,AttributeError,KeyError,struct.error,ArithmeticError) as exc:
        return result('NOT RUN',f'scoped bake evidence invalid: {exc}')
