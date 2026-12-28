"""Task085 only. Exercise the bound, disposable small fixture, never a full package."""
import _winapi
import ctypes as ct
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import time
from contextlib import contextmanager, nullcontext


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def tag(p):
    s = p.lstat()
    require(not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and
            stat.S_ISREG(s.st_mode) and s.st_ino and p.resolve(strict=True) == p, p)
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def digest(p):
    before = tag(p)
    with p.open('rb') as f:
        result = hashlib.file_digest(f, 'sha256').hexdigest()
    require(tag(p) == before, p)
    return result


@contextmanager
def new_file(p, content):
    with p.open('xb') as out:
        out.write(content)
    saved = tag(p)
    try:
        yield
    finally:
        require(tag(p) == saved and p.stat().st_nlink == 1 and p.read_bytes() == content, p)
        p.unlink()


@contextmanager
def altered(p, replacement=None):
    """Only mutate our own small file. Restore it in place, including its write time."""
    before = tag(p)
    accessed = p.stat().st_atime_ns
    old = p.read_bytes()
    new = replacement if replacement is not None else bytes([old[0] ^ 1]) + old[1:]
    require(new != old and p.stat().st_nlink == 1, p)
    with p.open('r+b') as out:
        out.write(new)
        out.truncate()
    changed = tag(p)
    try:
        yield
    finally:
        require(changed[:2] == before[:2] and tag(p) == changed and
                p.stat().st_nlink == 1 and p.read_bytes() == new, p)
        with p.open('r+b') as out:
            out.write(old)
            out.truncate()
        os.utime(p, ns=(accessed, before[-1]))
        require(tag(p) == before and p.read_bytes() == old, p)


@contextmanager
def locked(p):
    k = ct.WinDLL('kernel32', use_last_error=True)
    k.CreateFileW.restype = ct.c_void_p
    h = k.CreateFileW(str(p), 0x80000000, 0, None, 3, 0, None)
    if h == ct.c_void_p(-1).value:
        raise ct.WinError(ct.get_last_error())
    try:
        yield
    finally:
        require(k.CloseHandle(ct.c_void_p(h)), 'CloseHandle')


