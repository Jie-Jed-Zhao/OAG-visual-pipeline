"""Task022 only. Default read-only. Restore does not depend on candidate files."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import task021_installation as workflow

prior = workflow.prior
REPORT = ROOT / 'reports/task022'
ART = ROOT / 'artifacts/task022'
PACKAGE = ART / 'package'
CANDIDATE = PACKAGE / prior.TARGET.name
BACKUP = workflow.BACKUP
JOINT = '576f50c2c0b9c68b9277c59668d9d9185e2d9a8d82f17357bb0a07cc7c6ff08e'


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def closed():
    found = prior.processes()
    require(not found, f'Game or Steam active: {found}')
    return found


def identity(path, expected):
    prior.no_reparse(path)
    require(prior.digest(path) == expected, f'SHA-256 mismatch: {path}')


def recovery():
    identity(BACKUP, prior.ORIGINAL)
    identity(prior.ASSETS, prior.COMPANION)
    prior.no_reparse(prior.TARGET)
    installed = prior.digest(prior.TARGET)
    require(installed in (prior.ORIGINAL, JOINT), 'Unknown installation; stop')
    return installed


def verify_package():
    v = json.loads((REPORT / 'validation.json').read_text('utf8'))
    require(v['candidate'] == JOINT and v['inputs'][0] == v['restored'] == prior.ORIGINAL
            and v['companion'] == prior.COMPANION, 'Offline evidence mismatch')
    identity(PACKAGE / prior.ASSETS.name, prior.COMPANION)
    prior.no_reparse(CANDIDATE)
    data = bytearray(CANDIDATE.read_bytes())
    require(len(data) == prior.SIZE and hashlib.sha256(data).hexdigest() == JOINT,
            'Task022 candidate mismatch')
    inverse = json.loads((ART / 'inverse-original.json').read_text('utf8'))
    rows = inverse['offset_current_restore']
    require(inverse['before'] == JOINT and inverse['after'] == prior.ORIGINAL
            and len(rows) == v['changed_bytes'] == 63451, 'Inverse manifest mismatch')
    last = -1
    for offset, current, original in rows:
        require(last < offset < len(data) and data[offset] == current != original,
                'Inverse byte mismatch')
        data[offset] = original
        last = offset
    require(hashlib.sha256(data).hexdigest() == prior.ORIGINAL, 'Inverse recovery failed')


def main(mode):
    # Scope the existing snapshot and ReplaceFile helpers to this CLI process.
    prior.REP = workflow.REPORT = REPORT
    workflow.ART = ART
    workflow.FACE = JOINT
    prior.closed = closed
    prior.no_reparse(REPORT)
    closed()
    installed = recovery()
    if mode == 'restore':
        if installed == JOINT:
            prior.replace(BACKUP, JOINT, prior.ORIGINAL, 'restore')
        require(recovery() == prior.ORIGINAL, 'Restoration failed')
        print('Original and companion verified')
        return
    verify_package()
    print(json.dumps(dict(target=str(prior.TARGET), installed=installed, candidate=JOINT,
                          backup=prior.ORIGINAL, inverse_bytes=63451,
                          companion=prior.COMPANION, processes=closed())))
    if mode == 'check':
        return
    require(installed == prior.ORIGINAL, 'Deployment requires original')
    require(not any(REPORT.glob('deploy-*.json')), 'Deployment already attempted')
    state = workflow.snapshot()
    for row in state['files']:
        identity(ROOT / row['backup'], row['sha256'])
    prior.verify_live_saves(state)
    identity(BACKUP, prior.ORIGINAL)
    try:
        prior.replace(CANDIDATE, prior.ORIGINAL, JOINT, 'deploy')
        require(recovery() == JOINT, 'Deployment not verified')
        prior.verify_live_saves(state)
        print('Verified installed candidate, companion and snapshot:', len(state['files']))
    except Exception:
        if prior.TARGET.is_file() and prior.digest(prior.TARGET) == JOINT:
            prior.replace(BACKUP, JOINT, prior.ORIGINAL, 'restore-after-error')
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check', 'deploy', 'restore'], nargs='?', default='check')
    main(parser.parse_args().mode)
