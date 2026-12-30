"""Adds Czech letters to the game's bitmap fonts (materials/fonts/*.fnt).

usage: bake_fonts.py <Vampire dir with pack*.vpk> <UP 12 Unofficial_Patch dir> <output Unofficial_Patch dir>

Original glyphs and texture pages stay untouched.  Each font gets one extra page with composed
letters: base letter from the game's own font, accent from the matching TTF in Installer/czfonts.
The byte->glyph table then points the slots of cz_charset.SLOTS to these letters.
"""
import os, re, struct, sys, glob, io
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFont, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpk
from ttx import load_tex, save_tex
from cz_charset import SLOTS

LETTERS = {**dict(zip('čďěňřšťůžČĎĚŇŘŠŤŮŽ', 'cdenrstuzCDENRSTUZ')),
           **dict(zip('áéíóúýÁÉÍÓÚÝ', 'aeiouyAEIOUY'))}
TTF = {'tahoma': 'Tahoma', 'vamp_dialog_base': 'Tahoma', 'vamp_lcd': 'Tahoma', 'times_new_roman': 'TimesNewRoman',
       'trebuchet_ms': 'Trebuchet', 'vamp_mainfont': 'Precolator', 'vamp_plain': 'Dominican', 'vamp_small': 'Copperplate',
       'vamp_handwriting1': 'DomesticManners', 'vamp_dialog_intimidate': 'Intimidation', 'vamp_dialog_malkavian': 'Malkavian',
       'vamp_dialog_dementation': 'Dementation2', 'vamp_dialog_domination': 'Domination',
       'vamp_dialog_persuasion': 'Persuasion', 'vamp_dialog_seduction': 'Seduction'}

class Files:
    """materials/fonts as the engine sees it: loose UP files first, then the VPKs."""
    def __init__(s, game, up, tmp):
        s.up, s.tmp, s.idx = os.path.join(up, 'materials', 'fonts'), tmp, {}
        for p in sorted(glob.glob(os.path.join(game, 'pack*.vpk'))):
            for n, off, sz in vpk.ls(p):
                if n.lower().startswith('materials/fonts/'): s.idx[n.lower().split('/')[-1]] = (p, off, sz)
        s.loose = {f.lower(): os.path.join(s.up, f) for f in os.listdir(s.up)}
    def names(s): return sorted({f for f in list(s.idx) + list(s.loose) if f.endswith('.fnt')})
    def read(s, n):
        n = n.lower()
        if n in s.loose: return open(s.loose[n], 'rb').read()
        p, off, sz = s.idx[n]
        with open(p, 'rb') as f: f.seek(off); return f.read(sz)

class Font:
    def __init__(s, files, name):
        s.name, d = name, files.read(name + '.fnt')
        s.h = list(struct.unpack_from('<9I', d)); s.table = d[0x24:0x124]
        assert s.h[8] == 0x124 and s.h[2] == 1, name
        s.g = [d[i:i + 44] for i in range(0x124, s.h[1], 44)]; s.tail = d[s.h[1]:]
        s.pages = []
        for i in range(s.h[0]):
            t = re.search(rb'(?i)"\$basetexture"\s+"([^"]+)"', files.read(f'{name}-page{i}.vmt')).group(1).decode().replace('\\', '/').split('/')[-1]
            for e in ('.tth', '.ttz'):
                q = os.path.join(files.tmp, f'{name}-{i}{e}'); open(q, 'wb').write(files.read(t + e))
            s.pages.append(load_tex(os.path.join(files.tmp, f'{name}-{i}'))[..., 3])
    def glyph(s, ch):
        """alpha bitmap at metric size, A, C, top row relative to the baseline"""
        r = s.g[s.table[ord(ch)]]; a, _, c, _ = struct.unpack_from('<4b', r, 16); y0, y1, pg, w = struct.unpack_from('<4h', r, 20)
        t = s.pages[pg]; H, W = t.shape; u = struct.unpack_from('<4f', r, 28)
        x0, v0, x1, v1 = [int(round(k)) for k in (u[0] * W, u[1] * H, u[2] * W, u[3] * H)]
        b = t[v0:v1, x0:x1]
        if b.shape != (y1 - y0, w): b = np.asarray(Image.fromarray(b).resize((w, y1 - y0), Image.BILINEAR))
        return b, a, c, y0