def run(root, expected, record):
    base = Path(__file__).resolve(strict=True).parents[2] / 'artifacts' / 'task085'
    require(sys_safe() and root.is_relative_to(base) and '..' not in root.parts and
            root.name == '小样 测试' and root.resolve(strict=True) == root, root)
    package = root / '工具 包'
    payload, cwd = package / 'T', root / '无关 目录'
    apps = root / 'steamapps'
    data = apps / 'common' / 'Our Adventurer Guild' / 'Our Adventuring Guild_Data'
    manifest = apps / 'appmanifest_2026000.acf'
    recovery = root / 'recovery'
    backup, journal = recovery / 'A', recovery / 'journal.bin'
    install, uninstall = package / 'Install.exe', package / 'Uninstall.exe'
    for folder in (data, payload, cwd, recovery):
        for part in (folder, *folder.parents):
            if not part.is_relative_to(base):
                break
            require(part.is_dir() and not part.is_junction() and not part.is_symlink() and
                    part.resolve(strict=True) == part, part)
    names = sorted(expected['A'])
    require(len(names) == 6 and names == sorted(expected['T']) and
            all(Path(n).name == n and ':' not in n for n in names), names)
    files = [d / n for d in (payload, data) for n in names]
    require(len({tag(p)[:2] for p in files}) == 12 and
            all(0 < p.stat().st_size < 4*1024**2 and p.stat().st_nlink == 1 for p in files)
            and not os.path.lexists(backup) and not os.path.lexists(journal), 'not fresh')

    def snapshot(d):
        return {n: (digest(d/n), *tag(d/n)) if os.path.lexists(d/n) else None for n in names}

    def state(snap):
        return ''.join('-' if row is None else next(
            (k for k in ('A', 'T') if row[0] == expected[k][n]), '?') for n, row in snap.items())

    def marker(s):
        return new_file(root / 'fault.txt', s.encode('ascii')) if s else nullcontext()

    def launch(exe, *args):
        tag(exe)
        return subprocess.Popen([str(exe), *args], cwd=cwd, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)

    def result(child, codes):
        msg = child.communicate(timeout=45)[0].decode('utf-8', 'replace').strip()[-480:]
        require(child.returncode in codes, (child.pid, child.returncode, msg))
        return dict(pid=child.pid, exitCode=child.returncode, message=msg)

    denied = range(12, 20)
    saved = None
    current = 'small-initial'

    def check(label, exe=install, codes=denied, goal=None, fault='', args=(), lock=None,
              unchanged=True, damaged=False):
        nonlocal current
        current = label
        before = snapshot(data)
        listing = set(data.iterdir())
        with marker(fault), locked(lock) if lock else nullcontext():
            outcome = result(launch(exe, *args), codes)
        after = snapshot(data)
        if unchanged or fault == 'stage':
            require(before == after, 'unexpected target change')
        if unchanged:
            require(listing == set(data.iterdir()), 'unexpected staging change')
        if outcome['exitCode'] == 0:
            require(set(data.iterdir()) == original_listing, 'unexpected file at verified endpoint')
        if goal == 'mixed':
            require(state(after).count('T') == state(after).count('A') == 3, state(after))
        elif goal:
            require(state(after) == goal*6, state(after))
        if saved is not None and not damaged:
            require(snapshot(backup) == saved, 'first backup changed')
        record(label, **outcome, before=state(before), after=state(after), marker=fault,
               sameTargetHashesAndIds=before == after, backupCompared=saved is not None and not damaged)

    try:
        original_listing = set(data.iterdir())
        a0 = snapshot(data)
        require(state(a0) == 'AAAAAA' and state(snapshot(payload)) == 'TTTTTT', current)
        with altered(root/'binding.txt'):
            check('invalid-binding', codes=(12,))
        binding = root/'binding.txt'
        binding_id = tag(binding)
        binding.rename(root/'held-binding')
        check('missing-binding', codes=(12,))
        require(tag(root/'held-binding') == binding_id, 'binding changed')
        (root/'held-binding').rename(binding)
        backup.mkdir()
        partial = backup.stat().st_ino
        with new_file(backup/names[0], (data/names[0]).read_bytes()):
            check('incomplete-backup', codes=(15,))
        require(backup.stat().st_ino == partial and not backup.is_junction() and
                not backup.is_symlink() and not list(backup.iterdir()), 'partial backup changed')
        backup.rmdir()
        first = data / names[0]
        with altered(first, (payload/names[0]).read_bytes()):
            check('foreign-mix')
        with altered(first):
            check('unknown-file')
        held = root / 'missing.dat'
        first.rename(held)
        check('missing-file')
        require(tag(held) == a0[names[0]][1:], held)
        held.rename(first)
        with altered(payload/names[1]):
            check('damaged-payload')
        check('game-simulated', codes=(11,), fault='game')
        check('space-simulated', fault='space')
        check('locked-real', lock=first)
        acf = manifest.read_bytes()
        with altered(manifest, acf.replace(b'22403730', b'22403731')):
            check('wrong-build', codes=(11,))
        with altered(manifest, acf.replace(b'"StateFlags"\t"4"', b'"StateFlags"\t"6"')):
            check('update-pending', codes=(11,))
        check('override-refused', args=('--target', '..'))
        with new_file(cwd/'Install.exe', install.read_bytes()):
            check('relocated-entry', cwd/'Install.exe')
        link = root / 'linked.dat'
        os.link(first, link)
        require(tag(link) == tag(first) and link.stat().st_nlink == 2, link)
        check('hardlink')
        require(tag(link) == tag(first) and link.stat().st_nlink == 2, link)
        link.unlink()

        real = root / 'retained-T'
        empty = root / '空 目录'
        empty.mkdir()
        payload.rename(real)
        try:
            _winapi.CreateJunction(str(empty), str(payload))
        except OSError as exc:
            record('junction', skipped=True, reason=str(exc))
        else:
            require(payload.is_junction() and payload.resolve(strict=True) == empty, payload)
            check('junction', codes=(12,))
            require(payload.is_junction() and payload.resolve(strict=True) == empty and
                    not list(empty.iterdir()), payload)
            payload.rmdir()  # remove this verified junction only
        real.rename(payload)
        require(snapshot(data) == a0 and state(snapshot(payload)) == 'TTTTTT', 'fixture drift')

        current = 'concurrent-install'
        with marker('hold'):
            with launch(install) as holder:
                time.sleep(0.65)
                require(holder.poll() is None, 'holder exited early')
                check('concurrent-refusal', uninstall, (10,), 'A')
                require(holder.poll() is None, 'no overlap')
                current = 'concurrent-install'
                outcome = result(holder, (0,))
        saved = snapshot(backup)
        require(state(saved) == 'AAAAAA' and state(snapshot(data)) == 'TTTTTT', current)
        require(len({row[1:3] for d in (saved, a0, snapshot(data), snapshot(payload))
                     for row in d.values()}) == 24, 'shared identities')
        record(current, **outcome, after='TTTTTT', backup='AAAAAA', overlap=True)
        check('duplicate-install', install, (0,), 'T')
        with altered(backup/names[0]):
            check('bad-backup', uninstall, damaged=True)
        check('first-uninstall', uninstall, (0,), 'A', unchanged=False)
        check('duplicate-uninstall', uninstall, (0,), 'A')

        check('stage-exit', install, (90,), 'A', 'stage', unchanged=False)
        check('stage-retry', install, (0,), 'T', unchanged=False)
        check('interior-uninstall-exit', uninstall, (90,), 'mixed', 'swap', unchanged=False)
        check('resume-uninstall', uninstall, (0,), 'A', unchanged=False)
        check('interior-install-exit', install, (90,), 'mixed', 'swap', unchanged=False)
        check('refuse-replay', install, denied, 'mixed')
        check('owned-return', uninstall, (0,), 'A', unchanged=False)
        check('last-install-exit', install, (90,), 'T', 'last', unchanged=False)
        check('seal-install', install, (0,), 'T')
        check('last-uninstall-exit', uninstall, (90,), 'A', 'last', unchanged=False)
        check('seal-uninstall', uninstall, (0,), 'A')

        check('before-torn-journal', install, (90,), 'mixed', 'swap', unchanged=False)
        current = 'torn-journal'
        size = tag(journal)[2]
        require(size > 1 and journal.stat().st_nlink == 1, journal)
        with journal.open('r+b') as stream:
            stream.truncate(size-1)
            stream.flush()
            os.fsync(stream.fileno())
        torn = digest(journal)
        check(current, uninstall, denied, 'mixed')
        require(digest(journal) == torn and snapshot(backup) == saved, current)
        record('preserved-evidence', journalSHA256=torn, truncatedBytes=1,
               target=state(snapshot(data)), backupStable=True, terminalFixture=True)
    except Exception as exc:
        record('small-failure', case=current, error=repr(exc))
        raise


def sys_safe():
    import sys
    return (sys.dont_write_bytecode and not sys.flags.optimize and
            not ct.windll.shell32.IsUserAnAdmin())
