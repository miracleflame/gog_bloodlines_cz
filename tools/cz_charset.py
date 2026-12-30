"""Byte encoding of Czech game text.

The game widens text bytes with the Windows ANSI codepage and later draws only the low byte of the
result, so a letter survives only if its codepage character is below U+0100.  CP1250 (Czech Windows)
and CP1252 (Western Windows) agree on 31 such letters in 0xC0-0xFF.  Twelve are Czech already; the
other eighteen Czech letters take the slots of letters Czech does not use, upper and lower case
always 0x20 apart.  The text then looks the same on both kinds of Windows.
"""
SLOTS = {'Č': 0xC7, 'Ď': 0xCE, 'Ě': 0xCB, 'Ň': 0xD7, 'Ř': 0xC2, 'Š': 0xC4, 'Ť': 0xD6, 'Ů': 0xDC, 'Ž': 0xD4}
SLOTS.update({k.lower(): v + 0x20 for k, v in list(SLOTS.items())})
SLOTS['ü'] = 0xDF                                        # foreign names; ß is not needed
SLOTS.update({c: ord(c) for c in 'áéíóúýÁÉÍÓÚÝ'})
PLAIN = {'„': '"', '“': '"', '”': '"', '»': '"', '«': '"', '’': "'", '‘': "'", '‚': "'", '´': "'", '–': '-', '—': '-', '…': '...',
         '\u00a0': ' ', '©': '(c)', 'ç': 'c', 'ł': 'l', 'ľ': 'l', 'ŕ': 'r'}

def encode(text):
    """bytes for the game's 8-bit files; raises on letters the fonts cannot show"""
    out = bytearray()
    for ch in text:
        for c in PLAIN.get(ch, ch):
            if c in SLOTS: out.append(SLOTS[c])
            elif ord(c) < 128: out.append(ord(c))
            else: raise ValueError(f'no slot for {c!r} (U+{ord(c):04X})')
    return bytes(out)

def encode_wide(text):
    """the same for UTF-16 files (gameui_english.txt)"""
    return b'\xff\xfe' + encode(text).decode('latin-1').encode('utf-16-le')
