"""Builds the files the installer copies over UP 12.0.

usage: build.py <extracted VTMBup120> <output folder>

<extracted VTMBup120> has the folders basic and plus, each with an Unofficial_Patch folder.
Output: basic/ and plus/ (both go to <game>/Unofficial_Patch) and female.iss, installer
entries that copy line..._col_e.mp3 to line..._col_f.mp3 in the player's game.
"""
import os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_loader_ini, lips
from cz_charset import encode, encode_wide

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TEXT = ('.dlg', '.txt', '.lst')
WIDE = ('resource/gameui_english.txt',)
WRAP_SAFE = True                                     # UTF-16 subtitles, as UP 12.0 has them

def tree(root):
    return {os.path.relpath(os.path.join(d, f), root).replace('\\', '/').lower(): os.path.join(d, f)
            for d, _, files in os.walk(root) for f in files}

def text(path):
    b = open(path, 'rb').read()
    for enc in ('utf-16',) if b[:2] == b'\xff\xfe' else ('utf-8-sig', 'cp1252'):
        try: return b.decode(enc)
        except UnicodeDecodeError: pass
    raise ValueError(path)

def dialogue(path):
    rows = {}
    for line in text(path).splitlines():
        row = [c.strip() for c in re.findall(r'\{([^{}]*)\}', line)]
        if len(row) > 12 and row[0].isdigit(): rows[row[0]] = row
    return rows

def crlf(s): return s.replace('\r\n', '\n').replace('\n', '\r\n')

class Build:
    def __init__(self, up, out):
        self.out, self.notes = out, []
        self.cz = {v: tree(os.path.join(REPO, d)) for v, d in (('basic', 'UPbasicCZ'), ('plus', 'UPplusCZ'))}
        self.up = {v: tree(os.path.join(up, v, 'Unofficial_Patch')) for v in ('basic', 'plus')}
        if not all(self.up.values()): sys.exit(f'{up} does not contain the extracted patch (basic, plus)')
        self.rows = {}

    def write(self, version, name, data):
        p = os.path.join(self.out, version, name); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)

    def files(self, version):
        for k, p in self.cz[version].items():
            if k.endswith('.lip'): continue
            if k in WIDE: self.write(version, k, encode_wide(crlf(text(p))))
            elif k.endswith(TEXT):
                try: self.write(version, k, encode(crlf(text(p))))
                except ValueError as e: self.notes.append(f'{k}: {e}')
            else: self.write(version, k, open(p, 'rb').read())

    def lines(self, tables, name):
        k = (id(tables), name)
        if k not in self.rows: self.rows[k] = dialogue(tables[name]) if name in tables else {}
        return self.rows[k]

    def dlg_text(self, name, english):
        m = lips.DLG_LINE.match(name)
        if not m: return None
        cz = self.lines(self.cz['basic'], m[1] + '.dlg').get(m[2])
        if not cz: return None
        en = self.lines(self.up['basic'], m[1] + '.dlg').get(m[2], cz)
        col = lips.pick_column(m[3], english, en)
        return lips.spoken(cz[col] or cz[lips.MALE]) or None

    def subtitles(self, version):
        cz, up, n = self.cz[version], self.up[version], 0
        for name in sorted(set(k for k in {**cz, **up} if k.endswith('.lip'))):
            own = open(cz[name], 'rb').read() if name in cz else None
            base = open(up[name], 'rb').read() if name in up else own
            en, mine = lips.phrases(base), lips.phrases(own) if own else []
            if not en: continue
            if own and not mine and b'PHRASE char 99 ' in own:                    # hidden sighs: PHRASE char 99 CITOSLOVCE "..."
                self.write(version, name, encode(own.decode('utf-8'))); n += 1; continue
            m = lips.DLG_LINE.match(name)
            row = m and self.lines(up, m[1] + '.dlg').get(m[2])
            if m and version == 'basic' and not own and not (row and row[1]): continue        # cut content, never heard
            t = self.dlg_text(name, en[0][3]) if len(en) == 1 else None
            t = lips.SPOKEN.get(name.split('dlg/', 1)[-1], t)
            if t: texts = [None if en[0][2] == 99 else t]
            elif mine:
                if len(mine) != len(en): base = own                      # own timing, e.g. the radio
                texts = [None if c == 99 else s for _, _, c, s, _ in mine]
            else:
                if re.search('[A-Za-z]{3}', en[0][3]): self.notes.append(f'{name}: no Czech for "{en[0][3][:60]}"')
                continue
            try: self.write(version, name, lips.speaker(lips.rewrite(base, texts, WRAP_SAFE), own)); n += 1
            except ValueError as e: self.notes.append(f'{name}: {e}')
        return n

    def female(self):
        """feminine lines without a sound of their own: subtitle here, the sound is copied by the installer"""
        out = []
        for name in sorted(k for k in self.cz['basic'] if re.search(r'/line\d+_col_f\.vcd$', k)):
            stem = name[:-5]; m = lips.DLG_LINE.match(name[:-3] + 'lip'); cz = self.lines(self.cz['basic'], m[1] + '.dlg').get(m[2])
            if not cz or name[:-3] + 'mp3' in self.up['basic']: self.notes.append(f'{name}: not needed'); continue
            out.append(stem); src = self.up['basic'].get(stem + 'e.lip')
            if src and cz[2]:
                base = open(src, 'rb').read(); k = len(lips.phrases(base))
                if k == 1: self.write('basic', stem + 'f.lip', lips.speaker(lips.rewrite(base, [lips.spoken(cz[2])], WRAP_SAFE), None))
        with open(os.path.join(self.out, 'female.iss'), 'w', encoding='ascii', newline='') as f:
            f.write('[Files]\r\n')
            for stem in out:
                stem = stem.replace('/', '\\'); folder, name = stem.rsplit('\\', 1)
                for place in ('Unofficial_Patch', 'Vampire'):         # the patch has some sounds, the game the rest
                    f.write(f'Source: "{{app}}\\{place}\\{stem}e.mp3"; DestDir: "{{app}}\\Unofficial_Patch\\{folder}"; DestName: "{name}f.mp3"; Flags: external skipifsourcedoesntexist {"ignoreversion" if place == "Unofficial_Patch" else "onlyifdoesntexist"}\r\n')
        return len(out)

    def run(self):
        if os.path.exists(self.out):
            if os.listdir(self.out) and not os.path.exists(os.path.join(self.out, 'female.iss')): sys.exit(f'{self.out} is not an output folder of this script')
            shutil.rmtree(self.out)
        for v in ('basic', 'plus'): self.files(v); print(v, 'subtitles', self.subtitles(v))
        self.write('basic', 'cfg/localization.ini', build_loader_ini.build())
        print('female variants', self.female())
        for v in ('basic', 'plus'): t = tree(os.path.join(self.out, v)); print(v, len(t), 'files', sum(map(os.path.getsize, t.values())) >> 20, 'MB')
        print(*self.notes, sep='\n')

if __name__ == '__main__': Build(sys.argv[1], sys.argv[2]).run()
