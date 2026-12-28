"""Acceptance driver for fresh, root-bound Task086 fixtures only."""
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from threading import Event, Thread
import time


def require(ok, reason):
    if not ok:
        raise RuntimeError(str(reason))


def token(p, directory=False):
    for q in (*reversed(p.parents), p):
        s = q.lstat()
        require(not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and
                q.resolve(strict=True) == q and s.st_ino, q)
        if directory or q != p:
            require(stat.S_ISDIR(s.st_mode), q)
        else:
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, q)
    return (s.st_dev, s.st_ino) if directory else (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)


def fingerprint(p):
    before = token(p)
    with p.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    require(token(p) == before, p)
    return digest, before


def aggregate(mapping):
    data = json.dumps(mapping, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


@contextmanager
def relocated(src, dst, directory=False):
    """Windows rename cannot replace an existing name. Only restore our own ID."""
    identity = token(src, directory)
    token(dst.parent, True)
    require(not os.path.lexists(dst), dst)
    src.rename(dst)
    try:
        require(token(dst, directory) == identity and not os.path.lexists(src), dst)
        yield
    finally:
        require(token(dst, directory) == identity and not os.path.lexists(src), src)
        token(src.parent, True)
        dst.rename(src)
        require(token(src, directory) == identity, src)


@contextmanager
def altered(p, new):
    before = token(p)
    atime = p.stat().st_atime_ns
    old = p.read_bytes()
    require(len(old) == len(new) < 4 << 20 and old != new, p)
    for buf in (new, old):
        require(token(p) == before, p)
        with p.open("r+b") as f:
            f.write(buf)
        os.utime(p, ns=(atime, before[-1]))
        require(token(p) == before and p.read_bytes() == buf, p)
        if buf is new:
            yield


def run(root, expected, record, small):
    project = Path(__file__).resolve(strict=True).parents[2]
    require(sys.dont_write_bytecode and not sys.flags.optimize and
            not ctypes.windll.shell32.IsUserAnAdmin(), "Use the non-admin driver with -B")
    require(root.is_absolute() and root.parent.parent == project / "artifacts/task086" and
            re.fullmatch(r"r[0-9]{2,3}", root.parent.name) and
            root.name == ("小样 测试" if small else "全量 测试"), root)
    tools, cwd = root / "工具 包", root / "无关 目录"
    data = root / "steamapps/common/Our Adventurer Guild/Our Adventuring Guild_Data"
    payload = tools / "T"
    store = root / "OAG-Recovery"
    rec, logs = store / "2026000/22403730", store / "logs/2026000/22403730"
    backup, journal = rec / "A", rec / "journal.bin"
    install, uninstall = tools / "Install.exe", tools / "Uninstall.exe"
    names = [n+s for n in ("resources.assets", "sharedassets1.assets", "sharedassets2.assets")
             for s in ("", ".resS")]
    require(sorted(expected["A"]) == sorted(expected["T"]) == names, "unexpected maps")
    fixed = {d: token(d, True) for d in (root, tools, cwd, data)}
    require(not os.path.lexists(store) and not os.path.lexists(root / "fault.txt"),
            "not a fresh fixture")
    sentinels = {d / "sentinel.txt": fingerprint(d / "sentinel.txt") for d in (data, cwd)}
    programs = {}
    for p in (install, uninstall):
        programs[p] = fingerprint(p)
        raw = p.read_bytes()
        require(str(root).encode("utf-16le") in raw and
                "__GAME_VOLUME__\\Steam\\steamapps".encode("utf-16le") not in raw, "unbound executable")

    def stable():
        for d, v in fixed.items():
            require(token(d, True) == v, d)
        for p, v in sentinels.items():
            require(fingerprint(p) == v, p)

    def snapshot(d):
        return {n: fingerprint(d / n) for n in names}

    def verify(snap, goal):
        hashes = {n: x[0] for n, x in snap.items()}
        require(hashes == expected[goal] and aggregate(hashes) == aggregate(expected[goal]), goal)
        return aggregate(hashes)

    def log_state():
        if not os.path.lexists(logs):
            return {}
        token(logs, True)
        return {p.name: token(p) for p in logs.iterdir()}

    @contextmanager
    def marker(name):
        if not name:
            yield
            return
        require(small and token(root, True) == fixed[root], "no full fixture faults")
        p = root / "fault.txt"
        body = name.encode("ascii")
        with p.open("xb") as f:
            f.write(body)
        own = token(p)
        try:
            yield
        finally:
            require(token(p) == own and p.read_bytes() == body, "unknown fault marker")
            p.unlink()

    def invoke(exe, codes, reader=False, overlap=None):
        """Hold stdin open. Do not send input until the parent explicitly asks."""
        stable()
        require(exe in programs and fingerprint(exe) == programs[exe], exe)
        args = [str(exe)] + (["--readback"] if reader else [])
        started = time.monotonic()
        child = subprocess.Popen(args, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        events, ready, ended = [], Event(), Event()

        def collect():
            for line in iter(child.stdout.readline, b""):
                events.append((time.monotonic()-started, line.decode("utf8", "replace").strip()))
                if "按回车键关闭。" in events[-1][1]:
                    ready.set()
            ended.set()
            ready.set()

        thread = Thread(target=collect, daemon=True)
        thread.start()
        try:
            if overlap:
                time.sleep(0.5)
                overlap()
                require(child.poll() is None, "concurrent launch did not overlap")
            require(ready.wait(20 if reader or small else 300), "no result or blocked child")
            paused = not ended.is_set()
            if paused:
                time.sleep(0.15)
                require(not reader and child.poll() is None, "unexpected dismissal behavior")
                child.stdin.write(b"\r\n")
                child.stdin.flush()
            code = child.wait(timeout=10)
            thread.join(3)
            msg = "\n".join(x[1] for x in events)
            require(code in codes and ended.is_set(), (code, codes, msg))
            if reader:
                require(not events and not paused, "readback must be silent")
            elif code != 90:
                require(paused and "日志" in msg and
                        ("可以启动游戏" if not code else "请勿启动游戏") in msg, msg)
                if not code:
                    verified = re.search(r"回读进程 (\d+)", msg)
                    require(verified and int(verified[1]) != child.pid and "操作已完成" in msg, msg)
                else:
                    require("可以启动游戏" not in msg and "操作未完成" in msg, msg)
            return dict(pid=child.pid, exitCode=code, seconds=round(time.monotonic()-started, 3),
                        waitedForEnter=paused, lines=len(events), message=msg[-600:],
                        firstFeedbackSeconds=round(events[0][0], 3) if events else None)
        finally:
            if child.poll() is None:
                child.kill()  # only this exact test process on a timed-out or invalid case
                child.wait()
            thread.join(3)
            child.stdin.close()
            child.stdout.close()

    def attempt(label, exe, codes=(0,), fault="", same=False, reader=False, overlap=None):
        before = snapshot(data)
        log_before = log_state()
        with marker(fault):
            outcome = invoke(exe, codes, reader, overlap)
        stable()
        after = snapshot(data)
        unchanged = before == after
        if same or reader:
            require(unchanged, f"{label}: target modified")
        log_after = log_state()
        added = sorted(log_after.keys()-log_before.keys())
        if reader:
            require(log_after == log_before, "child wrote a log")
        elif outcome["exitCode"] == 0:
            require(added, "missing result log")
            require(any(str(logs/name) in outcome["message"] for name in added), "log path omitted")
        record(label, **outcome, sameTargetHashesAndIDs=unchanged, simulated=fault,
               addedLogs=added, silentReadback=reader, dataSHA256=aggregate({n:v[0] for n,v in after.items()}))
        return after

    baseline = snapshot(data)
    source = snapshot(payload)
    verify(baseline, "A")
    verify(source, "T")
    require(len({row[1][:2] for row in [*baseline.values(), *source.values()]}) == 12,
            "shared inputs")
    record("clean-start", noRecovery=True, noLogs=True, cwd=str(cwd), small=small)
    attempt("first-uninstall", uninstall, same=True)
    require(not os.path.lexists(rec) and bool(log_state()), "unexpected first-use setup")
    saved = None

    def endpoint(label, goal, actual, hidden=False):
        nonlocal saved
        stable()
        for d in (logs, rec, backup):
            fixed.setdefault(d, token(d, True))
        require({p.name for p in rec.iterdir()} == {"journal.bin", "A"} and
                sorted(p.name for p in backup.iterdir()) == names, rec)
        require(not any(p.name.lower().endswith(".tmp") for d in (data, rec, tools)
                        for p in d.iterdir()), "stray staging")
        store_set = snapshot(backup)
        if saved is None:
            saved = store_set
        require(saved == store_set, "first backup changed")
        ids = [row[1][:2] for group in (actual, store_set, source) for row in group.values()]
        require(len(set(ids)) == 18, "shared identities")
        jhash, jtag = fingerprint(journal)
        raw = journal.read_bytes()
        require(token(journal) == jtag and raw.endswith(b"\n") and
                raw.splitlines()[-1].startswith(("END "+goal+" ").encode()), "unsettled journal")
        record(label+"-verified", dataSHA256=verify(actual, goal), backupSHA256=verify(saved, "A"),
               files=6, idsDistinct=True, backupIDs=aggregate(saved), sentinelsUnchanged=True,
               journalSHA256=jhash, journalEnd=goal, staging=[], payloadHidden=hidden)

    if small:
        require(all(v[1][2] < 4 << 20 for v in baseline.values()), "oversized small fixture")
        for fault, code in (("game",11), ("stage-space",16), ("backup-space",16)):
            attempt("blocked-"+fault, install, (code,), fault=fault, same=True)
            require(not os.path.lexists(backup) and not os.path.lexists(journal), "unsafe setup")
        with altered(data/names[0], (payload/names[0]).read_bytes()):
            attempt("foreign-mix", install, (14,), same=True)

    def contender():
        attempt("concurrent-refusal", uninstall, (10,), same=True)

    result = attempt("first-install", install, fault="hold" if small else "",
                     overlap=contender if small else None)
    endpoint("first-install", "T", result)
    endpoint("repeat-install", "T", attempt("repeat-install", install, same=True))
    if small:
        attempt("silent-readback-ok", install, reader=True)
        with relocated(backup/names[0], root/"held.bin"):
            attempt("missing-backup", uninstall, range(12,16), same=True)
        original = (backup/names[1]).read_bytes()
        with altered(backup/names[1], bytes([original[0]^1])+original[1:]):
            attempt("damaged-backup", uninstall, range(12,16), same=True)

    require(snapshot(payload) == source, "test payload drift")
    with relocated(payload, tools/"隐藏", directory=True):
        result = attempt("without-payload", uninstall)
        require(not os.path.lexists(payload), "T unexpectedly present")
        endpoint("without-payload", "A", result, hidden=True)
    require(snapshot(payload) == source, "payload restore failed")
    endpoint("repeat-uninstall", "A", attempt("repeat-uninstall", uninstall, same=True))
    if small:
        mixed = attempt("interrupted-swap", install, (90,), "swap")
        require(all(mixed[n][0] == expected["T" if i<3 else "A"][n]
                    for i,n in enumerate(names)), "unexpected partial prefix")
        previous = fingerprint(journal)
        attempt("silent-readback-error", uninstall, range(11,20), reader=True)
        require(previous == fingerprint(journal), "readback changed journal")
        attempt("refuse-replay", install, (15,), same=True)
        endpoint("owned-recovery", "A", attempt("owned-recovery", uninstall))
        failed = attempt("child-verification-failed", install, (17,), "child")
        verify(failed, "T")
        require(not journal.read_bytes().splitlines()[-1].startswith(b"END "), "premature completion")
        endpoint("reconciled", "T", attempt("reconciled", install, same=True))
        endpoint("final-uninstall", "A", attempt("final-uninstall", uninstall))
    stable()
