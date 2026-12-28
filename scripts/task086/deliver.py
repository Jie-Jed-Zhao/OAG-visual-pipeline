"""One local, no-replace delivery. Neither of the private images is ever run."""
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
FINAL=Path(r'__WORK_VOLUME__\OAG-Private')
SRC=ROOT/'scripts/task086'
if (not sys.dont_write_bytecode or sys.flags.optimize or ctypes.windll.shell32.IsUserAnAdmin()
        or os.name!='nt' or Path.cwd()!=ROOT or Path(__file__).resolve(strict=True)!=SRC/'deliver.py'):
    raise RuntimeError('Use non-admin project Python -B from project root')
spec=importlib.util.spec_from_file_location('build',SRC/'build.py')
b=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
check=b.check


def absent(p):
    try:
        p.lstat()
    except FileNotFoundError:
        return True
    return False


def identity(p,directory=False):
    # Reopen every component, including the root and the final component.
    for q in (*reversed(p.parents),p):
        s=q.lstat()
        check(not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and
              str(q.resolve(strict=True))==str(q) and s.st_ino, q)
        if directory or q!=p:
            check(stat.S_ISDIR(s.st_mode),q)
        else:
            check(stat.S_ISREG(s.st_mode) and s.st_nlink==1,q)
    return [s.st_dev,s.st_ino] if directory else [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]


def hash_file(p):
    before=identity(p)
    with p.open('rb') as f:
        h=hashlib.file_digest(f,'sha256').hexdigest()
    check(identity(p)==before,p)
    return h


def reviewed(run,base,meta,expected):
    hashes={}
    approved={}
    code=b.sources()
    prior=b.prior()
    for mode in ('small','full','release','ui02'):
        report=b.REPORT/f'{run}-{mode}.jsonl'
        hashes[mode]=b.sha(report)
        rows=[json.loads(row) for row in report.read_bytes().splitlines()]
        check(rows[-1]['event']=='PASS' and all(row['event']!='STOP' for row in rows),mode)
        start=rows[0]
        if mode=='ui02':
            check(start['source']==b.sha(SRC/'consolecase.py') and
                  start['small']==hashes['small'] and rows[-2]['waitedForEnter'] and
                  rows[-2]['unchangedFixture'] and rows[-2]['exitCode']==12,'console')
            continue
        check(start['run']==run and start['source']==code and start['task085']==prior and
              start['mode']==mode and not rows[-1]['releaseExecution'],mode)
        by={r['event']:r for r in rows}
        check(by['inputs']['identities']==b.metadata(meta) and
              by['inputs']['files']==expected and by['inputs']['commit']==b.CP, 'input drift')
        if mode!='release':
            check(by['clean-start']['noLogs'] and by['clean-start']['noRecovery'] and
                  by['first-uninstall']['sameTargetHashesAndIDs'] and
                  by['without-payload-verified']['payloadHidden'] and
                  by['repeat-install']['sameTargetHashesAndIDs'] and
                  by['repeat-uninstall']['sameTargetHashesAndIDs'],mode)
            for op,k in [('first-install','T'),('repeat-install','T'),
                         ('without-payload','A'),('repeat-uninstall','A')]:
                v=by[op+'-verified']
                check(v['journalEnd']==k and v['sentinelsUnchanged'] and not v['staging'] and
                      v['idsDistinct'] and v['backupIDs']==by['first-install-verified']['backupIDs']
                      and v['files']==6 and v['backupSHA256']==by['fixture']['aggregates']['A']
                      and v['dataSHA256']==by['fixture']['aggregates'][k],op)
            if mode=='small':
                for label in ('blocked-game','blocked-stage-space','blocked-backup-space','foreign-mix',
                              'concurrent-refusal','damaged-backup','missing-backup','refuse-replay',
                              'child-verification-failed'):
                    check(by[label]['exitCode'] and by[label]['waitedForEnter'],label)
                check(by['silent-readback-error']['message']==by['silent-readback-ok']['message']==''
                      and by['interrupted-swap']['exitCode']==90,'failure coverage')
        else:
            for row in rows:
                if row['event']=='offline-pe':
                    name=row['name']+'.exe'
                    p=b.safe(base/'native'/name)
                    check(row['kind']=='release' and row['sha256']==b.sha(p)
                          and row['aggregatePins']==b.PINS and not row['testMarkers'],p)
                    approved[name]=row['sha256']
            check(set(approved)=={'Install.exe','Uninstall.exe'},'private pair')
    return hashes,approved


def inventory(d,desired,forbidden):
    roots=[identity(d,True),identity(d/'T',True)]
    check(sorted(p.name for p in d.iterdir())==['Install.exe','README-ZH.txt','T','Uninstall.exe']
          and sorted(p.name for p in (d/'T').iterdir())==b.NAMES,d)
    files={}
    seen=set(forbidden)
    for rel,wanted in desired.items():
        p=d/rel
        stamp=identity(p)
        key=tuple(stamp[:2])
        check(key not in seen and hash_file(p)==wanted and identity(p)==stamp,p)
        seen.add(key)
        files[rel]=dict(sha256=wanted,identity=stamp)
    mapping={n:files['T/'+n]['sha256'] for n in b.NAMES}
    check(len(files)==9 and sum(files['T/'+n]['identity'][2] for n in b.NAMES)==b.SIZE
          and b.sig(mapping)==b.PINS['T'],'payload mismatch')
    check(roots==[identity(d,True),identity(d/'T',True)] and
          all(identity(d/r)==v['identity'] for r,v in files.items()),d)
    return dict(directoryIDs=roots,files=files,aggregateT=b.sig(mapping),independent=True)


