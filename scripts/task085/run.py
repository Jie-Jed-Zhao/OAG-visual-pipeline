"""Offline, non-admin build and acceptance. No live profile or live probes."""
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
SRC = ROOT/'scripts/task085'
OUT = ROOT/'artifacts/task085'
REPORT = ROOT/'reports/task085'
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


def toolchain(work, record):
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
        source = safe(SRC/('probe.cpp' if name=='probe' else 'main.cpp'))
        execute(VC/'bin/cl.exe','/nologo','/utf-8','/EHsc','/W4','/O2','/MT','/c',
                '/I'+str(work),'/DOAG_INSTALL='+str(int(name=='Install')),'/Fo'+str(obj),source)
        execute(VC/'bin/link.exe','/nologo','/MACHINE:X64','/INCREMENTAL:NO','/SUBSYSTEM:CONSOLE',
                '/MANIFEST:EMBED','/OUT:'+str(dest),safe(obj),'kernel32.lib','bcrypt.lib','user32.lib')
        info = execute(VC/'bin/dumpbin.exe','/headers','/dependents',safe(dest))
        deps = sorted(set(d.lower() for d in re.findall(r'(?im)^\s*([\w.-]+\.dll)\s*$',info)))
        check('8664' in info and 'kernel32.dll' in deps and
              set(deps)<={'kernel32.dll','bcrypt.dll','user32.dll','advapi32.dll'}, (dest,deps))
        record('binary',path=str(dest.relative_to(ROOT)),sha256=sha(dest),imports=deps,machine='8664')
        if name=='probe':
            check('Task085 x64 Win32 + static CRT + BCrypt OK' in execute(dest),'probe failed')
    return build


