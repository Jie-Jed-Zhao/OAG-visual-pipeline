"""CP017 read-only verification. Run with project Python -B from the workspace."""
import hashlib
import json
from pathlib import Path as P

if not __debug__:
    raise RuntimeError("Assertions required")

parent = 'fddfb318183a0ac4dcbad9d7975c30fa378f8c66'
pin = '1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11'
package = 'artifacts/task070/package'
game = P(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
evidence = P('reports/checkpoint017/evidence.json')


def read(path):
    return json.loads(P(path).read_bytes())


def sha(path):
    with P(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def identity(table):
    return hashlib.sha256(json.dumps(table, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check(folder, table):
    for name, expected in table.items():
        path = P(folder) / name
        assert sha(path) == expected, path


def verify():
    cp = read('reports/checkpoint016/evidence.json')
    h = read('reports/task071/handoff.json')
    s = read('reports/task070/summary.json')
    cv = read('reports/task070/coverage.json')
    T = s['fullPackage']
    A = dict(cp['originalSHA256'], **{'resources.assets': cp['companionSHA256']})
    assert len(T) == 6 and T.keys() == A.keys()
    assert s['package'] == package and P(h['freezeCandidate']) == P(package).resolve()
    assert h['head'] == parent and not h['installationOperationsPending']
    assert T == h['fullPackage'] == cv['fullPackage'] == s['candidate']
    assert pin == identity(T) == h['identity'] == s['identitySHA256']
    assert h['summary070'] == sha('reports/task070/summary.json')
    assert identity(A) == h['currentInstallation'] == '829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'
    assert {p.name for p in P(package).iterdir()} == T.keys()
    check(package, T)
    print('Task070 6/6', pin, flush=True)
    m = read('artifacts/task071/recovery.json')
    assert m['candidate'] == T and m['original'] == A
    check(game, A)
    for n, val in A.items():
        source = P('artifacts/task069/original' if n == 'resources.assets' else 'artifacts/task029/installation/original') / n
        assert P(m['destination'][n]) == game / n and source.resolve() == P(m['backup'][n])
        assert source.stat().st_nlink == 1 and not source.samefile(game / n) and sha(source) == val, n
    print('Installation A 6/6, original sources 6/6', flush=True)
    check('.', s['SHA256'])
    audit = read('artifacts/task070/audit.json')
    assert audit['candidate'] == T and audit['checked'] == len(audit['fingerprints']) == 2693
    assert audit['battle'] == 340 and not audit['changedBattle']
    assert audit['actual'] == sorted(cv['separateBaldState']['sprites']) == ['S1:1556', 'S1:1751', 'S1:2171']
    assert cv['separateBaldState']['selection']['alternate'] == ['S2:7526']
    assert cv['totals']['general'] == '98/98' and cv['inventory'] == read('reports/task068/coverage.json')['inventory']
    assert {k: len(set(v)) for k, v in cv['inventory'].items()} == dict(MF=14, FF=14, MH=27, FH=29, MB=14)
    log = P('reports/task070/regression.txt').read_bytes()
    assert b'Ran 18 tests' in log and log.rstrip().endswith(b'OK')
    rc = read('artifacts/task070/recovery.json')
    assert rc['candidate'] == T and rc['companion064toOriginal'] == A['resources.assets']
    assert rc['stages']['CP016'] == cp['task052r2SHA256']
    assert rc['stages']['068'] == s['parent']
    check('artifacts/task052/r2/package', cp['task052r2SHA256'])
    check('.', rc['manifests'])
    dirs = ['070', '068', '067/r3', '065', '064', '063', '062', '059', '058/r3', '055']
    chain = [x.replace('/', '') for x in dirs] + ['CP016']
    assert list(rc['stages']) == chain[1:]
    undo = {}
    current = T
    for i, tag in enumerate(dirs):
        folder = P('artifacts/task' + tag)
        assert (folder/'build.json').as_posix() in rc['manifests']
        build = read(folder/'build.json')
        prior = rc['stages'][chain[i+1]]
        assert len(prior) == (6 if i < 4 else 5)
        entries = build['files'].copy()
        expected = prior.copy()
        if tag == '064':
            entries['resources.assets'] = build['companion']
            expected['resources.assets'] = A['resources.assets']
            assert build['companion']['ranges'] == 8
        assert current.keys() == entries.keys() == expected.keys()
        for name, rec in entries.items():
            assert (folder/'package'/name).is_file()
            assert current[name] == rec['candidate'] and rec['restored'] == rec['before'] == expected[name]
            if 'undo' in rec:
                undo[(folder/(name+'.undo')).as_posix()] = rec['undo']
            else:
                assert current[name] == expected[name]
        current = prior
    check('.', undo)
    print('Reverse manifests 10/10, undo files', len(undo), flush=True)
    history = {}
    for tag, target in [('069', s['parent']), ('071', T)]:
        folder = P('reports/task'+tag)
        stage = read(folder/'stageB.json')
        deploy = read(folder/'stageA.json')
        restore = stage['result']
        assert deploy['status'] == 'STAGE_A_VERIFIED' and restore['status'] == 'ORIGINAL_A_VERIFIED'
        for result, start, goal in [(deploy, A, target), (restore, target, A)]:
            run = P(result['run'])
            assert run.parent == (P('artifacts') / ('task'+tag)).resolve()
            assert sha(run/'readback.json') == result['readback']
            assert sha(run.parent/'recovery.json') == result['manifest']
            rb = read(run/'readback.json')
            pf = read(run/'preflight.json')
            assert pf['installed'] == start and rb['installed'] == result['installed'] == goal
            assert rb['backup'] == A and rb['pid'] == result['readerPID'] != result['parentPID']
            assert rb['savesUnchanged'] and pf['saves'] == rb['saves']
            # The run result and the report were timestamped on separate writes.
            actual = read(run/'result.json')
            assert actual == dict(result, utc=actual['utc'])
            history[run.name] = result['readback']
        if tag == '071':
            acc = read(folder/'runtime-acceptance.json')
            assert acc == stage['runtime'] == h['runtimeAcceptance'] and acc['result'] == 'PASS'
            assert acc['candidate'] == pin and acc['stageA'] == sha(folder/'stageA.json')
            assert h['stageB'] == sha(folder/'stageB.json')
            assert stage['saveBefore'] == stage['saveAfter'] == rb['saves']
            prev = read(folder/'stageA-handoff.json')
            check(deploy['run'], prev['operation'])
            check('scripts', prev['scripts'])
            check(restore['run'], stage['operation'])
    return dict(parent=parent, package=package, fullPackage=T, identitySHA256=pin,
                originalSHA256=A, originalIdentity=identity(A), originalSources=m['backup'],
                destination=str(game), inventory=cv['inventory'], coverage=cv['totals'],
                bald=cv['separateBaldState']['sprites'], reverse=chain, undoSHA256=undo,
                buildSHA256=rc['manifests'], readbacks=history)


if __name__ == '__main__':
    e = read(evidence)
    assert e['checkpoint'] == 'CP017' and e['human']['verdict'] == 'PASS'
    check('.', e['reportsSHA256'])
    assert verify() == e['verified']
    print('CP017 verified: 98/98 plus dedicated male bald state')
