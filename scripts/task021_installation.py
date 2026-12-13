"""Task021 fixed Face01 candidate. Default read-only, restore independent of candidate."""
import argparse
import json
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import task017_installation as prior

REPORT = ROOT / 'reports/task021'
ART = ROOT / 'artifacts/task021'
BACKUP = ROOT / 'artifacts/task020/install-backup/sharedassets2.assets.resS'
CANDIDATE = ART / 'candidate-v2/sharedassets2.assets.resS'
FACE = '6a6fae47dfe05fb0a4fd9a0fa9614c4303decbacfca0877c350eba5dff85e4a4'
prior.REP = REPORT


def snapshot():
    slot = prior.SAVE / 'task020test.save'
    cache = prior.CLOUD / 'remotecache.vdf'
    if not slot.is_file() or not cache.is_file():
        raise RuntimeError('Missing test slot or local cloud cache')
    run = uuid.uuid4().hex
    folder = ART / 'save-backup' / run
    prior.no_reparse(folder)
    rows = []
    for group, base in [('save', prior.SAVE), ('cloud', prior.CLOUD)]:
        prior.no_reparse(base)
        for src in sorted(base.rglob('*')):
            prior.no_reparse(src)
            if not src.is_file():
                continue
            dst = folder / group / src.relative_to(base)
            dst.parent.mkdir(parents=True, exist_ok=True)
            sha = prior.digest(src)
            with src.open('rb') as source, dst.open('xb') as backup:
                shutil.copyfileobj(source, backup)
            if prior.digest(dst) != sha:
                raise RuntimeError('Snapshot verification failed')
            rows.append(dict(group=group, source=str(src), backup=str(dst.relative_to(ROOT)), sha256=sha))
    state = dict(time_utc=datetime.now(timezone.utc).isoformat(), files=rows, slot=slot.name,
                 backup=str(BACKUP), original=prior.ORIGINAL, candidate=FACE, companion=prior.COMPANION)
    prior.verify_live_saves(state)
    with (REPORT / f'preflight-{run}.json').open('x',encoding='utf-8') as file:
        json.dump(state,file,indent=2)
    return state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check','deploy','restore'], nargs='?', default='check')
    mode = parser.parse_args().mode
    prior.closed()
    for path, expected in [(BACKUP,prior.ORIGINAL),(prior.ASSETS,prior.COMPANION)]:
        prior.no_reparse(path)
        if prior.digest(path) != expected:
            raise RuntimeError('Recovery identity mismatch')
    prior.no_reparse(prior.TARGET)
    installed = prior.digest(prior.TARGET)
    if installed not in (prior.ORIGINAL,FACE):
        raise RuntimeError('Unknown installation hash')
    print(json.dumps(dict(installed=installed,backup_verified=True,companion_verified=True)))
    if mode == 'check':
        return
    if mode == 'restore':
        if installed == FACE:
            prior.replace(BACKUP,FACE,prior.ORIGINAL,'restore')
        return
    if installed != prior.ORIGINAL:
        raise RuntimeError('Face already installed')
    prior.no_reparse(CANDIDATE)
    if prior.digest(CANDIDATE) != FACE or CANDIDATE.stat().st_size != prior.SIZE:
        raise RuntimeError('Face candidate mismatch')
    state = snapshot()
    try:
        prior.replace(CANDIDATE,prior.ORIGINAL,FACE,'deploy')
        prior.verify_live_saves(state)
    except Exception:
        if prior.TARGET.is_file() and prior.digest(prior.TARGET)==FACE:
            prior.replace(BACKUP,FACE,prior.ORIGINAL,'restore-after-error')
        raise


if __name__ == '__main__':
    main()
