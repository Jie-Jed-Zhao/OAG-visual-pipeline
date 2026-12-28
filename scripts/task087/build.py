"""Task087 portable x64 build and fresh simulated libraries."""
import ctypes as ct
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import time

ROOT = Path(r'__WORK_VOLUME__\OAG-Workspace')
SRC = ROOT/'scripts/task087'
OUT = ROOT/'artifacts/task087'
REPORT = ROOT/'reports/task087'
KIT = Path(r'__TOOLS_VOLUME__\Program Files\Microsoft Visual Studio\2022\Community\SDK\ScopeCppSDK\vc15')
VC, SDK = KIT/'VC', KIT/'SDK'
CP = '6e4481f0d74635638265f34dcdb8cf472c88c1f9'
EVIDENCE = 'acf6d19e46bcf5e843850d64bfea888854a0e52946c6352f06f86d2eda57ed52'
PINS = {'A':'829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c',
        'T':'2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e'}
NAMES = [n+s for n in ('resources.assets','sharedassets1.assets','sharedassets2.assets')
         for s in ('','.resS')]
SIZE = 2125724436
ACF = '''"AppState"
{
"appid"	"2026000"
"installdir"	"Our Adventurer Guild"
"StateFlags"	"4"
"buildid"	"22403730"
"TargetBuildID"	"22403730"
"UpdateResult"	"0"
"BytesToStage"	"0"
"BytesStaged"	"0"
"BytesToDownload"	"0"
"BytesDownloaded"	"0"
}
'''


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def safe(p):
    check(p.is_absolute() and '..' not in p.parts and p.is_relative_to(ROOT), p)
    for q in (*reversed(p.parents), p):
        s = q.lstat()
        check(not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and
              q.resolve(strict=True) == q and (stat.S_ISDIR(s.st_mode) or
              (q == p and stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_ino)), q)
    return p


def token(p):
    s = safe(p).stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def put(p, data):
    check(p.is_relative_to(OUT) or p.is_relative_to(REPORT), p)
    safe(p.parent)
    with p.open('xb') as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    return safe(p)


def folder(p):
    check(p.is_relative_to(OUT) or p.is_relative_to(REPORT), p)
    safe(p.parent)
    p.mkdir()
    return safe(p)


def sha(p):
    before = token(p)
    with p.open('rb') as f:
        value = hashlib.file_digest(f,'sha256').hexdigest()
    check(token(p) == before, p)
    return value


def sig(d):
    return hashlib.sha256(json.dumps(d, sort_keys=True, separators=(',',':')).encode()).hexdigest()


def inputs():
    head = subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],cwd=ROOT)
    check(head.decode().strip() == CP, 'HEAD drift')
    path = safe(ROOT/'reports/checkpoint019/evidence.json')
    check(sha(path)==EVIDENCE, path)
    ev = json.loads(path.read_bytes())
    check(ev['futureParent']=='artifacts/task082/package' and
          ev['verified']['production']['mageB']['vertices']==178, 'freeze')
    packs = ev['verified']['packages']
    src = {'A':{},'T':{}}
    meta, sizes, expected = {}, {}, {}
    check(sorted(p.name for p in safe(ROOT/'artifacts/task082/package').iterdir()) == NAMES, 'T')
    for kind,key in [('A','original'),('T','082')]:
        actual = {}
        for n in NAMES:
            base = 'task082/package' if kind=='T' else (
                'task069/original' if n==NAMES[0] else 'task029/installation/original')
            p = src[kind][n] = ROOT/'artifacts'/base/n
            meta[p] = token(p)
            check(sizes.setdefault(n,meta[p][2])==meta[p][2], n)
            actual[n] = sha(p)
        check(sum(sizes.values())==SIZE and actual==packs[key] and
              sig(actual)==ev['verified']['identities'][key]==PINS[kind],kind)
        expected[kind]=actual
    check(all(expected['A'][n]!=expected['T'][n] for n in NAMES) and
          len(set(v[:2] for v in meta.values()))==12 and
          all(token(p)==v for p,v in meta.items()),'input identity')
    return src,meta,expected,sizes


