"""Pinned Task045 A -> C. Restore only A/C files to A, independent of QA."""
import sys, uuid, shutil, json
from datetime import datetime,timezone
import task029_install as t
from task029_install import original as A, game, backup, require
root=t.w.ROOT
base=root/'artifacts/task045'
logs=base/'installation'
manifest=logs/'recovery.json'
C={
 'sharedassets1.assets.resS':'609125e2e0bf04283403ff3be2ac38fd561b3f6cdd65e06abce1dc037c1a6c97',
 'sharedassets2.assets.resS':'3d7d1f1d2d6602aa1640508f87f239f91f95647bdfef7128b851c32f93e97617',
 'sharedassets2.assets':'34d0d3c08340372a06d854b7dd3404b2a314d1cfa0905a1884fdc4e7032b1033',
 'sharedassets1.assets':'30e2634fbe8a107367c00c9759bf7a29035f30bb06d2896ca88548ac7c4e0349',
 'resources.assets.resS':'18d2077d2f4ca0d4efebf45825e93e8af41b7b190397b9f0e6f5a9683f9858a3'}
B=dict(C,**{'resources.assets.resS':'485cb398708a869ca9f8548ca5d3740019ddc750e586c24511f973596ec8fa77'})
pins={'build':'4de4ce0b213d72c569df24919175877fc81c7ec6add55986325fd8d5c918495d',
      'audit':'f65eb9cd84dc45dfe1584534430d072ca25d901428a2eb23066108ce2c25057a',
      'frames':'8bcfe50c6500f3496a16f5a186112b6dea9d9a3ccaa27313b537019ff20c7bbd'}
def now():return datetime.now(timezone.utc).isoformat()
def validate():
    import task045_build as b
    records={}
    for k,h in pins.items():
        p=base/(k+'.json')
        t.verify(p,h)
        records[k]=b.read(p)
        require(records[k]['candidate']==C,'Wrong candidate')
    x,y,z=(records[k] for k in pins)
    require(x['original']==A and x['parent']==B==y['restored']==b.B and
        x['history']==b.history() and x['undo']==y['undo']==b.digest(b.undo) and
        y['build']==pins['build']==z['build'] and x['targets']==y['changed'] and
        x['overlap']==0 and y['alphaUnchanged'] and y['protected']==120 and
        [len(z['matches'][k]) for k in ('task043_render','task044_render')]==[7,12],'QA failed')
    t.check(t.pkg,C)
    require(t.prev.savehash()==x['saves'],'Save snapshot changed')
    return dict(task='Task045',A=A,B=B,C=C,proof=pins,companion=t.prev.companions[0],
                backup=str(backup.relative_to(root)),package=str(t.pkg.relative_to(root)))
def main(mode):
    t.closed()
    t.candidate=C
    t.pkg=base/'package'
    t.logs=logs
    for p in (game,backup,logs,manifest):t.w.no_reparse(p)
    live=t.state(game)
    print('A' if live==A else 'B' if live==B else 'C' if live==C else 'mixed/unknown',flush=True)
    t.check(backup,A)
    if mode=='restore':
        t.restore(game)
        print('Verified A')
        return
    if mode=='check':
        require(live==C,'Not C')
        t.check(t.pkg,C)
        data=dict(utc=now(),state='C',installed=live,package=C,verifiedBackup=A,
                  companion=t.w.digest(t.companion),proof=pins,manifest=t.w.digest(manifest),
                  savesUnchanged=t.prev.savehash()==json.loads((base/'build.json').read_text())['saves'])
        with (logs/('readback-'+uuid.uuid4().hex+'.json')).open('x') as f:json.dump(data,f,indent=2)
        print(data)
        return
    require(live==A,'Expected original A')
    proof=validate()
    if mode=='prepare':
        require(not manifest.exists(),'Already prepared')
        logs.mkdir(parents=True,exist_ok=True)
        trial=logs/('trial-'+uuid.uuid4().hex)
        trial.mkdir()
        for n in A:
            require((backup/n).stat().st_size==(t.pkg/n).stat().st_size,'File size')
            with (backup/n).open('rb') as f,(trial/n).open('xb') as g:shutil.copyfileobj(f,g)
        try:t.deploy(trial,True)
        except InterruptedError as e:require(str(e)=='partial29','Unexpected interruption')
        else:raise RuntimeError('Missing interruption')
        require(t.state(trial)==A,'Partial recovery')
        t.deploy(trial)
        require(t.state(trial)==C,'Trial install')
        t.restore(trial)
        require(t.state(trial)==A==t.state(game),'Recovery or live mismatch')
        t.check(backup,A)
        pending=logs/(uuid.uuid4().hex+'.tmp')
        with pending.open('x') as f:json.dump(dict(utc=now(),trial=trial.name,partialAfter=3,full=True,proof=proof),f,indent=2)
        pending.rename(manifest)
        print('Prepared',trial.name)
    elif mode=='deploy':
        m=json.loads(manifest.read_text())
        require(m['proof']==proof and m['partialAfter']==3 and m['full'] is True,'Trial binding')
        require(m['trial']=='trial-'+uuid.UUID(m['trial'][6:]).hex,'Trial path')
        t.check(logs/m['trial'],A)
        t.deploy(game)
    else:raise ValueError(mode)
if __name__=='__main__':main(sys.argv[1])
