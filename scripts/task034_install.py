"""Joint portrait/battle package. Fixed targets, no game launch or save writes."""
import json, sys, shutil, uuid
from datetime import datetime, timezone
import task029_install as t

root=t.w.ROOT
art=root/'artifacts/task034'
logs=art/'installation'
pkg=root/'artifacts/task034/package'
backup=t.backup  # Task029 untouched originals, never the CP010 static candidate
trial=logs/'rehearsal'
manifest=logs/'recovery.json'
original=t.original.copy()
require=t.require

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def record(label, hashes):
    data=dict(task='Task034',utc=datetime.now(timezone.utc).isoformat(),gameClosed=True,files=hashes)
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
    audit=read(art/'audit.json')
    prior=read(root/'artifacts/task033/build.json')
    base={n:v['candidate'] for n,v in prior['files'].items()}
    require(audit['task']=='Task034' and audit['parent']==base and audit['original']==original,'Baseline mismatch')
    require(len(audit['male'])==len(audit['femaleFace01'])==5 and len(audit['changes'])==8 and audit['alphaUnchanged'],'Missing reload evidence')
    expected=audit['candidate']
    require(set(expected)==set(original) and all(expected[n]!=original[n] for n in original),'Incomplete package')
    require([n for n in expected if expected[n]!=base[n]]==['resources.assets.resS'],'Unexpected change')
    t.candidate=expected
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
        raise InterruptedError('Task034 planned interruption')
    except InterruptedError as e:
        require(str(e)=='Task034 planned interruption','Unexpected interruption')
    finally:
        t.restore(trial)
    record('partial-restored',t.state(trial))
    t.deploy(trial)
    record('full',t.state(trial))
    t.restore(trial)
    record('full-restored',t.state(trial))
    require(t.state(t.game)==original,'Live files changed during rehearsal')
    data=dict(task='Task034',original=original,candidate=expected,backup='artifacts/task029/installation/original',
              package='artifacts/task034/package',partial=mixed,fullRestore=True,companion=t.prev.companions[0])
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
    require(m['task']=='Task034' and m['original']==original and set(t.candidate)==set(original)
            and m['fullRestore'] and sum(m['partial'][k]!=original[k] for k in original)==3,'Wrong manifest')
    if mode=='restore':
        t.restore(t.game)
    elif mode=='deploy':
        require(t.candidate==read(art/'audit.json')['candidate'],'Candidate mismatch')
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
