"""Move the verified five regular files on one volume. Never launch a candidate."""
import ctypes
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
FINAL=Path('__WORK_VOLUME__/OAG-Portable')
SRC=ROOT/'scripts/task087'
if (os.name!='nt' or not sys.dont_write_bytecode or sys.flags.optimize or
    ctypes.windll.shell32.IsUserAnAdmin() or Path.cwd()!=ROOT or
    Path(__file__).resolve(strict=True)!=SRC/'deliver.py'):
    raise RuntimeError('Use normal user, project Python -B from the project root')
spec=importlib.util.spec_from_file_location('build',SRC/'build.py')
b=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
check=b.check
verify=b.module('verify.py')
identity=verify.identity


def absent(p):
    try:
        p.lstat()
    except FileNotFoundError:
        return True
    return False


def write(p,record):
    return b.put(p,(json.dumps(record,ensure_ascii=False,indent=2)+'\n').encode())


def read(p):
    before=b.token(p)
    value=json.loads(p.read_bytes())
    check(b.token(p)==before,p)
    return value


def evidence(run):
    src,meta,expected,_=b.inputs()
    code=b.sources()
    old=b.predecessors()
    hashes={}
    for mode in ('small','full'):
        p=b.REPORT/f'{run}-{mode}.jsonl'
        hashes[mode]=b.sha(p)
        rows=[json.loads(row) for row in p.read_bytes().splitlines()]
        check(rows[-1]['event']=='PASS' and rows[-2]['event']=='isolation-pass' and
              rows[0]['run']==run and rows[0]['mode']==mode and rows[0]['sources']==code
              and rows[0]['previous']==old and rows[1]['files']==b.metadata(meta),p)
        cases={r['event']:r for r in rows}
        check(not any(r['event']=='STOP' for r in rows),p)
        for label,k in [('L1-install','T'),('L1-repeat','T'),('L2-pristine-uninstall','A'),
                        ('L2-install','T'),('L2-uninstall','A')]:
            op=cases[label]
            check(not op['exitCode'] and not op['staging'] and op['otherLibraryUnchanged'] and
                  op['sentinelsUnchanged'] and op['files']==6 and op['goal']==k and
                  op['dataSHA256']==b.sig(cases['compiled-map']['pins'][k]),label)
        check(not cases['L2-pristine-uninstall']['hasT'] and
              cases['L1-repeat']['sameTargetHashesAndIDs'] and cases['clean-libraries']['noState'],p)
        if mode=='small':
            for label in ('wrong-placement','wrong-build','missing-A-before-install',
                          'missing-A-before-uninstall','bad-A-before-install',
                          'bad-T-before-install','unowned-mix','unknown-file','foreign-partial'):
                check(cases[label]['exitCode'] in range(11,20) and
                      cases[label]['sameTargetHashesAndIDs'],label)
            check(cases['copied-history']['preserved'] and cases['removed-history']['noState']
                  and cases['interrupted-local-swap']['exitCode']==90 and cases['foreign-preserved']
                  and cases['local-recovery']['goal']=='A','local vs foreign')
    libs=[row for row in rows if row['event']=='contained']
    check(len(libs)==2 and cases['compiled-map']['pins']==expected,'full build')
    inventory=libs[0]['inventory']
    check(inventory['sha256']==libs[1]['inventory']['sha256']==cases['isolation-pass']['packageHashes']
          and inventory['aggregate']==b.PINS,'content drift')
    for exe in ('Install.exe','Uninstall.exe'):
        image,=[r for r in rows if r['event']=='checked-pe' and r['name']==exe]
        check(image['sha256']==inventory['sha256'][exe] and not image['driveLiterals']
              and not image['testOnlyMarkers'],exe)
    return dict(run=run,head=b.CP,sourceHashes=dict(code,**{'deliver.py':b.sha(SRC/'deliver.py')}),
                tests=hashes,inventory=inventory,totalBytes=sum(inventory['sizes'].values()),
                realInstallation='NOT_RUN',finalExecutions=0),expected,libs,meta,cases


def check_lib(base,info,name):
    root=base/'full'/name
    pkg=root/'OAG-Portable'
    check(str(root)==info['root'] and identity(root,True)[:2]==info['libraryID']
          and identity(pkg,True)[:2]==info['toolsID'],root)
    data=root/'steamapps/common/Our Adventurer Guild/Our Adventuring Guild_Data'
    check(identity(data,True)[:2]==info['dataID'] and absent(pkg/'State/Active.bin')
          and not any(p.name.lower().endswith('.tmp') for p in data.iterdir()),'unfinished operation')
    return pkg,data


