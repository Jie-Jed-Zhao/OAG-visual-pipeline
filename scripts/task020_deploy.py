"""Deploy the Task020 candidate after protecting the current game save domain."""

import importlib.util
import json
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports/task020'
ARTIFACTS = ROOT / 'artifacts/task020'
SLOT = 'task020test.save'


def write_record(path, record):
    with path.open('x', encoding='utf-8') as file:
        json.dump(record, file, indent=2)


def main():
    spec = importlib.util.spec_from_file_location('prior', ROOT / 'scripts/task017_installation.py')
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    proposal = json.loads((REPORT / 'deployment-proposal.json').read_text(encoding='utf-8'))
    candidate = ARTIFACTS / 'runs/candidate-v2/package/sharedassets2.assets.resS'
    backup = ARTIFACTS / 'install-backup/sharedassets2.assets.resS'
    assert (Path(proposal['target']), Path(proposal['companion']), Path(proposal['candidate']), Path(proposal['backup'])) == (
        prior.TARGET, prior.ASSETS, candidate, backup
    )
    validation = json.loads((REPORT / 'runs/candidate-v2/validation.json').read_text(encoding='utf-8'))
    original = proposal['original_sha256']
    patched = proposal['candidate_sha256']
    assert original == prior.ORIGINAL == validation['source_stream_sha256']
    assert patched == validation['candidate_stream_sha256']
    assert proposal['companion_sha256'] == prior.COMPANION == validation['source_assets_sha256']
    assert proposal['bytes'] == prior.SIZE

    processes = prior.closed()
    recovery = ROOT / 'scripts/task020_restore.py'
    check = json.loads(subprocess.check_output([sys.executable, '-I', '-B', str(recovery)], cwd=ROOT))
    assert check['already_original'] and check['backup_verified'] and not check['write_performed']
    for path, expected in ((prior.TARGET, original), (prior.ASSETS, prior.COMPANION), (candidate, patched), (backup, original)):
        prior.no_reparse(path)
        assert prior.digest(path) == expected, f'Unexpected SHA-256: {path}'
    assert all(path.stat().st_size == prior.SIZE for path in (prior.TARGET, candidate, backup))
    free = {drive: shutil.disk_usage(drive).free for drive in ('__GAME_VOLUME__/', '__WORK_VOLUME__/')}
    assert free['__GAME_VOLUME__/'] >= 2 * prior.SIZE + 256 * 1024 * 1024

    run = uuid.uuid4().hex
    snapshot = ARTIFACTS / 'save-backup' / run
    groups = [('save', prior.SAVE), ('cloud', prior.CLOUD)]
    records = []
    assert (prior.SAVE / SLOT).is_file(), 'Missing dedicated test slot'
    assert (prior.CLOUD / 'remotecache.vdf').is_file(), 'Missing game cloud cache'
    for group, folder in groups:
        prior.no_reparse(folder)
        for source in sorted(folder.rglob('*')):
            prior.no_reparse(source)
            if not source.is_file():
                continue
            destination = snapshot / group / source.relative_to(folder)
            destination.parent.mkdir(parents=True, exist_ok=True)
            expected = prior.digest(source)
            with source.open('rb') as current, destination.open('xb') as copy:
                shutil.copyfileobj(current, copy, 4 * 1024 * 1024)
            assert prior.digest(destination) == expected, f'Backup hash mismatch: {source}'
            records.append({'group': group, 'source': str(source), 'backup': str(destination.relative_to(ROOT)),
                            'bytes': destination.stat().st_size, 'sha256': expected})

    preflight = {'time_utc': datetime.now(timezone.utc).isoformat(), 'status': 'READY_TO_REPLACE',
                 'processes': processes, 'installed_sha256': original, 'candidate_sha256': patched,
                 'companion_sha256': prior.COMPANION, 'disk_free_bytes': free, 'recovery_check': check,
                 'test_slot': SLOT, 'cloud_app_id': 2026000, 'files': records}
    prior.closed()
    prior.verify_live_saves(preflight)
    write_record(REPORT / f'preflight-{run}.json', preflight)

    # Use the Task017 implementation with Task020's source paths and evidence directory.
    prior.REP = REPORT
    try:
        prior.replace(candidate, original, patched, 'deploy')
    except Exception:
        if prior.TARGET.is_file() and prior.digest(prior.TARGET) == patched:
            subprocess.run([sys.executable, '-I', '-B', str(recovery), '--restore'], cwd=ROOT, check=True)
        raise


if __name__ == '__main__':
    main()
