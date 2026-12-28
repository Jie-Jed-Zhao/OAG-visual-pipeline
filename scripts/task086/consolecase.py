"""Extra UI check on the bound small pair, using a private Windows pseudoconsole."""
from contextlib import ExitStack
import ctypes as c
from ctypes import wintypes as w
import hashlib
import msvcrt
import os
from pathlib import Path
import re
import stat
import sys
import threading
import time


def require(ok, why):
    if not ok:
        raise RuntimeError(str(why))


def token(p, directory=False):
    for q in (*reversed(p.parents), p):
        s = q.lstat()
        require(s.st_ino and not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                and q.resolve(strict=True) == q, q)
        if directory or q != p:
            require(stat.S_ISDIR(s.st_mode), q)
        else:
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_size < 4 << 20, q)
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def image(p):
    before = token(p)
    data = p.read_bytes()
    require(token(p) == before, p)
    return data, before


def snapshot(folder):
    saved = {folder:token(folder, True)}
    for p in folder.iterdir():
        if stat.S_ISDIR(p.lstat().st_mode):
            saved.update(snapshot(p))
        else:
            data, meta = image(p)
            saved[p] = meta, hashlib.sha256(data).hexdigest()
    return saved


def run(root, record):
    base = Path(r'__WORK_VOLUME__\OAG-Workspace\artifacts\task086')
    require(sys.dont_write_bytecode and not sys.flags.optimize and c.sizeof(c.c_void_p) == 8
            and not c.windll.shell32.IsUserAnAdmin(), 'Use non-admin x64 Python -B')
    require(root.parent.parent == base and root.name == '小样 测试'
            and re.fullmatch(r'r[0-9]{2,3}', root.parent.name), root)
    exe, cwd = root/'工具 包/Install.exe', root/'无关 目录'
    k = c.WinDLL('kernel32', use_last_error=True)
    ptr, dword, size = c.c_void_p, w.DWORD, c.c_size_t
    def api(name, result, *args):
        fn = getattr(k, name)
        fn.restype, fn.argtypes = result, args
        return fn
    def ok(result):
        if not result:
            raise c.WinError(c.get_last_error())

    # x64 STARTUPINFOEXW = STARTUPINFOW (104 bytes) + lpAttributeList.
    class Startup(c.Structure):
        _fields_ = [('cb', dword), ('unused', c.c_byte * 100), ('attrs', ptr)]
    class Child(c.Structure):
        _fields_ = [('process', ptr), ('thread', ptr), ('pid', dword), ('tid', dword)]

    close = api('CloseHandle', w.BOOL, ptr)
    opened = api('CreateFileW', ptr, w.LPCWSTR, dword, dword, ptr, dword, dword, ptr)
    wait = api('WaitForSingleObject', dword, ptr, dword)
    with ExitStack() as stack:
        # Block replacement of any ancestor or the selected image during launch.
        for p in (*reversed(exe.parents), cwd, exe):
            meta = token(p, p != exe)
            h = opened(str(p), 128, 1 if p == exe else 3, None, 3, 0x02200000, None)
            ok(h != ptr(-1).value)
            stack.callback(close, h)
            require(token(p, p != exe) == meta, p)
        raw, identity = image(exe)
        nonce, _ = image(root/'binding.txt')
        require(re.fullmatch(b'[0-9a-f]{48}', nonce) and nonce in raw and
                all(s.encode('utf-16le') in raw for s in (str(root), 'OAG086MockGame.exe', 'fault.txt'))
                and r'__GAME_VOLUME__\Steam\steamapps'.encode('utf-16le') not in raw, 'not the bound small pair')
        before = snapshot(root)
        console = ptr()
        ri, wi = os.pipe()
        ro, wo = os.pipe()
        stack.callback(os.close, ro)
        stack.callback(os.close, wi)
        try:
            # COORD passed by value, width 180, height 32.
            hr = api('CreatePseudoConsole', c.c_long, dword, ptr, ptr, dword, ptr)(
                (32 << 16) | 180, msvcrt.get_osfhandle(ri), msvcrt.get_osfhandle(wo), 0,
                c.byref(console))
            require(hr == 0, ('CreatePseudoConsole', hr))
        finally:
            os.close(ri)
            os.close(wo)
        output, ready = bytearray(), threading.Event()
        def drain():
            try:
                while block := os.read(ro, 4096):
                    output.extend(block)
                    if '按回车键关闭。'.encode() in output:
                        ready.set()
            except BrokenPipeError:
                pass
        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        stack.callback(reader.join, 2)
        stack.callback(api('ClosePseudoConsole', None, ptr), console)
        init = api('InitializeProcThreadAttributeList', w.BOOL, ptr, dword, dword, ptr)
        n = size()
        init(None, 1, 0, c.byref(n))
        attrs = c.create_string_buffer(n.value)
        ok(init(attrs, 1, 0, c.byref(n)))
        stack.callback(api('DeleteProcThreadAttributeList', None, ptr), attrs)
        ok(api('UpdateProcThreadAttribute', w.BOOL, ptr, dword, size, ptr, size, ptr, ptr)(
            attrs, 0, 0x00020016, console, c.sizeof(console), None, None))
        startup = Startup(cb=c.sizeof(Startup), attrs=c.addressof(attrs))
        cmd = c.create_unicode_buffer(f'"{exe}" --target ..')
        child = Child()
        require(token(exe) == identity, exe)
        # The runner itself has redirected standard handles. Clear only this
        # Python process's handle slots during creation so the new console can
        # supply its own handles, then restore them without closing anything.
        getstd = api('GetStdHandle', ptr, dword)
        setstd = api('SetStdHandle', w.BOOL, dword, ptr)
        std = {slot:getstd(slot) for slot in (-10,-11,-12)}
        try:
            for slot in std:
                ok(setstd(slot,None))
            ok(api('CreateProcessW', w.BOOL, w.LPCWSTR, w.LPWSTR, ptr, ptr, w.BOOL, dword,
                   ptr, w.LPCWSTR, ptr, ptr)(str(exe), cmd, None, None, False, 0x00080000, None,
                                            str(cwd), c.byref(startup), c.byref(child)))
        finally:
            for slot, h in std.items():
                ok(setstd(slot,h))
        stack.callback(close, child.process)
        close(child.thread)
        try:
            seen = ready.wait(10)
            text = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', output.decode('utf8', 'replace'))
            require(seen and all(s in text for s in ('隔离测试', '请勿启动游戏', '未创建日志',
                    '不接受外部参数', '按回车键关闭。')), text)
            time.sleep(0.25)
            require(wait(child.process, 0) == 258, 'closed without dismissal')
            require(os.write(wi, b'\r') == 1 and wait(child.process, 5000) == 0, 'dismissal failed')
            code = dword()
            ok(api('GetExitCodeProcess', w.BOOL, ptr, ptr)(child.process, c.byref(code)))
            require(code.value == 12, code.value)
        finally:
            if wait(child.process, 0) == 258:
                api('TerminateProcess', w.BOOL, ptr, dword)(child.process, 99)
                wait(child.process, 5000)
        require(before == snapshot(root), 'fixture or logs changed')
        record('conpty-rejection', pid=child.pid, exitCode=code.value, waitedForEnter=True,
               unchangedFixture=True, executableSHA256=hashlib.sha256(raw).hexdigest(),
               message=text.strip()[-500:])


if __name__ == '__main__':
    import json
    import importlib.util
    src = Path(__file__).absolute().parent
    require(src == Path(r'__WORK_VOLUME__\OAG-Workspace\scripts\task086') and src.resolve(strict=True) == src, src)
    spec = importlib.util.spec_from_file_location('build', src/'build.py')
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    key, = sys.argv[1:]
    require(re.fullmatch(r'r[0-9]{2,3}',key), key)
    fixture = build.safe(build.OUT/key/'小样 测试')
    report = build.safe(build.REPORT/(key+'-small.jsonl'))
    cases = [json.loads(line) for line in report.read_bytes().splitlines()]
    require(cases[-1]['event']=='PASS' and cases[0]['source']==build.sources(), 'small evidence')
    expected, = [r['sha256'] for r in cases if r['event']=='offline-pe' and r['name']=='Install']
    require(build.sha(fixture/'工具 包/Install.exe')==expected, 'unverified test executable')
    record = build.records(key+'-ui02')
    record('start', source=build.sha(src/'consolecase.py'), small=build.sha(report))
    try:
        run(fixture, record)
        record('PASS')
    except Exception as e:
        record('STOP', error=repr(e))
        raise