def toolchain(work, mode, record):
    for file in (VC/'bin/cl.exe',VC/'bin/link.exe',VC/'bin/dumpbin.exe',
                 VC/'include/vector',VC/'lib/libcmt.lib',VC/'lib/libcpmt.lib',VC/'lib/libvcruntime.lib',
                 SDK/'include/um/Windows.h',SDK/'include/shared/bcrypt.h',
                 SDK/'include/ucrt/stdio.h',SDK/'lib/libucrt.lib',SDK/'lib/kernel32.lib',
                 SDK/'lib/bcrypt.lib',SDK/'lib/user32.lib'):
        check(file.is_file(),file)
    env = os.environ.copy()
    for k in ('CL','_CL_','LINK','_LINK_','LIBPATH'):
        env.pop(k,None)
    env.update(TEMP=str(work),TMP=str(work),VSCMD_SKIP_SENDTELEMETRY='1',
               PATH=f"{VC}\\bin;{SDK}\\bin;{env['SYSTEMROOT']}\\System32;{env['SYSTEMROOT']}",
               INCLUDE=';'.join(str(d) for d in (VC/'include',SDK/'include/ucrt',
                                                  SDK/'include/shared',SDK/'include/um')),
               LIB=f'{VC}\\lib;{SDK}\\lib')
    def execute(*args):
        proc = subprocess.run(args,cwd=work,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        msg = proc.stdout.decode('mbcs','replace')
        record('command',argv=list(map(str,args)),code=proc.returncode,output=msg[-3200:])
        if proc.returncode:
            raise RuntimeError(msg[-3200:])
        return msg
    def build(name,dest):
        obj = work/(name+'.obj')
        check(not os.path.lexists(dest) and not os.path.lexists(obj),dest)
        check(name in ('Install','Uninstall','resolver'),name)
        source = safe(SRC/('resolver.cpp' if name=='resolver' else 'main.cpp'))
        profile = '/DOAG_SMALL=1' if mode=='small' else '/DOAG_PORTABLE=1'
        execute(VC/'bin/cl.exe','/nologo','/utf-8','/EHsc','/W4','/O2','/MT','/c',
                profile,'/I'+str(work),'/DOAG_INSTALL='+str(int(name=='Install')),'/Fo'+str(obj),source)
        execute(VC/'bin/link.exe','/nologo','/MACHINE:X64','/INCREMENTAL:NO','/SUBSYSTEM:CONSOLE',
                '/MANIFEST:EMBED',"/MANIFESTUAC:level='asInvoker' uiAccess='false'",
                '/OUT:'+str(dest),safe(obj),'kernel32.lib','bcrypt.lib','user32.lib','advapi32.lib')
        info = execute(VC/'bin/dumpbin.exe','/headers','/dependents',safe(dest))
        deps = sorted(set(d.lower() for d in re.findall(r'(?im)^\s*([\w.-]+\.dll)\s*$',info)))
        check('8664' in info and 'kernel32.dll' in deps and
              set(deps)<={'kernel32.dll','bcrypt.dll','user32.dll','advapi32.dll'}, (dest,deps))
        record('binary',path=str(dest.relative_to(ROOT)),sha256=sha(dest),imports=deps,machine='8664')
        if name=='resolver':
            check('PASS: same resolver' in execute(dest),'drive prefix test')
    return build


def generate(work,expected,sizes):
    pins = ['#pragma once', 'const char *const APP_ID="2026000", *const BUILD_ID="22403730", '
            '*const GAME_NAME="Our Adventurer Guild";',
            'const S PIN_A="'+sig(expected['A'])+'", PIN_T="'+sig(expected['T'])+'";',
            'const Pin PINS[6]={']
    for n in NAMES:
        pins.append('    {L"%s",%dULL,{"%s","%s"}},'%(n,sizes[n],expected['A'][n],expected['T'][n]))
    put(work/'pins.hpp',('\n'.join(pins)+'\n};\n').encode())



def prior():
    old={}
    for key,freeze in [('small','1be7cfd657066cf750caf01b3ccb832c0557d4e2d2be73e889101b0f2a0dcc8a'),
                       ('full','2374e3b9b2f5520acce64bf978a4fdde672f840eab6e7b67605440ec7da0d53d')]:
        p=ROOT/f'reports/task085/r04-{key}.jsonl'
        check(sha(p)==freeze,p)
        rows=[json.loads(b) for b in p.read_bytes().splitlines()]
        check(rows[-1]['event']=='PASS' and rows[0]['mode']==key and
              not any(r.get('skipped') or r['event']=='STOP' for r in rows),p)
        hashes=rows[0]['source']
        check(len(hashes)==9 and (not old or hashes==old),'085 inconsistent')
        old=hashes
    check({p.name:sha(p) for p in safe(ROOT/'scripts/task085').iterdir()}==old,'085 sources')
    return old


def module(filename):
    p=safe(SRC/filename)
    spec=importlib.util.spec_from_file_location(p.stem,p)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def predecessors():
    old=prior()
    r=ROOT/'reports/task086/r01-publish.jsonl'
    check(sha(r)=='d1ab3bad4493981c7757cab2254dc31a073e0490f4647d4cdec26c1dde0143ac',r)
    rows=[json.loads(line) for line in r.read_bytes().splitlines()]
    check(rows[-1]['event']=='PACKAGE_READY' and rows[-1]['head']==CP,'086 publication')
    hashes=rows[0]['sourceHashes']
    check(all(sha(ROOT/'scripts/task086'/n)==v for n,v in hashes.items()),'086 source drift')
    return dict(task085=old,task086=hashes)


def sources():
    return {n:sha(SRC/n) for n in ('main.cpp','layout.hpp','journal.hpp','pack.hpp','resolver.cpp',
                                    'cases.py','build.py','verify.py','README-ZH.txt')}


def setup(run):
    check(sys.dont_write_bytecode and not sys.flags.optimize and not ct.windll.shell32.IsUserAnAdmin(),
          'requires non-admin account and Python -B')
    check(Path.cwd()==ROOT and safe(Path(__file__).absolute())==SRC/'build.py','wrong project')
    check(re.fullmatch(r'r[0-9]{2,3}',run),'run')
    for d in (OUT,REPORT):
        if not os.path.lexists(d):
            folder(d)
        safe(d)
    base=OUT/run
    marker=base/'owner.json'
    if not os.path.lexists(base):
        folder(base)
        put(marker,json.dumps(dict(task=87,root=str(base),identity=token(base)[:2],head=CP)).encode())
    check(json.loads(safe(marker).read_bytes())==
          dict(task=87,root=str(base),identity=list(token(base)[:2]),head=CP),'unknown run')
    return base


def records(name):
    p=REPORT/(name+'.jsonl')
    put(p,b'')
    ident=token(p)[:2]
    start=time.monotonic()
    def record(label,**data):
        row=dict(event=label,secs=round(time.monotonic()-start,3),**data)
        check(token(p)[:2]==ident,'report identity')
        with p.open('ab') as f:
            f.write((json.dumps(row,ensure_ascii=False)+'\n').encode())
            f.flush()
            os.fsync(f.fileno())
        print(row['secs'],label,flush=True)
    return record


def metadata(meta):
    return {str(p.relative_to(ROOT)):list(v) for p,v in meta.items()}



def inspect(exe,expected,small):
    pe=module(ROOT/'scripts/task086/pe.py')
    raw=safe(exe).read_bytes()
    image=pe.Image(raw)
    check(all(n.encode('utf-16le') in raw for n in NAMES),'file names')
    for k,d in expected.items():
        check(all(v.encode() in raw for v in [sig(d),*d.values()]),k)
    check(b'2026000' in raw and b'22403730' in raw,'versions')
    for name in ('OAG-Portable','steamapps','Our Adventurer Guild','Our Adventuring Guild.exe',
                 'Our Adventuring Guild_Data','State','A.pack','T.pack','Active.bin'):
        check(name.encode('utf-16le') in raw,name)
    probes=('OAG-Private','OAG-Recovery','MockGame','task085','task086','task087',
            'ScopeCppSDK','binding.txt','--target',r'__GAME_VOLUME__\Steam','OAG-Workspace')
    low=raw.lower()
    check(not any(s.encode(enc).lower() in low for s in probes for enc in ('utf8','utf-16le')),
          'fixed host or test marker')
    check(not re.search(rb'[A-Za-z]:[\\/]',raw) and not re.search(rb'[A-Za-z]\0:\0[\\/]\0',raw),
          'drive prefix in entry')
    for marker in ('fault.txt','隔离测试'):
        check((marker.encode('utf-16le') in raw)==small,marker)
    return dict(name=exe.name,sha256=sha(exe),manifest=image.manifest(),imports=image.imports(),
                arch='AMD64 PE32+ console',clr=False,driveLiterals=False,
                testOnlyMarkers=small,embeddedHashes=14,hostExclusions=probes)


def write_pack(dest,k,values,sizes,src,meta,small):
    header=f'OAGPACK1 {k} {sig(values)}\n'
    header+=''.join(f'{n} {sizes[n]} {values[n]}\n' for n in NAMES)
    check(len(header)<1024 and safe(dest.parent).is_relative_to(OUT),dest)
    with dest.open('xb') as dst:
        dst.write(header.encode('ascii').ljust(1024,b'\0'))
        for n in NAMES:
            if small:
                dst.write(src[k][n])
            else:
                p=src[k][n]
                check(token(p)==meta[p],p)
                with p.open('rb') as f:
                    shutil.copyfileobj(f,dst,4<<20)
                check(token(p)==meta[p],p)
        dst.flush()
        os.fsync(dst.fileno())
    check(token(dest)[2]==1024+sum(sizes.values()),dest)


def copy_new(p,out):
    check(safe(out.parent).is_relative_to(OUT),out)
    before=token(p)
    with p.open('rb') as f, out.open('xb') as g:
        shutil.copyfileobj(f,g,4<<20)
        g.flush()
        os.fsync(g.fileno())
    check(token(p)==before and token(out)[:2]!=before[:2],p)


def prepare(base,mode,work,src,meta,expected,sizes,exe_hash,record):
    small=mode=='small'
    container=folder(base/mode)
    check(shutil.disk_usage(container).free>7*sum(sizes.values())+512*1024**2,'fixture space')
    roots=[]
    seen={v[:2] for v in meta.values()}
    verify=module('verify.py')
    for k,lib in zip(('A','T'),('Library1','第二 库')):
        r=folder(container/lib)
        roots.append(r)
        tools=folder(r/'OAG-Portable')
        apps=folder(r/'steamapps')
        game=folder(folder(apps/'common')/'Our Adventurer Guild')
        data=folder(game/'Our Adventuring Guild_Data')
        cwd=folder(r/'无关 目录')
        for d in (data,cwd):
            put(d/'sentinel.txt',os.urandom(48))
        put(game/'Our Adventuring Guild.exe',b'Inert test placeholder')
        put(apps/'appmanifest_2026000.acf',ACF.encode())
        for n in NAMES:
            p=data/n
            if small:
                put(p,src[k][n])
            else:
                copy_new(src[k][n],p)
            check(token(p)[:2] not in seen and sha(p)==expected[k][n],p)
            seen.add(token(p)[:2])
        if k=='A':
            for name in exe_hash:
                copy_new(work/name,tools/name)
            message=safe(SRC/'README-ZH.txt').read_text(encoding='utf8').replace('\n','\r\n')
            put(tools/'README-ZH.txt',message.encode('utf-8-sig'))
            for key in ('A','T'):
                write_pack(tools/(key+'.pack'),key,expected[key],sizes,src,meta,small)
        else:
            for name in verify.FILES:
                copy_new(roots[0]/'OAG-Portable'/name,tools/name)
        inv=verify.inspect_folder(tools,expected)
        check(all(inv['sha256'][n]==v for n,v in exe_hash.items()),'unapproved entry image')
        if k=='A':
            first=inv
        else:
            check(inv['sha256']==first['sha256'],'package drift')
        for v in inv['ids'].values():
            check(tuple(v[:2]) not in seen,'identity conflict')
            seen.add(tuple(v[:2]))
        for p in (tools,apps,game,data,cwd):
            check(str(safe(p).resolve(strict=True))==str(p) and p.parent.is_relative_to(r),p)
        check(tools.parent==apps.parent==r and r.parent==container and not (tools/'State').exists(),r)
        record('contained',root=str(r),libraryID=token(r)[:2],data=str(data),dataID=token(data)[:2],
               toolsID=token(tools)[:2],inventory=inv,initial=k)
    return roots


def build(mode,run):
    check(mode in ('small','full'),mode)
    base=setup(run)
    record=records(run+'-'+mode)
    try:
        old=predecessors()
        code=sources()
        record('start',mode=mode,run=run,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
               sources=code,previous=old,kit=str(KIT))
        work=folder(base/('build-'+mode))
        src,meta,expected,sizes=inputs()
        record('inputs',cp=CP,aggregates=PINS,bytesPerSet=SIZE,expected=expected,
               evidence=EVIDENCE,files=metadata(meta))
        small=mode=='small'
        if small:
            sizes={n:16384+32*i for i,n in enumerate(NAMES)}
            src={k:{n:hashlib.sha256((k+n).encode()).digest()*(sizes[n]//32) for n in NAMES}
                 for k in ('A','T')}
            expected={k:{n:hashlib.sha256(v).hexdigest() for n,v in d.items()} for k,d in src.items()}
        generate(work,expected,sizes)
        record('compiled-map',pins=expected,sizes=sizes,header=sha(work/'pins.hpp'))
        compiler=toolchain(work,mode,record)
        compiler('resolver',work/'resolver.exe')
        exe_hash={}
        for name in ('Install','Uninstall'):
            p=work/(name+'.exe')
            compiler(name,p)
            details=inspect(p,expected,small)
            record('checked-pe',**details)
            exe_hash[p.name]=details['sha256']
        roots=prepare(base,mode,work,src,meta,expected,sizes,exe_hash,record)
        check(sources()==code and predecessors()==old,'source drift')
        module('cases.py').run(*roots,expected,record,small)
        check(sources()==code and predecessors()==old and
              all(token(p)==v for p,v in meta.items()),'drift during tests')
        record('PASS',realInstallation='NOT_RUN')
    except BaseException as exc:
        record('STOP',error=repr(exc),resume='Inspect this stage, owner.json and both State journals. '
               'Never reset an unknown tree, copy full sets twice or replay a swap.')
        raise


if __name__=='__main__':
    build(*sys.argv[1:])
