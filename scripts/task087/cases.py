"""Independent acceptance checks, confined to two freshly prepared Task087 libraries."""
import ctypes
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from threading import Event, Thread


BASE = Path(r'__WORK_VOLUME__\OAG-Workspace\artifacts\task087')
NAMES = [n+s for n in ('resources.assets','sharedassets1.assets','sharedassets2.assets')
         for s in ('','.resS')]
PACKAGE = {'Install.exe','Uninstall.exe','A.pack','T.pack','README-ZH.txt'}
LIMIT = 4 << 20
DENIED = range(11, 20)


def check(ok, why):
    if not ok:
        raise RuntimeError(str(why))


def token(p, directory=False):
    check(p.is_absolute() and p.is_relative_to(BASE) and '..' not in p.parts, p)
    for q in (*reversed(p.parents),p):
        s = q.lstat()
        check(not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and s.st_ino
              and str(q.resolve(strict=True)) == str(q), q)
        if directory or q != p:
            check(stat.S_ISDIR(s.st_mode), q)
        else:
            check(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, q)
    return (s.st_dev,s.st_ino) if directory else (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)


def fingerprint(p):
    t = token(p)
    with p.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    check(token(p) == t, p)
    return digest, t


def tree(folder):
    """Pin the whole peer. Also hash small objects; bulk endpoints are hashed separately."""
    result = {folder:token(folder,True)}
    for p in folder.iterdir():
        s = p.lstat()
        if stat.S_ISDIR(s.st_mode):
            result.update(tree(p))
        else:
            result[p] = fingerprint(p) if s.st_size < LIMIT else token(p)
    return result


def snapshot(d):
    return {n:fingerprint(d/n) for n in NAMES}


def aggregate(snap):
    raw = json.dumps({n:v[0] for n,v in snap.items()},sort_keys=True,separators=(',',':')).encode()
    return hashlib.sha256(raw).hexdigest()


def move(src,dst,directory=False):
    before = token(src,directory)
    token(dst.parent,True)
    check(not os.path.lexists(dst), dst)
    src.rename(dst)  # Windows no-replace
    check(token(dst,directory)==before and not os.path.lexists(src), dst)


@contextmanager
def hidden(src,dst):
    before = fingerprint(src)
    move(src,dst)
    try:
        yield
    finally:
        check(fingerprint(dst)==before, dst)
        move(dst,src)


@contextmanager
def altered(p, replacement=None):
    """In-place, reversible fault on a small fixture only."""
    tag = token(p)
    check(0 < tag[2] < LIMIT, p)
    atime = p.stat().st_atime_ns
    old = p.read_bytes()
    new = replacement if replacement is not None else old[:-1] + bytes([old[-1]^1])
    check(len(new)==len(old) and new!=old and token(p)==tag, p)
    with p.open('r+b') as f:
        f.write(new)
    changed = token(p)
    try:
        yield
    finally:
        check(changed[:2]==tag[:2] and token(p)==changed and p.read_bytes()==new, p)
        with p.open('r+b') as f:
            f.write(old)
        os.utime(p,ns=(atime,tag[3]))
        check(token(p)==tag and p.read_bytes()==old, p)


def clone_small(src,dst):
    """Copy test evidence into new identities. Never overwrite a fixture artifact."""
    token(dst.parent,True)
    if stat.S_ISDIR(src.lstat().st_mode):
        token(src,True)
        dst.mkdir()
        for item in src.iterdir():
            clone_small(item,dst/item.name)
    else:
        t = token(src)
        check(t[2] < LIMIT, src)
        with dst.open('xb') as out:
            out.write(src.read_bytes())
        check(token(src)==t and token(dst)[:2]!=t[:2] and
              fingerprint(src)[0]==fingerprint(dst)[0], dst)


