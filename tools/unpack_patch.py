"""Unpacks the text, sound and scene files of VTMBup120.exe that tools/build.py needs.

usage: unpack_patch.py <VTMBup120.exe> <output folder>      -> <output>/basic, <output>/plus

The patch is an Inno Setup 5.5.7 installer.  Offsets below fit exactly this one file, so its SHA-1 is checked.
"""
import hashlib, lzma, os, struct, sys, zlib

SHA1 = '38f7777475a0e955f1b50196edbd044478c3c203'
LOADER_TABLE = b'rDlPtS'
COUNTS, FIRST_TYPE = 284669 + 32, 297014                    # positions in the unpacked header
WANTED = ('.lip', '.dlg', '.txt', '.lst', '.vcd', '.mp3', '.wav', '.res', '.ini', '.cfg')

def block(f):
    _, size, packed = struct.unpack('<IIB', f.read(9))
    raw, data, i = f.read(size), b'', 0
    while i < len(raw):
        crc, = struct.unpack_from('<I', raw, i); chunk = raw[i + 4:i + 4100]
        if zlib.crc32(chunk) != crc: sys.exit('damaged file')
        data += chunk; i += 4 + len(chunk)
    if not packed: return data
    p = data[0]
    lz = {'id': lzma.FILTER_LZMA1, 'lc': p % 9, 'lp': p // 9 % 5, 'pb': p // 45, 'dict_size': struct.unpack_from('<I', data, 1)[0]}
    return lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[lz]).decompress(data[5:])

def file_list(head):
    """[(component, target path, index into the data table)]"""
    kinds = 'lang msg perm type comp task dir file loc'.split()
    count = dict(zip(kinds, struct.unpack_from('<9I', head, COUNTS))); p = FIRST_TYPE; out = []
    def strings(n):
        nonlocal p; r = []
        for _ in range(n):
            size, = struct.unpack_from('<I', head, p); r.append(head[p + 4:p + 4 + size].decode('cp1252')); p += 4 + size
        return r
    for _ in range(count['type']): strings(4); p += 30
    for _ in range(count['comp']): strings(5); p += 42
    for _ in range(count['file']):
        s = strings(10); loc, = struct.unpack_from('<i', head, p + 20); p += 43
        if loc >= 0: out.append((s[4], s[1], loc))
    return out, count['loc']

def main(exe, out):
    out = os.path.abspath(out)
    with open(exe, 'rb') as f:
        if hashlib.file_digest(f, 'sha1').hexdigest() != SHA1: sys.exit(f'{exe} is not the original VTMBup120.exe')
        f.seek(0); start = f.read(65536); at = start.find(LOADER_TABLE)
        header, data = struct.unpack_from('<2I', start, at + 12 + 20)
        f.seek(header + 64); head, table = block(f), block(f)
        files, n = file_list(head); targets = {}
        for comp, dst, loc in files:
            if comp in ('basic', 'plus') and dst.startswith('{app}\\Unofficial_Patch\\') and dst.lower().endswith(WANTED):
                targets.setdefault(loc, []).append((comp, dst[6:]))
        places = []
        for i in targets:
            offset, size = struct.unpack_from('<qq', table, i * 74 + 12); places.append((offset, size, table[i * 74 + 36:i * 74 + 56], i))
        f.seek(data)
        if f.read(4) != b'zlb\x1a': sys.exit('unexpected data')
        p = f.read(1)[0]; size = 0xffffffff if p == 40 else (2 | p & 1) << (p // 2 + 11)
        lz = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA2, 'dict_size': size}])
        buf, pos, done = bytearray(), 0, 0
        def fill():
            buf.extend(lz.decompress(f.read(1 << 20) if lz.needs_input else b'', 1 << 22))
        for offset, size, sha, i in sorted(places):
            while pos < offset:                                   # skip what is not wanted
                if not buf: fill()
                step = min(len(buf), offset - pos); del buf[:step]; pos += step
            while len(buf) < size: fill()
            d = bytes(buf[:size]); del buf[:size]; pos += size
            if hashlib.sha1(d).digest() != sha: sys.exit(f'damaged: {targets[i][0][1]}')
            for comp, name in targets[i]:
                t = os.path.abspath(os.path.join(out, comp, name.replace('\\', os.sep)))
                if not t.startswith(out + os.sep): sys.exit(f'bad path {name}')
                os.makedirs(os.path.dirname(t), exist_ok=True); open(t, 'wb').write(d); done += 1
    print(done, 'files unpacked to', out)

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
