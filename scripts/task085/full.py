"""Independent full-size endpoint checks. No setup, cleanup, or recovery."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import time


def _require(ok, why):
    if not ok:
        raise RuntimeError(str(why))


def _directory(path):
    for part in (*reversed(path.parents), path):
        s = part.lstat()
        _require(stat.S_ISDIR(s.st_mode) and not s.st_file_attributes &
                 stat.FILE_ATTRIBUTE_REPARSE_POINT, part)
    _require(path.resolve(strict=True) == path and s.st_ino, path)
    return s.st_dev, s.st_ino


def _token(path):
    _directory(path.parent)
    s = path.lstat()
    _require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_ino and
             not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and
             path.resolve(strict=True) == path, path)
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def _digest(path):
    before = _token(path)
    with path.open("rb") as fp:
        digest = hashlib.file_digest(fp, "sha256").hexdigest()
    _require(_token(path) == before, f"Changed during read: {path}")
    return digest, before


def _aggregate(mapping):
    raw = json.dumps(mapping, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _verify(folder, expected, exact=True):
    identity = _directory(folder)
    if exact:
        _require(sorted(p.name for p in folder.iterdir()) == sorted(expected), folder)
    hashes, tokens = {}, {}
    for name in expected:
        hashes[name], tokens[name] = _digest(folder / name)
    _require(hashes == expected and _aggregate(hashes) == _aggregate(expected),
             f"Endpoint hash mismatch: {folder}")
    _require(_directory(folder) == identity and
             tokens == {n: _token(folder / n) for n in expected}, folder)
    return tokens, _aggregate(hashes)


def run(root, expected, record):
    project = Path(__file__).resolve(strict=True).parents[2]
    _require(root.is_absolute() and root.parent.parent == project / "artifacts/task085"
             and re.fullmatch(r"r[0-9]{2,3}", root.parent.name)
             and root.name == "全量 测试", root)
    names = [stem + ext for stem in ("resources.assets", "sharedassets1.assets",
                                     "sharedassets2.assets") for ext in ("", ".resS")]
    _require(sorted(expected["A"]) == sorted(expected["T"]) == names and
             all(expected["A"][n] != expected["T"][n] for n in names), "Unexpected inputs")
    tools, cwd = root / "工具 包", root / "无关 目录"
    data = root / "steamapps/common/Our Adventurer Guild/Our Adventuring Guild_Data"
    recovery = root / "recovery"
    backup, journal = recovery / "A", recovery / "journal.bin"
    payload, hidden = tools / "T", tools / "隐藏"
    pinned = {p: _directory(p) for p in (root, tools, cwd, data)}
    if os.path.lexists(recovery):
        pinned[recovery] = _directory(recovery)
    _require(not any(os.path.lexists(p) for p in (hidden, backup, journal)),
             "Existing recovery or hidden payload; inspect the journal before any retry")
    sentinels = {p: _digest(p / "sentinel.txt") for p in (cwd, data)}
    programs = {exe: _token(tools / exe) for exe in ("Install.exe", "Uninstall.exe")}
    payload_id = _directory(payload)
    source_ids, source_hash = _verify(payload, expected["T"])
    live_ids, initial_hash = _verify(data, expected["A"], exact=False)

    def stable():
        for p, identity in pinned.items():
            _require(_directory(p) == identity, p)
        for p, before in sentinels.items():
            _require(_digest(p / "sentinel.txt") == before, p / "sentinel.txt")
        for p in (data, tools, recovery):
            if os.path.lexists(p):
                _directory(p)
                _require(not any(x.name.lower().endswith(".tmp") for x in p.iterdir()),
                         f"Unresolved staging: {p}")

    def independent(*groups):
        ids = [t[:2] for g in groups for t in g.values()]
        _require(len(set(ids)) == len(ids), "Aliased files")

    def move(src, dest):
        stable()
        _require({src, dest} == {payload, hidden} and src.parent == dest.parent == tools
                 and _directory(src) == payload_id and not os.path.lexists(dest), src)
        _require(_verify(src, expected["T"])[0] == source_ids, "Test payload changed")
        _require(_directory(tools) == pinned[tools] and _directory(src) == payload_id, src)
        src.rename(dest)  # Windows refuses an existing destination.
        _require(not os.path.lexists(src) and _directory(dest) == payload_id and
                 {n: _token(dest / n) for n in names} == source_ids, dest)

    stable()
    independent(live_ids, source_ids, programs)
    record("full_initial", A=initial_hash, T=source_hash, idsDistinct=True)
    first_backup = None
    for cycle in (1, 2):
        for exe, goal in (("Install.exe", "T"), ("Uninstall.exe", "A")):
            label = f"full_{cycle}_{exe[:-4].lower()}"
            hide = cycle == 2 and goal == "A"
            result = {}
            try:
                stable()
                if hide:
                    move(payload, hidden)
                _require(_token(tools / exe) == programs[exe], exe)
                _require(os.path.lexists(payload) != hide, "Unexpected T availability")
                started = time.monotonic()
                initial_free = minimum_free = shutil.disk_usage(root).free
                with subprocess.Popen([str(tools / exe)], cwd=cwd, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT) as child:
                    while True:
                        try:
                            message = child.communicate(timeout=0.3)[0].decode("utf-8")
                            break
                        except subprocess.TimeoutExpired:
                            minimum_free = min(minimum_free, shutil.disk_usage(root).free)
                result.update(seconds=round(time.monotonic() - started, 3),
                              exitCode=child.returncode, output=message[-800:], pid=child.pid,
                              freeBefore=initial_free, sampledFreeDrop=initial_free-minimum_free,
                              payloadHidden=hide)
                _require(child.returncode == 0, f"{exe} exit {child.returncode}")
                readback = re.search(r"回读进程 (\d+)", message)
                _require(readback and int(readback[1]) != child.pid, "No fresh verifier")
                result["readbackPID"] = int(readback[1])
                pinned.setdefault(recovery, _directory(recovery))
                pinned.setdefault(backup, _directory(backup))
                stable()
                jt = _token(journal)
                raw = journal.read_bytes()
                _require(_token(journal) == jt and raw.endswith(b"\n") and
                         raw.splitlines()[-1].startswith(b"END "), "Unsettled journal")
                now, actual = _verify(data, expected[goal], exact=False)
                saved, original = _verify(backup, expected["A"])
                if first_backup is None:
                    first_backup = saved
                _require(saved == first_backup, "Backup identities changed")
                _require(all(now[n][:2] != live_ids[n][:2] for n in names), "Unchanged file ID")
                live_ids = now
                source = hidden if hide else payload
                _require(_directory(source) == payload_id and
                         {n: _token(source / n) for n in names} == source_ids, source)
                independent(now, saved, source_ids, programs, {"journal": jt})
                if hide:
                    move(hidden, payload)
                stable()
                result.update(goal=goal, verifiedFiles=6, dataSHA256=actual,
                              backupFiles=6, backupSHA256=original, backupIDs=_aggregate(saved),
                              journalEND=True, journalSHA256=hashlib.sha256(raw).hexdigest(),
                              staging=[], sentinelsUnchanged=True, idsDistinct=True,
                              payloadRestored=hide)
            except Exception as exc:
                record(label, passed=False, reason=repr(exc), **result)
                raise
            record(label, passed=True, **result)
