"""Locked delivery contract -> current artifact evidence -> canonical QA report.
Portable standard-library CLI. This validates bytes, budgets and evidence consistency,
not the truth of visual judgments, bake provenance, or target runtime.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
import glb_budget
from critical_gate import scope_snapshot, canonical_sha, LOCAL_PROFILE

CONTRACT = '.3d-delivery-contract.json'
LOCK = '.3d-delivery-lock.json'
REPORT = '.3d-delivery-report.json'
MARKDOWN = '.3d-delivery-report.md'
MARKER = '.3d-delivery-stop-guard'
GENERATOR = '3d-modeling-workflow/finalize-delivery-v2'
BUDGET = ('max_tris', 'max_bytes', 'max_materials', 'max_primitives', 'max_images', 'max_texture_size')
CHECKS = ('fidelity', 'uv', 'bake', 'runtime')
EVIDENCE = ('ledger', 'packet', 'review', 'uv_audit', 'uv_checker', 'uv_texture', 'uv_review', 'bake_receipt', 'bake_validation', 'runtime_report')
STATES = ('PASS', 'FAIL', 'NOT RUN', 'NOT REQUESTED')
RESERVED = {LOCK, REPORT, MARKDOWN, MARKER}


def canonical(value):
    return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n'


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inside(root, value, *, allow_root=False):
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
        raise ValueError(f'path must be relative: {value!r}')
    p = (root / value).resolve()
    if not p.is_relative_to(root) or (p == root and not allow_root):
        raise ValueError(f'path escapes delivery root: {value!r}')
    return p


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def file_record(root, value):
    p = inside(root, value)
    if not p.is_file() or p.stat().st_size == 0:
        return None
    return {'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size, 'sha256': digest(p)}


def ensure_safe_output(root, name):
    p = root / name
    if p.is_symlink() or p.resolve() != p or (p.exists() and not p.is_file()):
        raise ValueError(f'refusing unsafe output: {name}')
    return p


def validate_contract(root, contract):
    if not isinstance(contract, dict) or contract.get('schema') != 2:
        raise ValueError('contract schema must be 2; legacy contracts cannot claim current fidelity coverage')
    if not isinstance(contract.get('expected_files'), list) or not contract['expected_files']:
        raise ValueError('expected_files must include all agreed deliverables')
    paths = [inside(root, p) for p in contract['expected_files']]
    asset = inside(root, contract.get('asset'))
    if len(set(paths)) != len(paths) or asset not in paths:
        raise ValueError('unique expected_files must include asset')
    required, budget, evidence = (contract.get(k) for k in ('required', 'budget', 'evidence'))
    if not isinstance(required, dict) or set(required) != set(CHECKS) or any(type(v) is not bool for v in required.values()):
        raise ValueError('required must specify every fidelity/uv/bake/runtime boolean')
    if not isinstance(budget, dict) or set(budget) != set(BUDGET) or any(v is not None and (type(v) is not int or v < 1) for v in budget.values()):
        raise ValueError('budget must specify each supported cap, positive integer or null')
    if not isinstance(evidence, dict) or set(evidence) != set(EVIDENCE):
        raise ValueError('evidence must specify each supported relative path or null')
    ep = [inside(root, v) for v in evidence.values() if v is not None]
    if len(set(ep)) != len(ep) or set(ep) & set(paths):
        raise ValueError('evidence paths must be unique and separate from delivered files')
    reserved = {root / name for name in RESERVED | {CONTRACT}}
    if (set(paths) | set(ep)) & reserved:
        raise ValueError('contract inputs collide with reserved output paths')
    qa = inside(root, contract.get('evidence_root', '.'), allow_root=True)
    if required['fidelity']:
        scope_snapshot(contract.get('fidelity_scope'), qa)
    elif 'fidelity_scope' not in contract or contract['fidelity_scope'] is not None:
        raise ValueError('fidelity_scope must be null only when fidelity is not required')
    if required['bake']:
        import bake_scope
        bake_scope.validate_contract_scope(root, contract)
        if any(evidence[k] is None for k in ('bake_receipt','bake_validation')):
            raise ValueError('required bake needs receipt/manifest and validation evidence paths')
    elif contract.get('bake_scope') != {'regions':[]}:
        raise ValueError('bake_scope must contain empty regions when bake not required')
    return contract


def lock_contract(root, contract_path, require_local_evidence=False):
    source = inside(root, contract_path)
    if not source.is_file() or source in {root / n for n in RESERVED}:
        raise ValueError('contract file missing or reserved')
    contract = validate_contract(root, read_json(source))
    if require_local_evidence and contract['required']['fidelity'] and contract['fidelity_scope'].get('review_profile')!=LOCAL_PROFILE:
        raise ValueError('new fidelity lock requires review_profile local-evidence-v1')
    declared = [inside(root, p) for p in contract['expected_files']]
    evidence_paths = [inside(root, p) for p in contract['evidence'].values() if p is not None]
    if source in declared or source in evidence_paths:
        raise ValueError('contract cannot also be a delivery or evidence file')
    if any(p.exists() for p in declared):
        raise ValueError('lock before creating expected output files; existing asset cannot retroactively qualify')
    lock = {'generator': GENERATOR, 'contract_path': source.relative_to(root).as_posix(),
            'contract_sha256': digest(source), 'contract': contract}
    qa = inside(root, contract.get('evidence_root', '.'), allow_root=True)
    lock['fidelity_scope_snapshot'] = scope_snapshot(contract['fidelity_scope'], qa) if contract['required']['fidelity'] else None
    target = ensure_safe_output(root, LOCK)
    with target.open('x', encoding='utf-8') as f:
        f.write(canonical(lock))
    return lock


def lock_current(root):
    path = ensure_safe_output(root, LOCK)
    lock = read_json(path)
    if not isinstance(lock, dict) or lock.get('generator') != GENERATOR:
        raise ValueError('missing/legacy/malformed delivery lock; current fidelity scope was not pre-locked under schema2')
    p = inside(root, lock['contract_path'])
    contract = validate_contract(root, read_json(p))
    if digest(p) != lock.get('contract_sha256') or contract != lock.get('contract'):
        raise ValueError('contract changed after lock; cannot accept retroactively')
    qa = inside(root, contract.get('evidence_root', '.'), allow_root=True)
    snapshot = scope_snapshot(contract['fidelity_scope'], qa) if contract['required']['fidelity'] else None
    if 'fidelity_scope_snapshot' not in lock or snapshot != lock['fidelity_scope_snapshot']:
        raise ValueError('locked fidelity scope reference bytes changed')
    return lock, contract


def image_dimensions(blob):
    # PNG IHDR and JPEG SOF: no codec dependencies; unknown formats remain NOT RUN.
    if len(blob) >= 24 and blob[:8] == b'\x89PNG\r\n\x1a\n' and blob[12:16] == b'IHDR':
        return list(struct.unpack_from('>II', blob, 16))
    if blob[:2] == b'\xff\xd8':
        pos = 2
        while pos + 3 < len(blob):
            if blob[pos] != 255:
                break
            while pos < len(blob) and blob[pos] == 255:
                pos += 1
            if pos >= len(blob):
                break
            marker = blob[pos]; pos += 1
            if marker == 0xDA:
                break
            if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                continue
            size = int.from_bytes(blob[pos:pos+2], 'big')
            if size < 2 or pos + size > len(blob):
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF) and size >= 7:
                h, w = struct.unpack_from('>HH', blob, pos + 3)
                return [w, h]
            pos += size
    return None


def glb_detail(path):
    data = path.read_bytes(); size = struct.unpack_from('<I', data, 12)[0]
    g = json.loads(data[20:20+size]); offset = 20 + size; bin_data = b''
    if offset + 8 <= len(data):
        length, kind = struct.unpack_from('<II', data, offset)
        if kind == 0x004E4942 and offset + 8 + length <= len(data):
            bin_data = data[offset+8:offset+8+length]
    images = []
    for i, image in enumerate(g.get('images', [])):
        blob = None
        if 'bufferView' in image:
            bv = g['bufferViews'][image['bufferView']]; start = bv.get('byteOffset', 0); end = start + bv['byteLength']
            if bv.get('buffer') == 0 and 0 <= start < end <= len(bin_data):
                blob = bin_data[start:end]
        else:
            uri = image.get('uri', '')
            if isinstance(uri, str) and uri.startswith('data:') and ';base64,' in uri:
                blob = base64.b64decode(uri.split(';base64,', 1)[1], validate=True)
        dimensions = image_dimensions(blob) if blob else None
        if dimensions is not None and min(dimensions) <= 0:
            dimensions = None
        images.append({'index': i, 'size_px': dimensions, 'embedded_sha256': hash_bytes(blob) if blob else None})
    normals = set()
    all_materials = g.get('materials', []); textures = g.get('textures', [])
    for mesh in g.get('meshes', []):
        for p in mesh.get('primitives', []):
            if 'material' not in p:
                continue
            material = all_materials[p['material']]
            if 'normalTexture' in material:
                t = textures[material['normalTexture']['index']]
                # Explicitly supported source only; no silent claim for transcoded images.
                source = t.get('source')
                if source is not None and images[source]['embedded_sha256']:
                    normals.add(images[source]['embedded_sha256'])
    return images, sorted(normals)


def verdict(states):
    if 'FAIL' in states:
        return 'FAIL'
    if not states or 'NOT RUN' in states:
        return 'NOT RUN'
    return 'PASS'


def result(status, reason, **data):
    if status not in STATES:
        raise ValueError('bad internal status')
    return {'status': status, 'reason': reason, **data}


def technical(asset, caps):
    measured = {'bytes': asset.stat().st_size}; normal_hashes = []
    if asset.suffix.lower() == '.glb':
        try:
            measured.update(glb_budget.inspect(asset)); images, normal_hashes = glb_detail(asset)
            measured['primitives'] = sum(measured['primitive_modes'].values())
            measured['image_details'] = images
            measured['max_texture_size'] = max((max(i['size_px']) for i in images if i['size_px']), default=0) if all(i['size_px'] for i in images) else None
            measured['triangles'] = max(measured['scene_triangles'])
            states = ['PASS']
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error, RecursionError, ArithmeticError) as exc:
            return result('FAIL', f'GLB metadata/read check failed: {exc}'), normal_hashes
    else:
        states = ['NOT RUN']  # A portable metadata tool is not a generic format geometry validator.
    mapping = {'max_tris':'triangles','max_bytes':'bytes','max_materials':'materials','max_primitives':'primitives','max_images':'images','max_texture_size':'max_texture_size'}
    checks = {}
    for cap, key in mapping.items():
        if caps[cap] is None:
            continue
        actual = measured.get(key); status = 'NOT RUN' if actual is None else 'PASS' if actual <= caps[cap] else 'FAIL'
        states.append(status); checks[cap] = {'limit': caps[cap], 'actual': actual, 'status': status}
    return result(verdict(states), 'actual export metadata; not geometry or runtime validation', metrics=measured, limits=checks), normal_hashes


def gate(root, contract, asset, evidence_records):
    if not all(evidence_records[k] is not None for k in ('ledger','packet','review')):
        return result('NOT RUN', 'current ledger, packet and independent review required')
    e = contract['evidence']; qa = inside(root, contract.get('evidence_root', '.'), allow_root=True)
    argv = [sys.executable, str(Path(__file__).with_name('critical_gate.py')), str(inside(root,e['ledger'])), '--phase','final','--root',str(qa),'--delivery-lock',str(root/LOCK),'--asset',str(asset),'--packet',str(inside(root,e['packet'])),'--review',str(inside(root,e['review']))]
    try:
        p = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', timeout=60)
        current = json.loads(p.stdout)
        status = current.get('fidelity')
        if status == 'PASS' and (p.returncode != 0 or current.get('ledger') != 'PASS'):
            status = 'NOT RUN'
        if status not in ('PASS','FAIL','NOT RUN'):
            status = 'NOT RUN'
        return result(status, 'actual critical_gate.py final-phase result', gate=current, exit_code=p.returncode)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return result('NOT RUN', f'critical gate unavailable: {exc}')


def uv_check(root, contract, asset_hash, records, metrics):
    needed = ('uv_audit','uv_checker','uv_texture','uv_review')
    if not all(records[k] is not None for k in needed):
        return result('NOT RUN', 'current measured stretch, checker, textured view and local judgment required')
    e = contract['evidence']
    try:
        audit = read_json(inside(root,e['uv_audit'])); review = read_json(inside(root,e['uv_review']))
        if audit.get('sha256') != asset_hash or review.get('artifact_sha256') != asset_hash:
            return result('NOT RUN','UV audit/judgment stale for current export')
        if review.get('checker_sha256') != records['uv_checker']['sha256'] or review.get('texture_sha256') != records['uv_texture']['sha256']:
            return result('NOT RUN','UV judgment not bound to current local evidence bytes')
        if records['uv_checker']['sha256'] == records['uv_texture']['sha256']:
            return result('NOT RUN','checker and actual-texture evidence must be different files/content')
        issues = review.get('issues'); observation = review.get('observation'); claimed = review.get('status')
        if not isinstance(issues,list) or not isinstance(observation,str) or not observation.strip() or claimed not in ('PASS','FAIL','NOT RUN'):
            return result('NOT RUN','malformed UV local judgment')
        if claimed == 'FAIL' or issues:
            return result('FAIL','current local UV judgment reports discrepancies', issues=issues, observation=observation)
        stretch = audit.get('evaluated_uv_stretch', {})
        invalid = ('nonfinite_world_triangles','nonfinite_uv_triangles')
        excluded = ('missing_uv_triangles','degenerate_world_triangles','degenerate_uv_triangles','numeric_unmeasured_triangles')
        counts = ('expected_triangles','examined_triangles','measured_triangles',*invalid,*excluded)
        if any(type(stretch.get(k)) is not int or stretch[k] < 0 for k in counts):
            return result('NOT RUN','stretch diagnostic counts missing or malformed')
        if any(stretch[k] for k in invalid):
            return result('FAIL','current UV/geometry diagnostic found nonfinite triangles')
        if any(stretch[k] for k in excluded):
            return result('NOT RUN','stretch measurement excluded missing, degenerate or unmeasured triangles')
        if audit.get('status') != 'MEASURED' or stretch.get('status') != 'MEASURED' or not stretch['measured_triangles'] or not (stretch['expected_triangles']==stretch['examined_triangles']==stretch['measured_triangles']):
            return result('NOT RUN','stretch measurement incomplete or unavailable')
        image_sizes = [i['size_px'] for i in metrics.get('image_details',[]) if i.get('size_px')]
        if image_sizes and stretch.get('texture_size_px') not in image_sizes:
            return result('NOT RUN','stretch measurement texture dimensions do not match current export')
        if claimed != 'PASS':
            return result('NOT RUN','local UV visual check not passed')
        # The recorded human/agent judgment is not a computer vision measurement.
        summary = {k:stretch[k] for k in ('status','texture_size_px','examined_triangles','measured_triangles','global') if k in stretch}
        return result('PASS','current stretch diagnostic + explicit local visual judgment (not automatic visual truth)', observation=observation, stretch=summary)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return result('NOT RUN', f'UV evidence invalid: {exc}')


def bake_check(root, contract, records, asset, normal_hashes, metrics):
    # Schema coordinated with bake_normal.py; evidence receipts are not visual proof.
    if records['bake_receipt'] is None:
        return result('NOT RUN','required high-to-low bake receipt missing')
    try:
        import bake_scope
        return bake_scope.validate_scope(root, contract, records, asset, normal_hashes, metrics)
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        return result('NOT RUN', f'bake evidence invalid: {exc}')


def evaluate(root):
    report = {'generator': GENERATOR, 'acceptance':'CANDIDATE','contract':None,'deliverables':{},'inputs':{},'checks':{k:result('NOT RUN','no valid lock') for k in ('technical',*CHECKS)}}
    try:
        lock, contract = lock_current(root)
        report['contract'] = {'path':lock['contract_path'],'sha256':lock['contract_sha256'],'lock_sha256':digest(root / LOCK),'required':contract['required'],'budget':contract['budget']}
        if lock.get('fidelity_scope_snapshot'):
            scoped=lock['fidelity_scope_snapshot']
            report['contract']['fidelity_scope']={'coverage_extent':scoped['coverage_extent'],'view_ids':[v['view'] for v in scoped['views']],'required_criteria':sum(len(v['required']) for v in scoped['views']),'opposed_pairs':scoped['opposed_pairs'],'scope_sha256':canonical_sha({'contract_sha256':lock['contract_sha256'],'snapshot':scoped}),'exclusions':len(scoped['exclusions'])}
        report['deliverables'] = {v:file_record(root,v) for v in contract['expected_files']}
        report['inputs'] = {k:file_record(root,v) if v is not None else None for k,v in contract['evidence'].items()}
        ledger_path = contract['evidence']['ledger']
        if ledger_path is not None:
            ledger_lock = inside(root,ledger_path).with_suffix('.lock.json')
            report['inputs']['ledger_lock'] = file_record(root,ledger_lock.relative_to(root).as_posix())
        if any(v is None for v in report['deliverables'].values()):
            report['checks']['technical'] = result('FAIL','one or more locked expected files missing/empty')
            return report
        asset = inside(root,contract['asset']); sha = digest(asset); records = report['inputs']
        report['asset_sha256'] = sha
        tech, normal_hashes = technical(asset,contract['budget']); report['checks']['technical'] = tech
        funcs = {'fidelity':lambda:gate(root,contract,asset,records), 'uv':lambda:uv_check(root,contract,sha,records,tech.get('metrics',{})), 'bake':lambda:bake_check(root,contract,records,asset,normal_hashes,tech.get('metrics',{})), 'runtime':lambda:result('NOT RUN','portable finalizer cannot validate target runtime; reported separately')}
        for k, fn in funcs.items():
            report['checks'][k] = fn() if contract['required'][k] else result('NOT REQUESTED','not required by locked contract; no PASS claim')
        states = [report['checks']['technical']['status']] + [report['checks'][k]['status'] for k in CHECKS if contract['required'][k]]
        report['acceptance'] = 'ACCEPTED' if verdict(states) == 'PASS' else 'CANDIDATE'
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        report['error'] = str(exc)
    return report


def markdown(report):
    lines = ['<!-- generated: '+GENERATOR+' -->','# Delivery QA / Проверка сдачи','',f"**{report['acceptance']}**",'','| Check / Проверка | Status | Reason / Основание |','|---|---|---|']
    for k,v in report['checks'].items():
        lines.append(f"| {k} | {v['status']} | {str(v['reason']).replace('|','/').replace(chr(10),' ')} |")
    if 'error' in report:
        lines.extend(['',f"Contract/evidence error: {report['error']}"])
    lines.extend(['','## Delivered files / Файлы'])
    for k,v in report['deliverables'].items():
        lines.append(f"- {k}: {v['bytes']:,} bytes; SHA-256 `{v['sha256']}`" if v else f'- {k}: missing / отсутствует')
    lines.extend(['','Machine-checked metadata and evidence consistency; not a guarantee of reference fidelity, runtime behavior, or authenticity of reviewer/bake claims.',''])
    return '\n'.join(lines)


def write_report(root, report):
    jp, mp = ensure_safe_output(root,REPORT), ensure_safe_output(root,MARKDOWN)
    if jp.exists() and read_json(jp).get('generator') != GENERATOR:
        raise ValueError('refusing to overwrite an unrelated JSON report')
    if mp.exists() and not mp.read_text(encoding='utf-8-sig').startswith('<!-- generated: '+GENERATOR+' -->'):
        raise ValueError('refusing to overwrite an unrelated Markdown report')
    jp.write_text(canonical(report),encoding='utf-8'); mp.write_text(markdown(report),encoding='utf-8')


def current_report(root, report):
    try:
        return read_json(ensure_safe_output(root,REPORT)) == report and ensure_safe_output(root,MARKDOWN).read_text(encoding='utf-8') == markdown(report)
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('command', choices=('lock','finalize','verify')); p.add_argument('--root',type=Path,required=True); p.add_argument('--contract',default=CONTRACT); p.add_argument('--require-local-evidence',action='store_true',help='new release fidelity contracts must lock local-evidence-v1')
    a = p.parse_args(); root = a.root.resolve()
    try:
        if not root.is_dir():
            raise ValueError('work root must exist')
        if a.command == 'lock':
            lock = lock_contract(root,a.contract,a.require_local_evidence); print(canonical({'status':'LOCKED','contract_sha256':lock['contract_sha256']}),end=''); return 0
        report = evaluate(root)
        if a.command == 'finalize':
            write_report(root,report); valid = True
        else:
            valid = current_report(root,report)
        print(canonical({'acceptance':report['acceptance'] if valid else 'CANDIDATE','report_current':valid,'checks':{k:v['status'] for k,v in report['checks'].items()},'error':report.get('error')}),end='')
        return 0 if valid and report['acceptance']=='ACCEPTED' else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(canonical({'acceptance':'CANDIDATE','report_current':False,'error':str(exc)}),end=''); return 2


if __name__ == '__main__':
    raise SystemExit(main())
