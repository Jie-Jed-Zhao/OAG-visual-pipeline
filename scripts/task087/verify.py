"""Read-only check of a pristine five-file package. No Git or executable loading."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


FILES = ('A.pack', 'Install.exe', 'README-ZH.txt', 'T.pack', 'Uninstall.exe')
NAMES = [base + ext for base in ('resources.assets', 'sharedassets1.assets', 'sharedassets2.assets')
         for ext in ('', '.resS')]
PINS = {'A': '829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c',
        'T': '2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e'}


def require(ok, why):
    if not ok:
        raise ValueError(str(why))


def identity(path, directory=False):
    require(path.is_absolute() and len(path.drive) == 2 and '..' not in path.parts, path)
    for p in (*reversed(path.parents), path):
        s = p.lstat()
        require(s.st_ino and not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                and str(p.resolve(strict=True)) == str(p), p)
        if directory or p != path:
            require(stat.S_ISDIR(s.st_mode), p)
        else:
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, p)
    return [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns]


def aggregate(mapping):
    raw = json.dumps(mapping, sort_keys=True, separators=(',', ':')).encode('ascii')
    return hashlib.sha256(raw).hexdigest()


def pack(stream, kind, expected, size):
    require(sorted(expected) == NAMES, 'unexpected CP019 file map')
    header = stream.read(1024)
    lines = header.rstrip(b'\0').decode('ascii').split('\n')
    require(len(header) == 1024 and len(lines) == 8 and not lines[-1] and
            lines[0] == f'OAGPACK1 {kind} {aggregate(expected)}', 'invalid pack header')
    whole = hashlib.sha256(header)
    remaining, actual = size - 1024, {}
    for name, row in zip(NAMES, lines[1:7]):
        n = int(row.split(' ')[1])
        require(0 < n <= remaining and row == f'{name} {n} {expected[name]}', row)
        remaining -= n
        part = hashlib.sha256()
        while n:
            buf = stream.read(min(n, 4 << 20))
            require(buf, 'truncated ' + name)
            whole.update(buf)
            part.update(buf)
            n -= len(buf)
        actual[name] = part.hexdigest()
        require(actual[name] == expected[name], 'hash mismatch: ' + name)
    require(remaining == 0 and not stream.read(1), 'unexpected trailing bytes')
    return whole.hexdigest(), aggregate(actual)


def inspect_folder(folder: Path, expected: dict):
    require(os.name == 'nt' and not ctypes.windll.shell32.IsUserAnAdmin(), 'non-admin Windows required')

    def snapshot():
        parent = identity(folder, True)
        require(sorted(p.name for p in folder.iterdir()) == list(FILES), 'expected exactly five files')
        paths = {n: identity(folder / n) for n in FILES}
        require(len({tuple(v[:2]) for v in paths.values()}) == 5, 'file ID collision')
        return parent, paths

    before, ids = snapshot()
    sizes = {n: v[2] for n, v in ids.items()}
    hashes, groups = {}, {}
    for name in FILES:
        path = folder / name
        require(identity(path) == ids[name] and sizes[name] > 0, path)
        with path.open('rb') as stream:
            if name.endswith('.pack'):
                k = name[0]
                hashes[name], groups[k] = pack(stream, k, expected[k], sizes[name])
            else:
                hashes[name] = hashlib.file_digest(stream, 'sha256').hexdigest()
    require(snapshot() == (before, ids), 'changed during verification')
    return dict(sha256=hashes, sizes=sizes, ids=ids, aggregate=groups)


def main():
    require(len(sys.argv) == 1 and sys.dont_write_bytecode and os.name == 'nt'
            and not ctypes.windll.shell32.IsUserAnAdmin(), 'run as a normal user with Python -B')
    root = Path(__file__).absolute().parents[2]

    def report(relative):
        p = root / 'reports' / relative
        before = identity(p)
        value = json.loads(p.read_bytes())
        require(identity(p) == before, p)
        return value

    maps = report('checkpoint019/evidence.json')['verified']['packages']
    recorded = report('task087/delivery.json')['inventory']['sha256']
    result = inspect_folder(Path(r'__WORK_VOLUME__\OAG-Portable'), {'A': maps['original'], 'T': maps['082']})
    require(result['sha256'] == recorded and result['aggregate'] == PINS, 'delivery mismatch')
    require(all(result['sizes'][k+'.pack'] == 2125724436 + 1024 for k in PINS), 'size mismatch')
    print(json.dumps({'status': 'PASS', 'inventory': result}, indent=2))


if __name__ == '__main__':
    main()
