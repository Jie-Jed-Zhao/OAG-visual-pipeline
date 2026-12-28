"""One-time release of the fourteen r01 bulk fixture copies after delivery."""
import importlib.util
import json
from pathlib import Path
import sys

src=Path(r'__WORK_VOLUME__\OAG-Workspace\scripts\task087')
if Path(__file__).resolve(strict=True)!=src/'retire.py' or len(sys.argv)!=1:
    raise RuntimeError('r01 only')
spec=importlib.util.spec_from_file_location('deliver',src/'deliver.py')
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
b,check=d.b,d.check


def main():
    proof='b21398dcc583db608db7aff5ba79ae5db085b07cfe8f51e6cd9dc3ead612f68c'
    receipt=b.REPORT/'delivery.json'
    log=b.REPORT/'r01-full.jsonl'
    check(b.sha(receipt)==proof,receipt)
    final=d.read(receipt)
    check(final['status']=='PORTABLE_READY' and final['run']=='r01' and
          b.sha(log)==final['tests']['full'],log)
    rows=[json.loads(line) for line in log.read_bytes().splitlines()]
    check(rows[-1]['event']=='PASS' and b.sha(log)==final['tests']['full'],log)
    events={r['event']:r for r in rows}
    libs=[r for r in rows if r['event']=='contained']
    base=b.safe(b.OUT/'r01')
    check(b.setup('r01')==base and len(libs)==2,base)
    full=b.safe(base/'full')
    reserved={tuple(v[:2]) for v in events['inputs']['files'].values()}
    reserved.update(tuple(v[:2]) for v in final['inventory']['ids'].values())
    plan={}

    def include(p,ident,sha):
        t=b.token(p)
        check(p.is_relative_to(full) and p.resolve(strict=True)==p and t[:2]==tuple(ident)
              and t[:2] not in reserved and b.sha(p)==sha and b.token(p)==t,p)
        reserved.add(t[:2])
        plan[p]=(t,sha)

    for i,(name,k,case) in enumerate([('Library1','T','L1-repeat'),('第二 库','A','L2-uninstall')]):
        pkg,data=d.check_lib(base,libs[i],name)
        op=events[case]
        check(not op['exitCode'] and not op['staging'] and op['dataSHA256']==b.PINS[k],case)
        for n,file_id in zip(b.NAMES,op['fileIDs'],strict=True):
            include(data/n,file_id,events['inputs']['expected'][k][n])
        if i==1:
            for n in ('A.pack','T.pack'):
                tag=libs[1]['inventory']['ids'][n]
                check(list(b.token(pkg/n))==tag,n)
                include(pkg/n,tag[:2],final['inventory']['sha256'][n])
    size=sum(v[0][2] for v in plan.values())
    check(len(plan)==14 and size==4*b.SIZE+2048 and b.sha(receipt)==proof,'plan')
    record=b.records('r01-retire')
    record('verified',script=b.sha(src/'retire.py'),delivery=proof,files={
        str(p.relative_to(full)):dict(token=t,sha256=h) for p,(t,h) in plan.items()})
    for p,(t,h) in plan.items():
        check(b.token(p)==t and p.resolve(strict=True)==p and p.is_relative_to(full),p)
        p.unlink()
        check(d.absent(p),p)
        record('retired',file=str(p.relative_to(full)),bytes=t[2])
    record('PASS',removedCopies=len(plan),bytes=size)


if __name__=='__main__':
    main()
