"""Subtitle files (.lip) of spoken lines.

A subtitle is shown only when the number in its PHRASE line fits the text:
  PHRASE char <letters with quotes> "text" <start> <end>
  PHRASE unicode <bytes with quotes> "UTF-16 text" <start> <end>
The Czech files use 99 on purpose where a line should have no subtitle (foreign-language mumbling).
Dialogue lines (sound/character/dlg/<talk>/line<id>_col_<e|f|m|n>.lip) take their text from the Czech .dlg.
"""
import difflib, re
from cz_charset import encode

PHRASE = re.compile(rb'PHRASE (char|unicode) (\d+) ')
TAIL = re.compile(rb' ?([\d.]+) +([\d.]+)')
DLG_LINE = re.compile(r'sound/character/(dlg/.*)/line(\d+)_col_(\w)\.lip$')
MALE, FEMALE, MALKAVIAN = 1, 2, 12

# sounds that do not speak the text of their .dlg line
SPOKEN = {
    # background muttering over the prince's speech; the English subtitle is <Mutters to self>
    'main characters/nines/line907_col_e.lip': '<Mumlá si pro sebe>',
    # begins in the middle of the line
    'downtown la/prince1/line1015_col_m.lip': 'Jsme tady, protože zákony naší společnosti - zákony, které jsou samotným základem naší existence - byly porušeny. '
        'Jako princ tohoto města mám podle zákonů Kamarilly pravomoc udělovat, případně neudělovat svolení k vytváření potomstva.',
}

def spoken(text):
    """dialogue text without the notes for actors"""
    return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()

def phrases(data):
    """[(start, end of the PHRASE entry, count, text, times)]"""
    out, pos = [], 0
    while (m := PHRASE.search(data, pos)):
        n, at = int(m[2]), m.end()
        if m[1] == b'unicode':
            raw = data[at:at + n]; end = at + n; text = raw.decode('utf-16-le', 'replace').strip('"')
        else:
            q = re.compile(rb'"(.*?)"(?= [\d.]+ [\d.]+)', re.S).match(data, at)
            if not q: pos = at; continue
            end = q.end(); text = q[1].decode('utf-8', 'replace')
        t = TAIL.match(data, end)
        if not t: pos = end; continue
        out.append((m.start(), t.end(), n, text, (t[1], t[2]))); pos = t.end()
    return out

def quotes(text):
    """Conversations hold several voices, marked » in the sources. The game breaks subtitles after each sentence,
    so every voice begins with a dash. A plain " could end the subtitle."""
    if '\n' in text: return text                         # the radio: timed by hand, line by line - nothing in it is changed
    if '»' in text:
        first, *turns = [t.strip(' "') for t in text.replace('«', '').split('»')]
        text = ' '.join([first] * bool(first) + [f'- {t}' for t in turns if t])
    return text.replace('"', "'")

def raw(text):
    """encoded text that keeps » and «, which encode() turns into plain quotes"""
    return b'\xbb'.join(b'\xab'.join(encode(p) for p in part.split('«')) for part in text.split('»'))

def rewrite(data, texts, wide):
    """puts Czech texts (None = hidden) into the PHRASE entries of an original file"""
    found = phrases(data); assert len(found) == len(texts)
    for (a, b, _, old, times), text in reversed(list(zip(found, texts))):
        body = b'"' + raw(quotes(text if text is not None else old)) + b'"'
        n = 99 if text is None else len(body)
        kind = b'char'
        if wide and text is not None: kind = b'unicode'; body = body.decode('latin-1').encode('utf-16-le'); n = len(body)
        data = data[:a] + b'PHRASE %s %d ' % (kind, n) + body + b' ' + b' '.join(times) + data[b:]
    first = next((t for t in texts if t), None)
    if first:
        plain = raw(quotes(first).replace('{', '(').replace('}', ')'))
        data = re.sub(rb'(PLAINTEXT\s*\{[ \t]*\r?\n?).*?(\r?\n?\})', lambda m: m[1] + plain + m[2], data, count=1, flags=re.S)
    return data

def pick_column(suffix, english, row):
    """which column of the .dlg row this sound file speaks: compare its English text"""
    default = {'f': FEMALE, 'n': MALKAVIAN}.get(suffix, MALE)
    low = lambda s: re.sub(r'\W+', '', spoken(s)).lower()
    want = low(english)
    order = [default] + [c for c in (MALE, FEMALE, MALKAVIAN) if c != default]
    score = {c: 1.0 if low(row[c]) == want else difflib.SequenceMatcher(None, low(row[c]), want).ratio() for c in order if c < len(row)}
    best = max(order, key=lambda c: score.get(c, 0))
    return best if score[best] > score[default] + .15 else default

SPEAKER = re.compile(rb'speaker_name[ \t]+([^\r\n]*)')

# English speaker names in files that take no name from the repository
NAMES = {'Male': 'Muž', 'Man': 'Muž', 'Guy': 'Muž', 'Female': 'Žena', 'Woman': 'Žena', 'Prince': 'Princ', 'prince': 'Princ',
         'Therese': 'Tereza', 'Jeanette': 'Žaneta', 'Venus': 'Venuše', 'Victor': 'Viktor', 'Hannah': 'Hana',
         'Cop': 'Policajt', 'Cops': 'Policajti', 'Police': 'Policie', 'Dirty Cop': 'Zkorumpovaný policajt', 'Thug': 'Gangster', 'Thugs': 'Gangsteři',
         'Bum': 'Tulák', 'Prostitute': 'Prostitutka', 'Nurse': 'Sestra', 'Driver': 'Řidič', 'Cabbie': 'Taxikář', 'Courier': 'Kurýr',
         'Newscaster': 'Hlasatel', 'Phone': 'Telefon', 'Hostess': 'Hosteska', 'Dealer': 'Dealer', 'Desk Clerk': 'Recepční', 'Girl': 'Dívka',
         'Security Guard': 'Ochrankář', 'Clinic Guard': 'Ochrankář', 'Bodyguard': 'Bodyguard', 'Hunter': 'Lovec', 'Vendor': 'Obchodník',
         'Doomsayer': 'Prorok zkázy', 'Vampire': 'Vampír', 'Ghost': 'Duch', 'Sire': 'Stvořitel', 'Answering Machine': 'Záznamník',
         'Patron': 'Host', 'Tongs': 'Tongové', 'The Mandarin': 'Mandarin', 'Mandarin': 'Mandarin'}

def speaker(data, own):
    """the Czech speaker name"""
    m = own and SPEAKER.search(own)
    def name(old):
        if m: return encode(m[1].decode('utf-8'))
        czech = NAMES.get(old[1].decode('latin-1').strip())
        return encode(czech) if czech else old[1]
    return SPEAKER.sub(lambda old: b'speaker_name ' + name(old), data, count=1)
