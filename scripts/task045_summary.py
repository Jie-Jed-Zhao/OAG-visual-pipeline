"""Reconstruct the original Task045 deployment report without writing history."""
import hashlib
import json
from task045_install import A, B, C, base, game, logs, pins, require, root, t

# Historical ReplaceFileW events have no shared run ID. Pin the exact successful
# batch from the first deployment, independent of subsequent checks and retries.
INDEX = root / 'reports/task046/batch.json'
INDEX_SHA256 = '119ddc31966dfee946d2a8266904d02e23cccf67f9f7cfcab92c367ba5d00c1b'


def verified(path, expected):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f'SHA-256 mismatch: {path}')
    return json.loads(raw)


def summarize(folder=base, index=INDEX):
    evidence = json.loads(index.read_bytes())
    canonical = json.dumps(evidence, sort_keys=True).encode()
    require(hashlib.sha256(canonical).hexdigest() == INDEX_SHA256, 'Wrong deployment index')
    for key, expected in pins.items():
        require(evidence[key+'.json'] == expected, f'Unexpected pin: {key}')
    records = {name: verified(folder/name, expected) for name, expected in evidence.items()}
    b, a, f = (records[k+'.json'] for k in ('build', 'audit', 'frames'))
    require(b['candidate'] == a['candidate'] == f['candidate'] == C and
            a['build'] == f['build'] == pins['build'] and b['original'] == A and
            b['parent'] == a['restored'] == B and b['undo'] == a['undo'] and
            b['targets'] == a['changed'], 'Candidate or audit binding mismatch')

    manifest = 'installation/recovery.json'
    m = records[manifest]
    proof = m['proof']
    require(proof['task'] == 'Task045' and (proof['A'], proof['B'], proof['C']) == (A, B, C)
            and m['partialAfter'] == 3 and m['full'] is True, 'Wrong rehearsal')
    r, = (v for k, v in records.items() if k.startswith('installation/readback-'))
    require(r['state'] == 'C' and r['installed'] == r['package'] == C and r['verifiedBackup'] == A
            and r['manifest'] == evidence[manifest] and r['proof'] == pins == proof['proof']
            and r['savesUnchanged'] and r['companion'] == proof['companion'] == t.prev.companions[0],
            'Wrong deployment readback')

    events = sorted((v for k, v in records.items()
                     if k.startswith(('installation/deploy29-', 'installation/restore29-'))),
                    key=lambda e: e['time_utc'])
    # Logs contain original target paths even when verifying an isolated copy.
    trial = logs/m['trial']
    sequence = []
    for target, count, reverse in [(trial, 3, True), (trial, 5, True), (game, 5, False)]:
        names = list(A)[:count]
        sequence.extend(('deploy29', target/n, A[n], C[n]) for n in names)
        if reverse:
            sequence.extend(('restore29', target/n, C[n], A[n]) for n in reversed(names))
    for e, (mode, target, before, after) in zip(events, sequence, strict=True):
        require(e['status'] == 'VERIFIED' and e['temporary_consumed'] and
                e['companion_sha256'] == r['companion'] and e['mode'] == mode and
                (e['target'], e['before_sha256'], e['after_sha256']) == (str(target), before, after),
                f'Unexpected event for {target}')
    require(events[15]['time_utc'] < m['utc'] < events[16]['time_utc'] < r['utc']
            and events[-1]['time_utc'] < r['utc'], 'Inconsistent deployment chronology')
    return dict(task='045', status='C deployed, Human runtime review pending', utc=r['utc'],
                A=A, B=B, C=C, installed=r['installed'], backup=r['verifiedBackup'], companion=r['companion'],
                history=b['history'], inputs=b['inputs'], blocks=b['blocks'], overlap=b['overlap'],
                checked=a['checked'], protected=a['protected'], changed=a['changed'], inverse=a['restored'],
                matchedFrames={k:list(v) for k,v in f['matches'].items()}, referencePortraits=len(f['controls']),
                trial=m['trial'], trialSequence=['A','3/5','A','C','A'], liveSequence=['A','C'],
                savesUnchanged=r['savesUnchanged'], evidence=evidence)


if __name__ == '__main__':
    print(json.dumps(summarize(), indent=2))
