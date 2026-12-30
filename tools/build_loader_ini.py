"""Writes the Czech localization.ini of the UP 12 loader (goes to Unofficial_Patch/cfg/).

usage: build_loader_ini.py <output file>
Texts keep the length limits noted in the loader's own localization.ini.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cz_charset import encode, SLOTS

SETTINGS = {'Translate DLL Texts': 1, 'Translate Effects': 1, 'Fix System Fonts': 0, 'Dollar Position Fix': 0, 'Swap Terminals Menu': 0,
            'Skip Intro X-Shift': 0, 'Use Smaller Fonts': 2, 'Use Localized Fonts': 1}
# 'Loading' is drawn in the system Arial, not in the game's fonts: only letters that need no slot (á é í ó ú ý)
TEXTS = {'Loading': ('Nahrávám...', 100), 'Autosave': ('Automaticky uložená pozice', 35), 'Quick Save': ('Rychle uložená pozice', 35),
         'Current': ('Aktuální', 15), 'Name': ('Jméno:', 15), 'Unnamed': ('Neznámý', 15), 'Cut': ('Vyjmout', 15), 'Copy': ('Kopírovat', 15),
         'Paste': ('Vložit', 15), 'Press 1': ('(pokračujte klávesou 1)', 35), 'Date Days': ('Ne Po Út St Čt Pá So ', 21),
         'Date Months': ('LedÚnoBřeDubKvěČvnČvcSrpZářŘíjLisPro', 36), 'Dlg Error': ('Nemám žádnou platnou odpověď.', 100),
         'Continue Enter': ('Pokračujte stisknutím klávesy Enter', 127), 'Continue Space': ('Pokračujte stisknutím mezerníku', 127),
         'Continue Click': ('Pokračujte kliknutím levým tlačítkem myši', 127)}
EFFECTS = {'Min': 'Min.', 'Max': 'Max.', 'Duration': 'Trvání', 'Damage': 'Poškození', 'Cost': 'Cena', 'ValueEffect': 'Hodnota'}

# terminal letters: 6 rows (capitals) / 5 rows (small), accents go above
UP = {'A': '.###. #...# ##### #...# #...# #...#', 'C': '.###. #...# #.... #.... #...# .###.', 'D': '####. #...# #...# #...# #...# ####.',
      'E': '##### #.... ####. #.... #.... #####', 'I': '.###. ..#.. ..#.. ..#.. ..#.. .###.', 'N': '#...# ##..# #.#.# #..## #...# #...#',
      'O': '.###. #...# #...# #...# #...# .###.', 'R': '####. #...# #...# ####. #..#. #...#', 'S': '.#### #.... .###. ....# ....# ####.',
      'T': '##### ..#.. ..#.. ..#.. ..#.. ..#..', 'U': '#...# #...# #...# #...# #...# .###.', 'Y': '#...# #...# .#.#. ..#.. ..#.. ..#..',
      'Z': '##### ...#. ..#.. .#... #.... #####'}
LOW = {'a': '.###. ....# .#### #...# .####', 'c': '.#### #.... #.... #.... .####', 'e': '.###. #...# ##### #.... .###.',
       'i': '.##.. ..#.. ..#.. ..#.. .###.', 'n': '####. #...# #...# #...# #...#', 'o': '.###. #...# #...# #...# .###.',
       'r': '#.##. ##..# #.... #.... #....', 's': '.#### #.... .###. ....# ####.', 'u': '#...# #...# #...# #..## .##.#',
       'z': '##### ...#. ..#.. .#... #####'}
WHOLE = {'ď': '...#.# ...#.# .###.. #..#.. #..#.. #..#.. .####.', 'ť': '.#...# .#...# ####.. .#.... .#.... .#..#. ..##..',
         'ý': '...#. ..#.. #...# #...# .#### ....# .###.', 'ü': '.#.#. ..... #...# #...# #...# #..## .##.#'}
MARK = {'´': ('...#.', '..#..'), 'ˇ': ('.#.#.', '..#..'), '°': ('..#..', '.#.#.', '..#..')}
BASE = {**dict(zip('áéíóúýÁÉÍÓÚÝ', 'aeiouyAEIOUY')), **dict(zip('čďěňřšťůžČĎĚŇŘŠŤŮŽ', 'cdenrstuzCDENRSTUZ'))}

def grid(ch):
    if ch in WHOLE: rows = WHOLE[ch].split()
    else:
        m = MARK['´' if ch in 'áéíóúýÁÉÍÓÚÝ' else '°' if ch in 'ůŮ' else 'ˇ']; b = BASE[ch]
        if b.isupper(): rows = [m[-1] if ch == 'Ů' else m[0]] + UP[b].split()
        elif ch == 'ů': rows = ['..#..', '.#.#.', '..#..'] + LOW[b].split()[1:]   # the ring takes one row of the letter
        else: rows = list(m) + LOW[b].split()
    rows = [('.' + r).ljust(8, '.') for r in rows] + ['........']
    assert len(rows) == 8 and all(len(r) == 8 for r in rows), ch
    return [r.replace('.', '_') for r in rows]

def build():
    assert not set(TEXTS['Loading'][0].lower()) & set('čďěňřšťůžü')
    chars = sorted(SLOTS, key=SLOTS.get); out = ['; Czech texts and terminal letters for the UP 12 loader, made by tools/build_loader_ini.py', '', '[Settings]']
    out += [f'{k} = {v}' for k, v in SETTINGS.items()] + ['', '[Internal Texts]']
    for k, (v, n) in TEXTS.items():
        assert len(encode(v)) <= n, k
        out.append(f'{k} = {v}')
    assert len(TEXTS['Date Days'][0]) == 21 and len(TEXTS['Date Months'][0]) == 36
    out += ['', '[TraitEffect Texts]'] + [f'{k}={v}' for k, v in EFFECTS.items()]
    out += ['', '[Terminals Font]', 'Characters Index = ' + ''.join(chars), '', '[Terminals Characters]']
    for i in range(0, len(chars), 10): out += [''] + ['  '.join(r) for r in zip(*map(grid, chars[i:i + 10]))]
    return encode('\r\n'.join(out) + '\r\n')

if __name__ == '__main__':
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True); open(sys.argv[1], 'wb').write(build())
