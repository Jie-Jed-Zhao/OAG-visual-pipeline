"""Task041: fixed Task037 -> Task040 transition. Restore always goes to vanilla."""
import sys,json,shutil,uuid
from datetime import datetime,timezone
from task037_install import t,root,read,original,backup,require
import task042_evidence as qa

art=root/'artifacts/task041'
logs=art/'installation'
manifest=logs/'recovery.json'
pkg=root/'artifacts/task040/package'
oldpkg=root/'artifacts/task036/package'
def get(i,n='build'):
    return read(root/f'artifacts/task{i:03}/{n}.json')
def column(b,key):
    return {n:v[key] for n,v in b['files'].items()}
def save(path,value):
    with path.open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
def log(label,files):
    try:save(logs/(label+'-'+uuid.uuid4().hex+'.json'),dict(utc=datetime.now(timezone.utc).isoformat(),files=files))
    except OSError as exc:t.w.warn_io(label+' log failed',exc)
    try:print(label,flush=True)
    except (OSError,ValueError) as exc:t.w.warn_io(label+' console failed',exc)
def lineage(old,new):
    cp=read(root/'reports/checkpoint012/evidence.json')
    b=get(37,'batch');a=get(36,'audit');x=get(39);y=get(40)
    run=qa.current()
    evidence={}
    require(column(y,'candidate')==new and set(new)==set(old)==set(original),'Candidate changed')
    require(cp['originalSHA256']==original and cp['jointSHA256']==b['cp012']==a['reconstructed']==column(get(36),'before'),'CP012')
    require(b['candidate']==old and b['batch']==get(35)['batch']==get(36)['batch'] and
            len(b['retained'])==9 and len(b['revised'])==8 and len(a['qMatches'])==26,'batch')
    for i,parent in [(39,old),(40,column(x,'candidate'))]:
        z=get(i)
        folder=root/f'artifacts/task{i:03}'
        expected=column(z,'candidate')
        require(column(z,'before')==column(z,'restored')==parent and set(expected)==set(original),'parent')
        t.check(folder/'package',expected)
        for j,kind in qa.JOBS:
            if i==j:evidence[i,kind]=qa.evidence(folder,expected,parent,kind,run)
        require(len(evidence[i,'combat']['matches'])==26 and evidence[i,'combat']['H31B03']==[1,5,3],'combat')
    r=evidence[40,'review']
    require(evidence[39,'review']['S2:1159']<20,'B03')
    require(x['shifts']=={'S2:1159':[-18,-21],'S2:1952':[-2,-3]} and set(x['recipe'])=={'M3','M5','M6','F2','F10'},'039')
    require(evidence[39,'audit']['restored']==old and evidence[40,'isolate']['restored']==column(x,'candidate'),'undo')
    require(y['targets']==['S1:2423','S2:1952'] and 'S2:1159' in r['protected'] and len(r['protected'])==120 and
            r['039']['female']==r['040']['female'] and all(v==[0]*5 for v in r['040']['mouth'].values()),'040')
    require({n for n in new if old[n]!=new[n]}=={'sharedassets2.assets','sharedassets1.assets.resS','sharedassets2.assets.resS'},'scope')
    pictures={n:evidence[40,'isolate' if n=='split' else 'review']['binding']['images'][n] for n in qa.VISUALS}
    require(pictures=={n:t.w.digest(pkg.parent/(n+'.png')) for n in qa.VISUALS},'Reviewed images differ')
    return dict(batch=b['batch'],cp012=b['cp012'],task039=column(x,'candidate'),shifts=x['shifts'],targets=y['targets'],
                B03=r['protected']['S2:1159'],review=pictures,evidenceRun=run.name)

def restore(folder):
    live=t.state(folder)
    require(all(live[n] in (old[n],new[n],original[n]) for n in original),'Unknown files; stop')
    t.candidate=live
    t.restore(folder)
    t.candidate=new
    log('original' if folder==t.game else 'trial-original',t.state(folder))

def transition(folder,interrupt=False):
    require(t.state(folder)==old,'Expected Task037')
    t.check(backup,original);t.check(pkg,new)
    try:
        for n in original:
            if old[n]==new[n]:continue
            w=t.w
            w.TARGET=folder/n;w.ASSETS=t.companion;w.COMPANION=t.prev.companions[0];w.GAME=folder
            w.SIZE=(backup/n).stat().st_size;w.closed=t.closed;w.REP=logs
            w.replace(pkg/n,old[n],new[n],'deploy41')
            if interrupt:
                mixed=t.state(folder)
                require(mixed==dict(old,**{n:new[n]}),'Partial mismatch')
                log('partial',mixed)
                raise InterruptedError('trial41')
        live=t.state(folder)
        require(live==new,'Final mismatch')
        log('deployed' if folder==t.game else 'trial-full',live)
    except BaseException:
        restore(folder)
        raise

def rehearse():
    trial=logs/('rehearsal-'+uuid.uuid4().hex)
    t.w.no_reparse(trial)
    trial.mkdir()
    for interrupt in (True,False):
        for n in original:
            t.w.no_reparse(trial/n)
            require((backup/n).stat().st_size==(pkg/n).stat().st_size,'Size mismatch')
            if not interrupt:t.verify(trial/n,original[n])
            shutil.copyfile(oldpkg/n,trial/n)
        if interrupt:
            try:transition(trial,True)
            except InterruptedError as ex:require(str(ex)=='trial41','Unexpected failure')
            else:raise RuntimeError('No interruption')
        else:
            transition(trial)
            restore(trial)
        require(t.state(trial)==original,'Trial recovery failed')
    return trial.name

if __name__=='__main__':
    mode=sys.argv[1];t.closed()
    for p in (t.game,art,logs,manifest,backup,pkg,oldpkg):t.w.no_reparse(p)
    t.logs=logs;t.pkg=pkg
    if mode=='prepare':
        old=column(get(36),'candidate');new=column(get(40),'candidate')
        m=get(37,'installation/recovery')
        require(not manifest.exists() and m['original']==original and m['candidate']==old==t.state(t.game),'Baseline mismatch')
        t.check(backup,original);t.check(oldpkg,old)
        proof=lineage(old,new)
        logs.mkdir(parents=True,exist_ok=True)
        if not (art/'.gitignore').exists():(art/'.gitignore').write_text('*\n')
        log('before',old)
        trial=rehearse()
        require(t.state(t.game)==old,'Live installation changed')
        pending=logs/('pending-'+uuid.uuid4().hex+'.json')
        save(pending,dict(task='Task041',trial=trial,original=original,previous=old,candidate=new,backup='artifacts/task029/installation/original',
            package='artifacts/task040/package',companion=t.prev.companions[0],partialRestore=True,fullRestore=True,proof=proof))
        pending.rename(manifest)  # Windows rename rejects existing destinations
        print('Prepared')
    else:
        m=read(manifest);old=m['previous'];new=m['candidate']
        require(m['task']=='Task041' and m['original']==original and set(old)==set(new)==set(original)
                and m['partialRestore'] and m['fullRestore'] and m['companion']==t.prev.companions[0],'Manifest')
        if mode=='restore':restore(t.game)
        elif mode=='deploy':
            require(new==column(get(40),'candidate') and old==get(37,'installation/recovery')['candidate'],'Wrong version')
            require(lineage(old,new)['review']==m['proof']['review'],'Visual evidence changed')
            transition(t.game)
        elif mode=='check':
            live=t.state(t.game);log('check',live)
            print('Task041' if live==new else 'Task037' if live==old else 'Original' if live==original else 'Mixed/unknown',live)
        else:raise ValueError(mode)
