"""Read-only CP014 preflight. Emit JSON on stdout, never append installation logs."""
import hashlib
import json
from task045_build import cp, digest, history, read, root, undo
from task045_install import A, B, C, backup, base, game, now, pins, require, t
from task045_summary import summarize


def snapshot():
    live = t.state(game)
    require(live == C, 'Unexpected installation')
    t.check(backup, A)
    t.check(base/'package', C)
    for key, expected in pins.items():
        t.verify(base/(key+'.json'), expected)
    build = read(base/'build.json')
    require(build['history'] == history() and build['candidate'] == C and
            build['parent'] == B and build['original'] == A, 'History mismatch')
    t.verify(undo, build['undo'])
    art = root/'artifacts'
    for name, expected in cp['qaRecordsSHA256'].items():
        t.verify(art/'task042'/cp['qaRun']/name/'bound.json', expected)
    t.verify(art/'task041/installation/recovery.json', cp['manifestSHA256'])
    for name, expected in cp['reviewSHA256'].items():
        t.verify(art/'task040'/(name+'.png'), expected)
    probe = art/'task028'
    protected = {p.relative_to(probe).as_posix(): digest(p)
                 for p in probe.rglob('*') if p.is_file()}
    for name, record in read(probe/'verification.json')['files'].items():
        require(protected['package/'+name] == record['candidate'] and
                protected[name+'.undo'] == record['undo'], name)
    summary = root/'reports/task045/summary.json'
    rebuilt = summarize()
    require(rebuilt == read(summary), 'Deployment report differs from bound evidence')
    records = rebuilt['evidence']
    t.closed()
    return dict(utc=now(), installed=live, backup=A, companion=t.prev.companions[0],
                history=build['history'], candidate=C, undo=build['undo'],
                task028Files=len(protected), task028SHA256=hashlib.sha256(
                    json.dumps(protected, sort_keys=True).encode()).hexdigest(),
                task045Evidence=len(records), task045Summary=digest(summary),
                cp013QA=len(cp['qaRecordsSHA256']), cp013Images=len(cp['reviewSHA256']))


if __name__ == '__main__':
    print(json.dumps(snapshot()))
