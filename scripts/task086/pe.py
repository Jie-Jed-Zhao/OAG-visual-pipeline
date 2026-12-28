"""Offline inspection of this build's bytes. No executable mapping or process launch."""
import hashlib
import json
import struct
import xml.etree.ElementTree as ET


def require(ok, description):
    if not ok:
        raise ValueError('PE inspection failed: ' + str(description))


class Image:
    """Decode only the PE32+ fields needed by the release checks."""
    def __init__(self, data):
        self.data = data
        pe = self.u32(0x3c)
        require(data[:2] == b'MZ' and data[pe:pe+4] == b'PE\0\0', 'signature')
        machine, count, _, _, _, opt_size, flags = struct.unpack_from('<HHIIIHH', data, pe+4)
        self.opt = pe+24
        require(machine == 0x8664 and flags & 2 and not flags & 0x2000, 'AMD64 executable')
        require(opt_size >= 112+15*8 and self.u16(self.opt) == 0x20b and
                self.u16(self.opt+68) == 3 and self.u32(self.opt+108) >= 15,
                'PE32+ console')
        self.sections = [struct.unpack_from('<III', data, self.opt+opt_size+40*i+12)
                         for i in range(count)]
        require(self.directory(13) == self.directory(14) == (0, 0), 'delay imports or CLR')

    def u16(self, pos):
        return struct.unpack_from('<H', self.data, pos)[0]

    def u32(self, pos):
        return struct.unpack_from('<I', self.data, pos)[0]

    def directory(self, i):
        return struct.unpack_from('<II', self.data, self.opt+112+8*i)

    def offset(self, rva, length=1):
        matches = [raw+rva-start for start, size, raw in self.sections
                   if start <= rva and rva+length <= start+size]
        require(length and len(matches) == 1 and matches[0]+length <= len(self.data), 'RVA')
        return matches[0]

    def imports(self):
        rva, size = self.directory(1)
        start = self.offset(rva, size)
        result = set()
        for pos in range(start, start+size-19, 20):
            if self.data[pos:pos+20] == bytes(20):
                require({'kernel32.dll', 'bcrypt.dll'} <= result <=
                        {'kernel32.dll', 'bcrypt.dll', 'user32.dll', 'advapi32.dll'}, result)
                return sorted(result)
            p = self.offset(self.u32(pos+12))
            end = self.data.index(b'\0', p, p+256)
            result.add(self.data[p:end].decode('ascii').lower())
        raise ValueError('Unterminated PE import directory')

    def manifest(self):
        base, size = self.directory(2)
        root = self.offset(base, size)

        def item(rel, key):
            require(rel+16 <= size, 'resource header')
            count = self.u16(root+rel+12)+self.u16(root+rel+14)
            require(rel+16+count*8 <= size, 'resource entries')
            rows = [struct.unpack_from('<II', self.data, root+rel+16+8*i) for i in range(count)]
            values = [v for k, v in rows if key is None or key == k]
            require(len(values) == 1 and bool(values[0] & 0x80000000) == (key is not None),
                    'manifest resource')
            return values[0] & 0x7fffffff

        leaf = item(item(item(0, 24), 1), None)  # RT_MANIFEST / CREATEPROCESS_MANIFEST_RESOURCE_ID
        require(leaf+16 <= size, 'resource data')
        rva, length = struct.unpack_from('<II', self.data, root+leaf)
        pos = self.offset(rva, length)
        raw = self.data[pos:pos+length]
        levels = ET.fromstring(raw).findall('.//{*}requestedExecutionLevel')
        require(len(levels) == 1 and levels[0].get('level') == 'asInvoker' and
                levels[0].get('uiAccess') == 'false', 'privilege manifest')
        return dict(level='asInvoker', uiAccess=False, sha256=hashlib.sha256(raw).hexdigest())


def inspect_pe(path, expected, kind):
    require(kind in ('release', 'small', 'full'), kind)
    data = path.read_bytes()
    image = Image(data)
    imports, manifest = image.imports(), image.manifest()
    names = [n+s for n in ('resources.assets', 'sharedassets1.assets', 'sharedassets2.assets')
             for s in ('', '.resS')]
    require(all(n.encode('utf-16le') in data for n in names), 'embedded file names')
    pins = {}
    for k in ('A', 'T'):
        require(sorted(expected[k]) == names, k)
        buf = json.dumps(expected[k], sort_keys=True, separators=(',', ':')).encode('ascii')
        pins[k] = hashlib.sha256(buf).hexdigest()
        for value in [pins[k], *expected[k].values()]:
            require(value.encode('ascii') in data, 'missing '+k+' pin '+value)
    require(b'2026000' in data and b'22403730' in data, 'Steam IDs')

    # These are byte patterns only. Never open the paths in the profile.
    apps = r'__GAME_VOLUME__\Steam\steamapps'
    fixed = [apps, apps+r'\appmanifest_2026000.acf',
             apps+r'\common\Our Adventurer Guild\Our Adventuring Guild_Data',
             r'__WORK_VOLUME__\OAG-Recovery\2026000\22403730', r'__WORK_VOLUME__\OAG-Recovery\logs\2026000\22403730']
    markers = ['fault.txt', 'backup-space', 'stage-space', 'MockGame.exe', 'binding.txt',
               '隔离测试', r'__WORK_VOLUME__\OAG-Workspace', 'ScopeCppSDK', 'task085', 'task086', '--target',
               'fixture.hpp', 'binding.hpp', 'OAG_FAULT_TEST']
    lowered = data.lower()

    def embedded(pattern):
        return any(pattern.encode(enc).lower() in lowered for enc in ('utf-8', 'utf-16le'))

    hits = [m for m in markers if embedded(m)]
    if kind == 'release':
        fixed.append('Our Adventuring Guild.exe')
        for text in fixed:
            require(text.encode('utf-16le') in data, 'missing profile literal '+text)
        require(not hits, 'unexpected test/development literals '+str(hits))
    else:
        require(not any(embedded(m) for m in (apps, r'__WORK_VOLUME__\OAG-Recovery')), 'live path in test')
        require(embedded('OAG086MockGame.exe') and embedded('binding.txt'), 'fixture identity')
    return dict(sha256=hashlib.sha256(data).hexdigest(), kind=kind, machine='8664',
                image='PE32+ console', imports=imports, delayImports=False, clr=False,
                manifest=manifest, aggregatePins=pins, filePins=12, app='2026000', build='22403730',
                liveLiterals=fixed if kind == 'release' else [], testMarkers=hits,
                scannedMarkers=markers, inspection='offline raw bytes')
