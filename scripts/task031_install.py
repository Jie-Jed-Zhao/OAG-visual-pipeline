"""Joint portrait/battle package. Fixed targets, no game launch or save writes."""
import json, sys, shutil, uuid
from datetime import datetime, timezone
import task029_install as t

root=t.w.ROOT
art=root/'artifacts/task031'
logs=art/'installation'
pkg=root/'artifacts/task030/package'
backup=t.backup  # Task029 untouched originals, never the CP010 static candidate
trial=logs/'rehearsal'
manifest=logs/'recovery.json'
original=t.original.copy()
require=t.require

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def record(label, hashes):
    data=dict(task='Task031',utc=datetime.now(timezone.utc).isoformat(),gameClosed=True,files=hashes)
    f=logs/(label+'-'+uuid.uuid4().hex+'.json')
    f.write_text(json.dumps(data,indent=2))
    print(f.name,flush=True)

def prepare():
    require(t.state(t.game)==original,'Installation baseline mismatch')
    cp=read(root/'reports/checkpoint010/evidence.json')
    a=read(root/'artifacts/task029/acceptance.json')
    require(original==cp['installedOriginalSHA256']==a['installedOriginalSHA256'],'Original hash disagreement')
    t.check(backup,original)
    print('Game closed. Installation and backup: 5/5 originals.',flush=True)
    audit=read(pkg.parent/'audit.json')['files']
    verify=read(pkg.parent/'verification.json')
    poses=read(pkg.parent/'poses.json')
    require(verify['cp010StaticPixelMatch'] and len(verify['changed'])==58 and
            len(poses['layers'])==5 and len(poses['tints'])==4,'Missing reload evidence')
    parent=cp['retainedCandidateSHA256']
    require({n:v['recoveredParent'] for n,v in audit.items()}==parent,'Unexpected parent')
    t.candidate={n:v['package'] for n,v in audit.items()}
    expected=parent.copy()
    for key,n in [('R','resources.assets.resS'),('S2','sharedassets2.assets.resS')]:
        r=verify['hashes'][key]
        require(r['original']==parent[n] and r['reverted'],'Unexpected delta base')
        expected[n]=r['candidate']
    require(t.candidate==expected and all(expected[n]!=original[n] for n in original),'Unexpected package')
    t.check(pkg,expected)
    trial.mkdir(parents=True,exist_ok=True)
    for n,h in original.items():
        t.w.no_reparse(trial/n)
        if not (trial/n).exists():shutil.copyfile(backup/n,trial/n)
        t.verify(trial/n,h)
    print('Joint package verified. Starting trial.',flush=True)
    mixed=original.copy()
    try:
        for n in list(original)[:3]:
            t.swap(trial,n)
            mixed[n]=expected[n]
        require(t.state(trial)==mixed,'Partial deployment mismatch')
        record('partial',mixed)
        raise InterruptedError('Task031 planned interruption')
    except InterruptedError as e:
        require(str(e)=='Task031 planned interruption','Unexpected interruption')
    finally:
        t.restore(trial)
    record('partial-restored',t.state(trial))
    t.deploy(trial)
    record('full',t.state(trial))
    t.restore(trial)
    record('full-restored',t.state(trial))
    require(t.state(t.game)==original,'Live files changed during rehearsal')
    data=dict(task='Task031',original=original,candidate=expected,backup='artifacts/task029/installation/original',
              package='artifacts/task030/package',partial=mixed,fullRestore=True,companion=t.prev.companions[0])
    manifest.write_text(json.dumps(data,indent=2))
    print('Partial and complete recovery passed. Live installation original.',flush=True)

def main(mode):
    t.closed()
    for path in [t.game,art,logs,trial,pkg,backup,manifest]:t.w.no_reparse(path)
    t.logs=logs
    t.pkg=pkg
    if mode=='prepare':
        art.mkdir(exist_ok=True)
        if not (art/'.gitignore').exists():(art/'.gitignore').write_text('*\n')
        prepare()
        return
    m=read(manifest)
    t.candidate=m['candidate']
    require(m['task']=='Task031' and m['original']==original and set(t.candidate)==set(original)
            and m['fullRestore'] and sum(m['partial'][k]!=original[k] for k in original)==3,'Wrong manifest')
    if mode=='restore':
        t.restore(t.game)
    elif mode=='deploy':
        require(t.candidate=={n:r['package'] for n,r in read(pkg.parent/'audit.json')['files'].items()},'Candidate mismatch')
        before=t.state(t.game)
        require(before==original,'Expected original installation')
        record('before',before)
        t.deploy(t.game)
        try:
            live=t.state(t.game)
            require(live==t.candidate,'On-disk verification failed')
            record('deployed',live)
        except BaseException:
            t.restore(t.game)
            raise
        print('Verified 5/5 installed candidate files.')
        return
    else:require(mode=='check','Use prepare, deploy, check or restore')
    live=t.state(t.game)
    record(mode,live)
    print('Original' if live==original else 'Joint candidate' if live==t.candidate else 'Mixed or unknown')

if __name__=='__main__':main(sys.argv[1])
