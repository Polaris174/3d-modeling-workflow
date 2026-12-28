"""Optional Codex Stop command hook; no setup or trust changes are performed.
Opt in with a marker in the exact task cwd only. Never recurses, blocks at most once.
"""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import finalize_delivery as finalizer


def stop(payload):
    if not isinstance(payload,dict) or not isinstance(payload.get('cwd'),str):
        return {}
    root = Path(payload['cwd']).resolve()
    marker = root / finalizer.MARKER
    if not marker.is_file() or marker.is_symlink():
        return {}
    # Declared work only; opening a chat or clarification before any asset exists is not blocked.
    try:
        lock, contract = finalizer.lock_current(root)
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        try:
            contract=finalizer.validate_contract(root,finalizer.read_json(root/finalizer.CONTRACT))
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            return {}
    if not any(finalizer.inside(root,v).is_file() for v in contract['expected_files']):
        return {}
    report=finalizer.evaluate(root)
    if finalizer.current_report(root,report):
        return {}  # Valid CANDIDATE report is honest; do not loop for failed quality checks.
    reason='Declared 3D delivery exists but canonical QA is missing/stale. Run finalize_delivery.py finalize --root for this exact task, show its actual status, and never describe unchecked evidence as PASS. Do not start a new modeling run.'
    if payload.get('stop_hook_active') is True:
        return {'systemMessage':'3D delivery guard: no current canonical QA after one continuation; report CANDIDATE, not PASS.'}
    return {'decision':'block','reason':reason}


def main():
    try:
        payload=json.load(sys.stdin)
        print(json.dumps(stop(payload),ensure_ascii=False))
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        print('{}')


if __name__=='__main__':
    main()