def fixture(base, small, src, inputs_meta, expected, sizes, record):
    root = folder(base/('小样 测试' if small else '全量 测试'))
    pkg = folder(root/'工具 包')
    t = folder(pkg/'T')
    apps = folder(root/'steamapps')
    game = folder(folder(apps/'common')/'Our Adventurer Guild')
    data = folder(game/'Our Adventuring Guild_Data')
    folder(root/'recovery')
    folder(root/'logs')
    for d in [data,folder(root/'无关 目录')]:
        put(d/'sentinel.txt',os.urandom(40))
    put(game/'Our Adventuring Guild.exe',b'NOT EXECUTABLE - fixture only')
    put(apps/'appmanifest_2026000.acf',ACF.encode('ascii'))
    nonce = os.urandom(24).hex()
    put(root/'binding.txt',nonce.encode('ascii'))
    volume = ct.c_uint()
    check(ct.windll.kernel32.GetVolumeInformationW(root.anchor,None,0,ct.byref(volume),
          None,None,None,0),'volume')
    root_id = f'{volume.value:08x}{token(root)[1]:016x}'
    before = shutil.disk_usage(root).free
    check(before > (0 if small else 4*SIZE) + 512*1024**2,'test space')
    ids = {v[:2] for v in inputs_meta.values()}
    for k,d in [('A',data),('T',t)]:
        for i,n in enumerate(NAMES):
            out = d/n
            if small:
                sizes[n]=16384+32*i
                buf=hashlib.sha256((n+k).encode()).digest()*(sizes[n]//32)
                expected[k][n]=hashlib.sha256(buf).hexdigest()
                put(out,buf)
            else:
                p=src[k][n]
                check(token(p)==inputs_meta[p] and safe(d)==d,p)
                with p.open('rb') as f, out.open('xb') as g:
                    shutil.copyfileobj(f,g,4<<20)
                    g.flush()
                    os.fsync(g.fileno())
                check(token(p)==inputs_meta[p],p)
            key=token(out)[:2]
            check(key not in ids and sha(out)==expected[k][n],out)
            ids.add(key)
    record('fixture',root=str(root),rootID=root_id,freeBefore=before,expected=expected,
           sizes=sizes,aggregates={k:sig(d) for k,d in expected.items()})
    return root,pkg,nonce,root_id


def generate(work,root,small,nonce,root_id,expected,sizes):
    cfg = ['#pragma once', '#define OAG_TEST_TREE 1', f'#define OAG_FAULT_TEST {int(small)}',
           f'const W TEST_ROOT=LR"({root})";',f'const S TEST_ID="{root_id}", TEST_NONCE="{nonce}";']
    put(work/'binding.hpp',('\n'.join(cfg)+'\n').encode())
    pins = ['#pragma once', 'const char *const APP_ID="2026000", *const BUILD_ID="22403730", '
            '*const GAME_NAME="Our Adventurer Guild";',
            'const S PIN_A="'+sig(expected['A'])+'", PIN_T="'+sig(expected['T'])+'";',
            'const Pin PINS[6]={']
    for n in NAMES:
        pins.append('    {L"%s",%dULL,{"%s","%s"}},'%(n,sizes[n],expected['A'][n],expected['T'][n]))
    put(work/'pins.hpp',('\n'.join(pins)+'\n};\n').encode())


def main(mode,run):
    check(sys.dont_write_bytecode and not sys.flags.optimize and not ct.windll.shell32.IsUserAnAdmin(),
          'normal user and Python -B required')
    check(Path.cwd()==ROOT and safe(Path(__file__).absolute())==SRC/'run.py','wrong project')
    check(re.fullmatch(r'r[0-9]{2,3}',run) and mode in ('probe','small','full'), 'arguments')
    for d in (OUT,REPORT):
        if not os.path.lexists(d):
            folder(d)
        safe(d)
    base=OUT/run
    marker=base/'owner.json'
    if not os.path.lexists(base):
        folder(base)
        put(marker,json.dumps(dict(task=85,root=str(base),identity=token(base)[:2],
                                   head=CP)).encode('utf8'))
    owner=json.loads(safe(marker).read_bytes())
    check(owner==dict(task=85,root=str(base),identity=list(token(base)[:2]),head=CP),
          'unknown run directory')
    work=folder(base/('build-'+mode))
    report=REPORT/(run+'-'+mode+'.jsonl')
    put(report,b'')
    report_id=token(report)[:2]
    start=time.monotonic()
    def record(label,**data):
        row=dict(event=label,secs=round(time.monotonic()-start,3),**data)
        check(token(report)[:2]==report_id,'report identity')
        with report.open('ab') as f:
            f.write((json.dumps(row,ensure_ascii=False)+'\n').encode())
            f.flush()
            os.fsync(f.fileno())
        print(row['secs'],label,flush=True)
    try:
        record('start',run=run,mode=mode,kit=str(KIT),utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
               source={p.name:sha(p) for p in safe(SRC).iterdir() if p.suffix in ('.cpp','.hpp','.py')})
        build=toolchain(work,record)
        build('probe',work/'probe.exe')
        if mode!='probe':
            small=mode=='small'
            if small:
                src,meta,expected,sizes={},{},{'A':{},'T':{}},{}
            else:
                src,meta,expected,sizes=inputs()
                record('inputs',commit=CP,freeze=EVIDENCE,pins=PINS,files=expected,bytes=SIZE,
                       identities={str(p.relative_to(ROOT)):v for p,v in meta.items()})
            root,pkg,nonce,root_id=fixture(base,small,src,meta,expected,sizes,record)
            generate(work,root,small,nonce,root_id,expected,sizes)
            for name in ('Install','Uninstall'):
                build(name,pkg/(name+'.exe'))
            path=safe(SRC/('faults.py' if small else 'full.py'))
            spec=importlib.util.spec_from_file_location('cases',path)
            cases=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cases)
            cases.run(root,expected,record)
            if not small:
                check(inputs()[1]==meta,'input drift')
                record('originals-rechecked',pins=PINS,unchangedIDs=True)
        record('PASS')
    except BaseException as e:
        record('STOP',error=repr(e))
        raise


if __name__=='__main__':
    main(*sys.argv[1:])