def deliver(mode,run):
    check(mode in ('publish','stage','verify') and re.fullmatch(r'r\d{2,3}',run,re.ASCII),'arguments')
    base=b.safe(b.OUT/run)
    check(b.setup(run)==base,base)
    temp=FINAL.parent/('OAG-Private.task086-'+run)
    local=base/'candidate'
    if mode=='verify':
        record=lambda event,**fields: print(json.dumps(dict(event=event,**fields),ensure_ascii=False))
    else:
        record=b.records(run+'-'+mode)
    try:
        src,meta,expected,_=b.inputs()
        reports,pe=reviewed(run,base,meta,expected)
        readme=SRC/'README-ZH.txt'
        text=b.safe(readme).read_text(encoding='utf8').replace('\r\n','\n').replace('\n','\r\n')
        contents=text.encode('utf-8-sig')
        copies={name:base/'native'/name for name in pe}
        copies.update({'T/'+n:src['T'][n] for n in b.NAMES})
        desired={**pe,'README-ZH.txt':hashlib.sha256(contents).hexdigest(),
                 **{'T/'+n:expected['T'][n] for n in b.NAMES}}
        stamps={p:b.token(p) for p in set(meta)|set(copies.values())|{readme}}
        forbidden={v[:2] for v in stamps.values()}
        check(len(stamps)==len(forbidden)==15,'source aliases')
        record('reviewed',sourceHashes={**b.sources(),**{n:b.sha(SRC/n) for n in
               ['deliver.py','consolecase.py','README-ZH.txt']}},evidence=reports,
               cp=b.CP,sourceIdentities=b.metadata(stamps),pins=b.PINS,expected=desired,
               liveAcceptance='NOT_RUN',liveEntryLaunched=False)
        if mode=='verify':
            result=inventory(FINAL,desired,forbidden)
            rows=[json.loads(row) for row in b.safe(b.REPORT/(run+'-publish.jsonl')).read_bytes().splitlines()]
            check(any(r['event']=='staged' and r['inventory']==result for r in rows),'unknown final')
            record('verified',path=str(FINAL),inventory=result)
            return
        d=temp if mode=='publish' else local
        check(absent(local) and absent(temp) and absent(FINAL),'destination or staging already exists')
        identity(d.parent,True)
        check(shutil.disk_usage(d.parent).free>b.SIZE+(128<<20),'staging space')
        d.mkdir()
        owner=identity(d,True)
        record('created',path=str(d),identity=owner)
        (d/'T').mkdir()
        t_id=identity(d/'T',True)
        for rel,wanted in desired.items():
            check(identity(d,True)==owner and identity(d/'T',True)==t_id,'stage drift')
            p=d/rel
            with p.open('xb') as out:
                if rel=='README-ZH.txt':
                    out.write(contents)
                else:
                    origin=copies[rel]
                    check(b.token(origin)==stamps[origin],origin)
                    with origin.open('rb') as f:
                        shutil.copyfileobj(f,out,4<<20)
                    check(b.token(origin)==stamps[origin],origin)
                out.flush()
                os.fsync(out.fileno())
            check(hash_file(p)==wanted,p)
        staged=inventory(d,desired,forbidden)
        check(staged['directoryIDs']==[owner,t_id],'changed staging root')
        record('staged',path=str(d),inventory=staged)
        if mode=='publish':
            # Native Windows Path.rename uses MoveFileExW without REPLACE_EXISTING.
            check(d==temp and d.parent==FINAL.parent==Path('__WORK_VOLUME__/') and
                  identity(d,True)==owner and absent(FINAL),'rename precondition')
            d.rename(FINAL)
            check(absent(temp) and identity(FINAL,True)==owner,'rename result')
            record('renamed',path=str(FINAL),identity=owner)
            d=FINAL
        result=inventory(d,desired,forbidden)
        check(staged==result,'inventory drift')
        check(all(b.token(p)==v for p,v in stamps.items()) and b.inputs()[1]==meta,
              'inputs changed')
        check(reports==reviewed(run,base,meta,expected)[0],'audit changed')
        check(b.subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],
                                       cwd=ROOT).decode().strip()==b.CP,'HEAD drift')
        record('PACKAGE_READY' if mode=='publish' else 'STAGED_ONLY',path=str(d),inventory=result,
               reopened=9,head=b.CP,originalsRechecked=True,liveAcceptance='NOT_RUN')
    except BaseException as e:
        record('STOP',error=repr(e),resume='Read prior records and compare owner IDs and all hashes. '
               'If renamed use verify. Never replace, copy again or replay a completed rename.')
        raise


if __name__=='__main__':
    deliver(*sys.argv[1:])