def is_box(f, ch):
    """fonts without the letter hold the TrueType 'missing' box there, same bitmap as in thorn's slot"""
    a, b = f.glyph(ch)[0], f.glyph('\xfe')[0]; return a.shape == b.shape and bool((a == b).all())

def ttf_draw(font, ch, box):
    im = Image.new('L', box); ImageDraw.Draw(im).text((box[0] // 4, box[1] * 2 // 3), ch, 255, font=font, anchor='ls'); return np.asarray(im)

def bbox(a, t=40):
    ys, xs = np.where(a > t); return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else None

def accent(f, path, size, ch, base, want):
    """accent bitmap of ch in the TTF, its centre offset from the base letter and gap above it"""
    box = (max(64, (f.h[4] + f.h[5]) * 6), max(64, (f.h[4] + f.h[5]) * 5)); bl = box[1] * 2 // 3
    ft = ImageFont.truetype(path, max(4, size)); plain, acc = ttf_draw(ft, base, box), ttf_draw(ft, ch, box); pb = bbox(plain)
    if ch in 'ďť' and base != 'c':                       # apostrophe-like caron right of the stem
        d = acc.copy()
        stem = np.where(plain[pb[1]:pb[1] + max(2, (pb[3] - pb[1]) // 4)].max(0) > 40)[0].max() + 1
        d[:, :stem + (1 if ch == 'ď' else 0)] = 0; d[bl - int(want * .45):] = 0
        lit = np.where(d.max(0) > 90)[0]                 # last run of lit columns = the caron itself
        if len(lit):
            k = len(lit) - 1
            while k and lit[k] - lit[k - 1] == 1: k -= 1
            d[:, :lit[k]] = 0
    else:
        d = acc.copy(); d[(bl - want) if base == 'i' else pb[1]:] = 0
    q = bbox(d)
    if q is None: return None
    m = d[q[1]:q[3], q[0]:q[2]][:max(3, int(f.h[4] * .45))]
    if (f.glyph(base)[0] > 127).mean() > 1.25 * (plain[pb[1]:pb[3], pb[0]:pb[2]] > 127).mean() and f.h[4] > 14:   # synthetic bold
        m = np.maximum(np.pad(m, ((0, 0), (0, 1))), np.pad(m, ((0, 0), (1, 0))))
    if base.isupper() and q[3] >= pb[1]: return None     # accent merged with the letter
    return m, ((q[0] + q[2]) - (pb[0] + pb[2])) / 2 / max(1, pb[2] - pb[0]), max(1, (bl - want if base == 'i' else pb[1]) - q[3])

def compose(f, path, ch, base):
    b, A, C, top = f.glyph(base); h, w = b.shape
    ref = 'x' if base.islower() else 'H'
    want = -f.glyph(ref)[3]; size = float(f.h[4] + f.h[5]); box = (max(64, int(size) * 6), max(64, int(size) * 5))
    for _ in range(4):                                   # match the height of x / H
        q = bbox(ttf_draw(ImageFont.truetype(path, max(4, size)), ref, box)); size = min(size * want / max(1, q[3] - q[1]), f.h[4] * 3)
    side = ch in 'ďť' and -f.glyph('d')[3] > 1.15 * -f.glyph('x')[3]      # small caps get a caron above
    if ch in 'ďť' and not side: r = accent(f, path, size, 'č', 'c', want); r = r and (r[0], 0, r[2])
    else: r = accent(f, path, size, ch, base, want)
    if base.isupper():                                   # some fonts squeeze the accent of capitals
        low = accent(f, path, size, 'š' if ch in 'ĎŤ' else ch.lower(), 's' if ch in 'ĎŤ' else base.lower(), want)
        if r is None or low and r[0].shape[0] < low[0].shape[0]: r = low and (low[0], 0, 1)
    if r is None and side:                               # no usable shape: apostrophe of the font itself
        g = f.glyph("'"); r = (g[0], 0, 1)
    if r is None: raise ValueError(f'{f.name}: no accent for {ch}')
    m, shift, gap = r; mh, mw = m.shape
    if side:
        x = w + (1 if f.h[4] > 20 else 0); y = min(top, -want - mh // 3)
    else:
        x = int(round((w - mw) / 2 + shift * w * .5)); y = (-want if base == 'i' else top) - gap - mh
    L, T = min(0, x), min(top, y); W, H = max(w, x + mw) - L, max(top + h, y + mh) - T
    out = np.zeros((H, W), np.uint8); src = b.copy()
    if base == 'i': src[:max(0, -want - top)] = 0        # drop the dot
    out[top - T:top - T + h, -L:-L + w] = src
    z = out[y - T:y - T + mh, x - L:x - L + mw]; np.maximum(z, m, out=z)
    ys = np.where(out.max(1) > 0)[0]; out = out[ys[0]:ys[-1] + 1]; T += int(ys[0])
    return out, A + L, min(C, 0) if side else C - max(0, x + mw - w), T

def bake(files, name, out, fontdir):
    f = Font(files, name); path = os.path.join(fontdir, f"VTMB_{TTF[re.sub(r'(_[0-9]+){3}$', '', name)]}_IS.ttf")
    default = f.table[1]; have = {}
    for ch in LETTERS:                                   # Latin-1 / CP1252 letters the font already has
        try: b = ch.encode('cp1252')[0]
        except UnicodeEncodeError: continue
        if f.table[b] != default and not (ch in 'ýÝ' and is_box(f, ch)): have[ch] = f.table[b]
    new = {ch: compose(f, path, ch, LETTERS[ch]) for ch in LETTERS if ch not in have}
    size = 64; items = sorted(new, key=lambda c: -new[c][0].shape[0])
    while True:                                          # shelf packing
        pos, x, y, row, ok = {}, 1, 1, 0, True
        for c in items:
            h, w = new[c][0].shape
            if x + w + 1 > size: x, y, row = 1, y + row + 1, 0
            if x + w + 1 > size or y + h + 1 > size: ok = False; break
            pos[c] = (x, y); x += w + 1; row = max(row, h)
        if ok: break
        size *= 2
    page = np.full((size, size, 4), 255, np.uint8); page[..., 3] = 0; pg = f.h[0]; assert pg < 16, name
    for c in items:
        b, A, C, top = new[c]; h, w = b.shape; x, y = pos[c]; page[y:y + h, x:x + w, 3] = b
        have[c] = len(f.g); f.g.append(bytes(16) + struct.pack('<4b4h4f', A, max(-128, min(127, w)), C, 0, top, top + h, pg, w, x / size, y / size, (x + w) / size, (y + h) / size))
    assert len(f.g) <= 256, name
    have['ü'] = f.table[0xFC]
    t = bytearray(f.table)
    for c, b in SLOTS.items(): t[b] = have[c]
    g0 = 0x124; end = g0 + 44 * len(f.g); n = f.h[0]
    h = [n + 1, end, 1, *f.h[3:7], f.h[7], g0]
    h[6] = max(f.h[6], *(v[0].shape[1] for v in new.values()))
    d = os.path.join(out, 'materials', 'fonts'); base = f'{name}-page{n}'
    open(os.path.join(d, name + '.fnt'), 'wb').write(struct.pack('<9I', *h) + t + b''.join(f.g) + f.tail)
    save_tex(os.path.join(d, base), page)
    open(os.path.join(d, base + '.vmt'), 'w', newline='\r\n').write('UnlitGeneric\n{\n      "$basetexture"   "fonts/%s"\n      "$ignorez" "1"\n      "$translucent" "1"\n      "$vertexcolor" "1"\n      "$vertexalpha" "1"\n      "$no_fullbright" "1"\n}\n' % base)
    return name, len(new), size

_f = None
def _init(*a): global _f; _f = Files(*a)
def _job(a):
    try: return bake(_f, *a)
    except Exception as e: return a[0], repr(e), 0

if __name__ == '__main__':
    import tempfile
    game, up, out = sys.argv[1:4]; os.makedirs(os.path.join(out, 'materials', 'fonts'), exist_ok=True)
    fd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Installer', 'czfonts')
    with tempfile.TemporaryDirectory() as tmp:
        todo = [n[:-4] for n in Files(game, up, tmp).names() if re.sub(r'(_[0-9]+){3}$', '', n[:-4]) in TTF]
        with ProcessPoolExecutor(8, initializer=_init, initargs=(game, up, tmp)) as ex: res = list(ex.map(_job, [(n, out, fd) for n in todo]))
    bad = [r for r in res if isinstance(r[1], str)]
    print(len(res) - len(bad), 'fonts baked'); [print('FAILED', *b) for b in bad]; sys.exit(bool(bad))