def stage(base,run,local,record):
    details,expected,libs,meta,cases=evidence(run)
    inv=details['inventory']
    record('accepted',**details)
    check(absent(local.parent) and absent(b.REPORT/(run+'-stage.json')),local)
    originals={v[:2] for v in meta.values()}
    for info,name in zip(libs,('Library1','第二 库')):
        pkg,data=check_lib(base,info,name)
        for n,token in info['inventory']['ids'].items():
            check(identity(pkg/n)==token and tuple(token[:2]) not in originals,n)
            originals.add(tuple(token[:2]))
    pkg,_=check_lib(base,libs[0],'Library1')
    for n in ('Install.exe','Uninstall.exe'):
        check(b.inspect(pkg/n,expected,False)['sha256']==inv['sha256'][n],n)
    b.folder(local.parent)
    b.folder(local)
    owner=identity(local,True)[:2]
    record('new-directory',path=str(local),owner=owner)
    # Only the pristine five files, never runtime State. All data is already on G.
    for n in verify.FILES:
        a,z=pkg/n,local/n
        check(a.parent==base/'full/Library1/OAG-Portable' and identity(a)==inv['ids'][n]
              and identity(local,True)[:2]==owner and absent(z) and owner[0]==identity(a)[0],a)
        a.rename(z)
        check(absent(a) and identity(z)==inv['ids'][n],z)
        record('moved',name=n)
    check(verify.inspect_folder(local,expected)==inv,'staging mismatch')
    check(all(b.token(p)==v for p,v in meta.items()),'source drift')
    details.update(status='STAGED_ONLY',path=str(local),directoryID=owner)
    write(b.REPORT/(run+'-stage.json'),details)
    record('STAGED_ONLY',path=str(local),owner=owner)


def publish(base,run,local,record):
    staged=read(b.REPORT/(run+'-stage.json'))
    details,expected,libs,meta,cases=evidence(run)
    check(staged==dict(details,status='STAGED_ONLY',path=str(local),directoryID=staged['directoryID']),
          'staged evidence drift')
    inv=details['inventory']
    owner=staged['directoryID']
    tmp=FINAL.parent/('OAG-Portable.task087-'+run)
    check(absent(tmp) and absent(FINAL) and absent(b.REPORT/'delivery.json'),'existing delivery')
    check(identity(FINAL.parent,True)[0]==owner[0] and identity(local,True)[:2]==owner
          and verify.inspect_folder(local,expected)==inv,'staged package')
    record('reviewed',**staged)
    for src,dest in ((local,tmp),(tmp,FINAL)):
        # Windows os.rename fails if the destination exists. Never use replace.
        check(src in (base/'ready/OAG-Portable',tmp) and dest in (tmp,FINAL) and
              dest.parent==Path('__WORK_VOLUME__/') and identity(src,True)[:2]==owner and
              sorted(p.name for p in src.iterdir())==list(verify.FILES) and
              all(identity(src/n)==v for n,v in inv['ids'].items()) and absent(dest),src)
        src.rename(dest)
        check(identity(dest,True)[:2]==owner and absent(src),dest)
        record('renamed',path=str(dest),owner=owner)
        check(verify.inspect_folder(dest,expected)==inv,'five-file verification')
        record('reopened',path=str(dest),inventory=inv)
    check(b.inputs()[1]==meta and all(b.token(p)==v for p,v in meta.items()),'CP019 drift')
    details.update(status='PORTABLE_READY',path=str(FINAL),directoryID=owner,
                   finalFilesReopened=5,inputsReverified=True)
    write(b.REPORT/'delivery.json',details)
    record('PORTABLE_READY',report=b.sha(b.REPORT/'delivery.json'),path=str(FINAL))


def main(mode,run):
    check(re.fullmatch(r'r[0-9]{2,3}',run) and mode in ('stage','publish'),'arguments')
    base=b.safe(b.OUT/run)
    check(b.setup(run)==base,base)
    record=b.records(run+'-'+mode)
    try:
        (stage if mode=='stage' else publish)(base,run,base/'ready/OAG-Portable',record)
    except BaseException as error:
        record('STOP',reason=repr(error),resume='Inspect stage and publish logs, directory ID, both '
               'State journals and five hashes. Do not move an unknown tree or replay a rename.')
        raise


if __name__=='__main__':
    main(*sys.argv[1:])