def launch(exe,cwd,crash):
    start = time.monotonic()
    lines,ready = [],Event()
    with subprocess.Popen([str(exe)],cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        def collect():
            for line in proc.stdout:
                lines.append(line.decode('utf8','replace').strip())
                if '按回车键关闭。' in lines[-1]:
                    ready.set()
            ready.set()
        reader = Thread(target=collect,daemon=True)
        reader.start()
        try:
            check(ready.wait(480), 'timeout waiting for result')
            if not crash:
                time.sleep(.1)
                check(lines and '按回车键关闭。' in lines[-1] and proc.poll() is None, lines)
                proc.stdin.write(b'\r\n')
                proc.stdin.flush()
            rc = proc.wait(timeout=15)
            reader.join(5)
            check(not reader.is_alive(), 'stdout still open')
        finally:
            if proc.poll() is None:
                proc.kill()  # exclusively the just-launched fixture process
                proc.wait()
    msg = '\n'.join(lines)
    if not crash:
        check(('可以启动游戏' if rc==0 else '请勿启动游戏') in msg and '日志' in msg, msg)
    result = dict(pid=proc.pid,exitCode=rc,waitedForEnter=not crash,
                  seconds=round(time.monotonic()-start,3),message=msg[-700:])
    if not rc:
        hit = re.search(r'回读进程 (\d+)',msg)
        check(hit and int(hit[1])!=proc.pid,msg)
        result['readbackPID'] = int(hit[1])
    return result


def run(first, second, expected, record, small):
    check(sys.dont_write_bytecode and not sys.flags.optimize and
          not ctypes.windll.shell32.IsUserAnAdmin(), 'non-admin Python -B required')
    work = first.parent
    check(work.parent.parent==BASE and re.fullmatch(r'r[0-9]{2,3}',work.parent.name) and
          work.name==('small' if small else 'full') and first.name=='Library1' and
          second==work/'第二 库' and token(first,True)!=token(second,True), work)
    check(all(sorted(expected[k])==NAMES for k in ('A','T')), 'pins')
    roots = (first,second)
    pkg = [r/'OAG-Portable' for r in roots]
    state = [p/'State' for p in pkg]
    cwd = [r/'无关 目录' for r in roots]
    data = [r/'steamapps/common/Our Adventurer Guild/Our Adventuring Guild_Data' for r in roots]
    acf = [r/'steamapps/appmanifest_2026000.acf' for r in roots]
    sentinels = {d/'sentinel.txt':fingerprint(d/'sentinel.txt') for d in cwd+data}
    fixed = {p:token(p,True) for p in (*roots,*pkg,*cwd,*data)}
    check(len(set(fixed.values()))==len(fixed), 'directory aliases')
    baseline = {}
    ids = set()
    for i in (0,1):
        tree(roots[i])
        check({p.name for p in pkg[i].iterdir()}==PACKAGE and
              not os.path.lexists(roots[i]/'fault.txt'),pkg[i])
        for n in sorted(PACKAGE):
            p = pkg[i]/n
            h,t = fingerprint(p)
            check(baseline.setdefault(n,h)==h and t[:2] not in ids,p)
            ids.add(t[:2])
            if small and n.endswith('.pack'):
                check(t[2]<LIMIT,p)
            if n.endswith('.exe'):
                raw = p.read_bytes().lower()
                check(all(s.encode('utf-16le') in raw for s in ('oag-portable','steamapps'))
                      and all(s.encode(enc) not in raw for s in
                              ('__GAME_VOLUME__\\steam\\steamapps','oag-private','oag-recovery')
                              for enc in ('ascii','utf-16le')), 'unexpected resolver')
        token(acf[i])
        token(data[i].parent/'Our Adventuring Guild.exe')
    last = [snapshot(d) for d in data]
    for i,k in enumerate(('A','T')):
        check({n:v[0] for n,v in last[i].items()}==expected[k],k)
        for h,t in last[i].values():
            check(t[:2] not in ids and (not small or t[2]<LIMIT), 'aliased or oversized input')
            ids.add(t[:2])
    record('clean-libraries',roots=list(map(str,roots)),cwd=list(map(str,cwd)),package=baseline,
           distinctFiles=len(ids),initial=[aggregate(x) for x in last],noState=True)

    def guard():
        check(all(token(d,True)==v for d,v in fixed.items()), 'library changed')
        check(all(fingerprint(p)==v for p,v in sentinels.items()), 'sentinel changed')

    def done(i):
        if not os.path.lexists(state[i]):
            return {}
        token(state[i],True)
        return {p.name:fingerprint(p) for p in state[i].glob('Done-*.bin')}

    def attempt(label,i,install,goal=None,codes=(0,),repeat=False,wrong=False):
        guard()
        exe = ((roots[i]/'wrong') if wrong else pkg[i])/('Install.exe' if install else 'Uninstall.exe')
        check(exe.parent.parent==roots[i] and exe.is_relative_to(work) and
              fingerprint(exe)[0]==baseline[exe.name],exe)
        peer = tree(roots[1-i])
        tree(roots[i])
        before = snapshot(data[i]) if small else last[i]
        check(all(token(data[i]/n)==v[1] for n,v in before.items()),'target drift')
        prior = done(i)
        outcome = launch(exe,cwd[i],codes==(90,))
        guard()
        check(tree(roots[1-i])==peer, 'other library changed')
        check(outcome['exitCode'] in codes, (label,outcome))
        if wrong:
            check(all(s in outcome['message'] for s in ('OAG-Portable','steamapps')),outcome)
        now = snapshot(data[i])
        if goal:
            check({n:v[0] for n,v in now.items()}==expected[goal], label)
        if repeat or (not goal and codes!=(90,)):
            check(now==before, 'refusal/repeat modified target')
        elif goal:
            check(now!=before, 'no transition')
        if goal or codes==(90,):
            last[i]=now
        completed = done(i)
        check(prior.items()<=completed.items(), 'completed evidence changed')
        new = sorted(completed.keys()-prior.keys())
        if goal:
            check(not os.path.lexists(state[i]/'Active.bin') and
                  not any(p.name.lower().endswith('.tmp') for p in data[i].iterdir()), label)
            check(repeat or new, 'missing completion record')
            for name in new:
                raw = (state[i]/name).read_bytes()
                check(raw.endswith(b'\n') and raw.splitlines()[-1].startswith(
                    ('END '+goal+' ').encode()), 'incomplete journal')
        record(label,**outcome,library=i+1,otherLibraryUnchanged=True,sentinelsUnchanged=True,
               goal=goal,files=6,dataSHA256=aggregate(now),fileIDs=[v[1][:2] for v in now.values()],
               sameTargetHashesAndIDs=now==before,completed=new,
               hasT=os.path.lexists(pkg[i]/'T.pack'),hasA=os.path.lexists(pkg[i]/'A.pack'),
               staging=sorted(p.name for p in data[i].iterdir() if p.name.lower().endswith('.tmp')))

    if small:
        wrong = first/'wrong'
        wrong.mkdir()
        clone_small(pkg[0]/'Install.exe',wrong/'Install.exe')
        attempt('wrong-placement',0,True,codes=DENIED,wrong=True)
        with altered(acf[0],acf[0].read_bytes().replace(b'22403730',b'22403731')):
            attempt('wrong-build',0,True,codes=(11,))
        with hidden(pkg[0]/'A.pack',first/'held-A'):
            attempt('missing-A-before-install',0,True,codes=DENIED)
        for k in ('A','T'):
            with altered(pkg[0]/(k+'.pack')):
                attempt('bad-'+k+'-before-install',0,True,codes=DENIED)
        with altered(data[0]/NAMES[0],(data[1]/NAMES[0]).read_bytes()):
            attempt('unowned-mix',0,False,codes=DENIED)
        with altered(data[0]/NAMES[0]):
            attempt('unknown-file',0,True,codes=DENIED)

    attempt('L1-install',0,True,'T')
    attempt('L1-repeat',0,True,'T',repeat=True)
    check(snapshot(data[1])==last[1] and not os.path.lexists(state[1]),'not a clean second library')
    check(len({v[1][:2] for group in last for v in group.values()})==12,'not independent T copies')
    with hidden(pkg[1]/'T.pack',second/'held-T'):
        attempt('L2-pristine-uninstall',1,False,'A')
        check(not os.path.lexists(pkg[1]/'T.pack'),'unexpected T')
    if small:
        move(state[1],second/'prior-evidence',True)
        clone_small(state[0],state[1])
        copied = tree(state[1])
        check(done(1) and not os.path.lexists(state[1]/'Active.bin'),state[1])
    attempt('L2-install',1,True,'T')
    if small:
        check(copied.items()<=tree(state[1]).items(),'foreign completed history overwritten')
        record('copied-history',preserved=True,files=len(copied))
        with hidden(pkg[1]/'A.pack',second/'held-A'):
            attempt('missing-A-before-uninstall',1,False,codes=DENIED)
        move(state[1],second/'copied-history',True)
        check(not os.path.lexists(state[1]),state[1])
        record('removed-history',noState=True,archivedInFixture=True)
    attempt('L2-uninstall',1,False,'A')
    check(snapshot(data[0])==last[0], 'first library changed during second cycle')
    if small:
        fault=second/'fault.txt'
        with fault.open('xb') as f:
            f.write(b'swap')
        owned = fingerprint(fault)
        try:
            attempt('interrupted-local-swap',1,True,codes=(90,))
        finally:
            check(fingerprint(fault)==owned,fault)
            fault.unlink()
        check(all(last[1][n][0]==expected['T' if i<3 else 'A'][n]
                  for i,n in enumerate(NAMES)), 'unexpected partial target')
        active = state[1]/'Active.bin'
        other = state[0]/'Active.bin'
        clone_small(active,other)
        escrow = first/'before-foreign'
        escrow.mkdir()
        for n in NAMES:
            check(fingerprint(data[0]/n)==last[0][n],n)
            move(data[0]/n,escrow/n)
            clone_small(data[1]/n,data[0]/n)
        staged = [n+'.oag.tmp' for n in NAMES[3:]]
        for name in staged:
            clone_small(data[1]/name,data[0]/name)
        foreign = {p:fingerprint(p) for p in [other]+[data[0]/n for n in staged]}
        attempt('foreign-partial',0,False,codes=DENIED)
        check(all(fingerprint(p)==v for p,v in foreign.items()),'unowned evidence changed')
        attempt('local-recovery',1,False,'A')
        record('foreign-preserved',root=str(first),journal=fingerprint(other)[0],staging=staged)
    guard()
    for p in pkg:
        check({n:fingerprint(p/n)[0] for n in PACKAGE}==baseline, 'package drift')
    record('isolation-pass',otherLibraryUnchanged=True,packageHashes=baseline,
           sentinelsUnchanged=True,foreignEvidence=small)
