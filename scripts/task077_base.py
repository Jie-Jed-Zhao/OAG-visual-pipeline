"""Task077 fixed paths and pins. Run from the project root on the host."""
import ctypes as ct
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import uuid

import task017_installation as w  # existing Windows process enumeration and paths only

ROOT = Path(r'__WORK_VOLUME__\OAG-Workspace')
GAME = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
WORK, REPORT = ROOT/'artifacts/task077', ROOT/'reports/task077'
MANIFEST = WORK/'recovery.json'
TRIAL = WORK/'trial'
NAMES = [stem+ext for stem in ('resources.assets', 'sharedassets1.assets', 'sharedassets2.assets')
         for ext in ('', '.resS')]
HEAD = '4b5db0ad1220ae4af887658cdf03bdf9f61d731d'
CP = '1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11'
ORIGINAL = '829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'
CANDIDATE = '1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
APP, BUILD = '2026000', '22403730'
CLI = r'.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py '
if not __debug__ or not sys.dont_write_bytecode:
    raise RuntimeError('Use -B, no optimization')
if not (ROOT == Path.cwd() == w.ROOT and GAME == w.GAME and
        Path(sys.executable) == ROOT/'.venv/Scripts/python.exe'):
    raise RuntimeError('Unexpected project, interpreter or game path')


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def exact(p):
    p = p.absolute()
    w.no_reparse(p)
    require(p.resolve(strict=True) == p, 'Path alias '+str(p))
    return p


def token(p):
    s = exact(p).stat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_ino, 'Linked or invalid '+str(p))
    return [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns]


def read(p):
    token(p)
    return json.loads(p.read_bytes())


def record(p, **data):
    require(p.is_relative_to(WORK) or p.is_relative_to(REPORT), 'Journal root')
    exact(p.parent)
    require(not os.path.lexists(p), 'Existing record '+str(p))
    with p.open('x', encoding='utf8') as f:
        json.dump(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), **data),
                  f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())


def digest(p):
    before = token(p)
    with p.open('rb') as f:
        h = hashlib.file_digest(f, 'sha256').hexdigest()
    require(token(p) == before, 'File changed while reading '+str(p))
    return h


def sig(mapping):
    return hashlib.sha256(json.dumps(mapping, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def paths(folder):
    return {n: folder/n for n in NAMES}


def strings(d):
    return {n: str(p) for n, p in d.items()}


LIVE = paths(GAME)
SOURCE = paths(ROOT/'artifacts/task076/package')
BACK = paths(ROOT/'artifacts/task029/installation/original')
BACK[NAMES[0]] = ROOT/'artifacts/task069/original'/NAMES[0]
# Frozen copies of the expected maps make status independent of historical production files.
A = dict(zip(NAMES, [
    '8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1',
    'eff175045c53a300587ffb4a6a581f29dc320c7a668817e2e23e7d4d5a83ddf6',
    '66c8b6d9209c1cfc06c7aa31992e8a0cec69015df1d98aa271699d2f069b8ecf',
    'd95c53a3e42d67bdc01a1f9f760f1b098388751f4c9b6e5f83ec81a39ca0441d',
    '9e41da63b17a6536a1e7f8e1c3a74fff37efd0bd6554aae586fde7604405a285',
    'a8ea7ec8feb9f6817ee977d7208079ed2e48a72795d901054a0753b9b4edc862']))
T = dict(zip(NAMES, [
    '0389c581ea0844785100144f35f739b33b30166555737b8e8bd2eecc23f4fe25',
    '3d6539f79501d40850c929e864cce01b640e8c0c3ad0f9fdef6da50b9fa72ea2',
    '485e376332984e0970f10589120ed54e1f48470292b69d4a0796ff5fd6e6bd1e',
    '7baa8193745fba4de4c792ee1ed80d92edb50ad2208be13f3e97a81e098daf82',
    '432e09052ad706412ec3dffc9bfd6c5b2fe8b31f10f50b295d472b496b73fd2d',
    '8109302e8c0ca7f4b4169125c2543a9745973a9b192b0e4cf487efb05b7a9ff4']))
require(sig(A) == ORIGINAL and sig(T) == CANDIDATE and all(A[n] != T[n] for n in NAMES), 'Pins')


def tokens(folder):
    return {n: token(p) for n, p in paths(folder).items()}


def hashes(mapping):
    return {n: digest(p) for n, p in mapping.items()}


def classify(d):
    require(set(d) == set(NAMES), 'File set')
    return {n: 'ORIGINAL' if h == A[n] else 'CANDIDATE' if h == T[n] else
            'MISSING' if h == 'MISSING' else 'UNKNOWN' for n, h in d.items()}


def state(d):
    if set(classify(d).values()) & {'MISSING', 'UNKNOWN'}:
        return 'UNKNOWN'
    return 'A' if d == A else 'T' if d == T else 'MIXED'


def inspect(folder=GAME):
    d, ids, errors = {}, {}, {}
    for n, p in paths(folder).items():
        try:
            ids[n] = token(p)
            d[n] = digest(p)
        except FileNotFoundError:
            d[n] = 'MISSING'
        except (OSError, RuntimeError) as e:
            d[n], errors[n] = 'UNKNOWN', repr(e)
    for n in list(ids):
        try:
            require(token(folder/n) == ids[n], 'Concurrent change')
        except (OSError, RuntimeError) as e:
            d[n], errors[n] = 'UNKNOWN', repr(e)
    return dict(installed=d, classes=classify(d), state=state(d), tokens=ids, errors=errors,
                identity=sig(d) if not errors and 'MISSING' not in d.values() else None)


def verified_sources():
    original = hashes(BACK)
    require(original == A, 'Independent originals')
    candidate = hashes(SOURCE)
    require(candidate == T, 'Task076 package')
    return dict(original=original, candidate=candidate)


def saves():
    folder = exact(w.SAVE)
    files = sorted(folder.glob('*.save'))
    require(files, 'No saves found')
    meta = {p: token(p) for p in files}
    rows = [(p.name, *meta[p][2:], digest(p)) for p in files]
    require(files == sorted(folder.glob('*.save')) and all(token(p) == meta[p] for p in files),
            'Save inventory changed')
    # Same aggregate as Task071. Retain metadata and content digests without slot names.
    return dict(count=len(rows), sha256=hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
                files=[dict(bytes=s, mtime_ns=m, sha256=h) for _, s, m, h in rows])


def stable_saves():
    value = saves()
    require(value == saves(), 'Unstable saves')
    return value


def guard():
    require(not any(x['name'] == 'our adventuring guild.exe' for x in w.processes()), 'Game active')
    acf = GAME.parents[2]/'appmanifest_2026000.acf'
    t = token(acf)
    fields = dict(re.findall(r'"(\w+)"\s+"([^"]*)"', acf.read_text('utf8')))
    expect = dict(appid=APP, installdir=GAME.parent.name, StateFlags='4', buildid=BUILD,
                  TargetBuildID=BUILD, UpdateResult='0')
    require(all(fields[k] == v for k, v in expect.items()), 'Steam identity or state changed')
    for need, done in [('BytesToStage', 'BytesStaged'), ('BytesToDownload', 'BytesDownloaded')]:
        require(fields[need].isdigit() and fields[need] == fields[done], 'Steam update pending')
        expect.update({need: fields[need], done: fields[done]})
    for name in ('downloading', 'temp'):
        q = acf.parent/name/APP
        if os.path.lexists(q):
            require(not any(exact(q).iterdir()), 'Steam staging detected')
    require(token(acf) == t and exact(GAME.parent/'Our Adventuring Guild.exe').is_file(), 'Steam changed')
    tokens(GAME)
    return dict(gameClosed=True, steam=expect, steamUpdateDetected=False)


def exclusive(p):
    token(p)
    k = ct.WinDLL('kernel32', use_last_error=True)
    fn = k.CreateFileW
    fn.restype = ct.c_void_p
    h = fn(str(p), 0xc0010000, 0, None, 3, 0, None)  # existing, R/W/DELETE, share none
    if h == ct.c_void_p(-1).value:
        raise ct.WinError(ct.get_last_error())
    require(k.CloseHandle(ct.c_void_p(h)), 'CloseHandle')


def space():
    d, g = shutil.disk_usage(GAME).free, shutil.disk_usage(ROOT).free
    size = sum(token(p)[2] for p in SOURCE.values())
    require(d > max(3_000_000_000, 2*size + 512*1024**2) and g > max(4_000_000_000, 2*size + 512*1024**2),
            'Insufficient staging or recovery space')
    return dict(D=d, G=g, packageBytes=size)


def prior():
    cp = read(ROOT/'reports/checkpoint017/evidence.json')
    v = cp['verified']
    require(v['originalSHA256'] == A and v['originalSources'] == strings(BACK)
            and v['destination'] == str(GAME) and v['identitySHA256'] == CP, 'CP017 paths or pins')
    for i in ('069', '071'):
        folder = ROOT/('artifacts/task'+i)
        b = read(ROOT/('reports/task'+i)/'stageB.json')['result']
        m = read(folder/'recovery.json')
        require(b['status'] == 'ORIGINAL_A_VERIFIED' and b['installed'] == m['original'] == A and
                m['backup'] == strings(BACK) and m['destination'] == strings(LIVE) and
                digest(folder/'recovery.json') == b['manifest'], 'Previous recovery '+i)
        runs = [p for p in folder.iterdir() if p.name.startswith(('deploy-', 'restore-', 'safety-'))]
        require(len(runs) == 2 and any(str(p) == b['run'] for p in runs), 'Earlier operations '+i)
        for p in runs:
            require(digest(p/'readback.json') == read(p/'result.json')['readback'] ==
                    v['readbacks'][p.name], 'Unresolved operation '+p.name)
    h = read(ROOT/'reports/task071/handoff.json')
    require(h['currentInstallation'] == ORIGINAL and not h['installationOperationsPending'] and
            h['fullPackage'] == v['fullPackage'] and h['stageB'] == digest(ROOT/'reports/task071/stageB.json'),
            'Task071 handoff')
    return v


def initial():
    for p in (ROOT, ROOT/'artifacts', ROOT/'reports', ROOT/'scripts', GAME):
        exact(p)
    require(not any(os.path.lexists(p) for p in (WORK, REPORT)), 'Existing Task077, use status')
    require(not any(GAME.glob('*.tmp')), 'Unexpected staged files')
    health = guard()
    free = space()
    git = ['git', '-c', 'safe.directory=__WORK_VOLUME__/OAG-Workspace']
    require(subprocess.check_output(git+['rev-parse','HEAD']).decode().strip() == HEAD and
            subprocess.check_output(git+['log','-1','--format=%H','--','reports/checkpoint017/evidence.json']).decode().strip() == HEAD,
            'CP017 commit')
    v = prior()
    cp = hashes(paths(ROOT/'artifacts/task070/package'))
    require(cp == v['fullPackage'] and sig(cp) == CP, 'CP017 package')
    sources = verified_sources()
    require(read(ROOT/'reports/task076/build.json')['files'] == T, '076 build')
    snap = inspect()
    require(snap['installed'] == A, str(snap))
    for p in LIVE.values():
        exclusive(p)
    ss = stable_saves()
    require(health == guard() and tokens(GAME) == snap['tokens'], 'Live state changed')
    WORK.mkdir()
    REPORT.mkdir()
    with (WORK/'.gitignore').open('x') as f:
        f.write('*\n')
    record(REPORT/'initial.json', **snap, **health, **sources, free=free, saves=ss, exclusiveReadWriteDelete=True,
           CP017=cp, commit=HEAD, rules=digest(ROOT/'AGENTS.md'), priorVerified=['069','071'],
           humanOffline='Task077 instruction accepts Task076', runtime='RUNTIME_NOT_TESTED')
    print('INITIAL', snap['identity'], sig(cp), sig(sources['candidate']), ss['count'], free)


if __name__ == '__main__':
    require(sys.argv[1:] == ['initial'], 'initial only')
    initial()
