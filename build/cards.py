#!/usr/bin/env python3
"""cards.py: draws the three cards on Anthropic's two outside lobbying firms from tables/ (built by build/tables.py from sources/)
and page_images/ (built by build/render_crops.py). python3 -I build/cards.py

Writes cards/card_1_dated_line.png, card_2_two_firms_by_quarter.png, card_3_continental_income_by_year.png, each with its .html twin,
and elements.tsv (every string drawn, with the table cell or saved file it comes from), crops.tsv, layout.tsv. A quotation not found
letter for letter in its saved source stops the build (exit 2); a string under 70 px, a colour outside the table, a card taller than
1.25 times its width or a mark outside its crop stops it too (exit 3)."""
import csv, html, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

# ============ THE ONE TABLE: colours and type sizes (LOOK.md of Dec. 18, 2026: section 2's colours, Newsreader at 650) ============
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20'
SHEET, TINT = '#ffffff', '#f3d9cf'      # the pages' own white; the accent laid thinly over the marked words (multiplied: letters keep their ink)
CONTINENTAL, BALLARD = SECOND, ACCENT   # the two firms as sides (LOOK section 2: two companies, the accent for one, the slate for the other)
PALETTE = (PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, SHEET, TINT)
SIZE = {'kicker': 70, 'headline': 112, 'deck': 74, 'body': 72, 'small': 70, 'value': 80, 'big': 230, 'bigvalue': 128}
FONTS = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650)}
W, MAXH, MARGIN, SMALLEST = 3000, 3750, 135, 70
# ==================================================================================================================================
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
KICK = "ANTHROPIC'S OUTSIDE LOBBYING FIRMS, FROM THE FILINGS"
MON = {'Jan.': 'January', 'Feb.': 'February', 'Mar.': 'March', 'Apr.': 'April', 'May': 'May', 'June': 'June', 'July': 'July', 'Aug.': 'August',
       'Sept.': 'September', 'Oct.': 'October', 'Nov.': 'November', 'Dec.': 'December'}

class Refused(Exception): pass
class CannotDraw(Exception): pass

def straight(t):
    for a, b in (('\u2018', "'"), ('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\xa0', ' '), ('\u200b', '')): t = t.replace(a, b)
    return t

def rd(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return [r for r in csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t', quoting=csv.QUOTE_NONE)]

TABLES = {n: rd('tables/' + n) for n in ('dated_line.tsv', 'two_firms_by_quarter.tsv', 'two_firms_sums.tsv', 'outside_firms_2026.tsv',
                                          'continental_income_by_year.tsv', 'bodies_named_by_report.tsv')}

def cell(table, key, column):
    """One cell of a table, found by a key of column=value pairs (exactly one row must match). Returns (value, reference)."""
    rows = [r for r in TABLES[table] if all(r[k] == v for k, v in key.items())]
    if len(rows) != 1: raise Refused(f'{table}: {key} matches {len(rows)} rows')
    return rows[0][column], dict(table='tables/' + table, key=' || '.join(f'{k}={v}' for k, v in key.items()), column=column, cell=rows[0][column])

# formats: the ladder re-applies them to the cell and finds the result in the drawn string
def usd(v): return f'${int(v):,}'
def musd(v, d): return f'${int(v) / 1e6:.{d}f} million'
def long_date(v): m, rest = v.split(' ', 1); return f'{MON[m]} {rest}'
FMT = {'usd': usd, 'musd1': lambda v: musd(v, 1), 'musd2': lambda v: musd(v, 2), 'as is': str, 'long date': long_date,
       'year': lambda v: v[:4], 'year_end': lambda v: v[-4:]}

# saved sources of quotations and of the lake figure (all inside sources/)
def src_text(name):
    p = os.path.join(ROOT, 'sources', name)
    if name.endswith('.html'):
        t = open(p, encoding='utf-8', errors='replace').read()
        t = re.sub(r'(?is)<script.*?</script>|<style.*?</style>', ' ', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    else: t = open(p, encoding='utf-8', errors='replace').read()
    return re.sub(r'\s+', ' ', straight(t))

WSJ = 'EXCERPT__Wall_Street_Journal_via_To_Vima__2026-12-10.md'
Q = {  # quotation key: (words as drawn between the marks, saved source)
 'release': ('taking on lobbying and business development responsibilities', WSJ),
 'spokes': ('it was decided that Katie would not lobby', WSJ),
 'cont_issue': ('AI development and national security', 'prints/bcba8bc2-f110-44eb-b076-b49bedea9a7c.html'),
 'ball_issue': ('Advocacy regarding DOW procurement.', 'prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html'),
}
def locate(key, words=None):
    w, s = Q[key]; w = words or w; t = src_text(s)
    probe = w                                                 # the page has a comma after "lobby": the card's period stands outside the marks
    i = t.find(probe)
    if i < 0: raise Refused(f'not in {s} letter for letter: {probe!r}')
    return s, i, i + len(probe)

LAKE = 'lake_extract__susan_wiles_by_registrant.txt'
def lake_ballard():
    for line in open(os.path.join(ROOT, 'sources', LAKE), encoding='utf-8'):
        f = [x.strip() for x in line.split('|')]
        if f[0] == 'BALLARD PARTNERS': return dict(first=f[1][:4], last=f[2][:4], filings=f[3])
    raise Refused('no Ballard line in the lake extract')

_fc = {}
def F(k, s):
    if (k, s) not in _fc:
        fam, wt = WEIGHTS[k]
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', FONTS[fam]), s)
        f.set_variation_by_axes([32, wt] if fam == 'inter' else [wt, 72])
        _fc[(k, s)] = f
    return _fc[(k, s)]

# ---------- the page pictures and their marks ----------
def words_tsv(p): return list(csv.DictReader(open(os.path.join(ROOT, p), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
DPI = 300 / 72
def complaint_marks():
    ws = words_tsv('page_images/complaint_p1_words.tsv'); want = ['Filed', '03/09/26']
    for i in range(len(ws) - 1):
        if [ws[i]['word'], ws[i + 1]['word']] == want and float(ws[i]['y0']) < 40:
            g = ws[i:i + 2]
            return [(round(float(g[0]['x0']) * DPI) - 8, round(min(float(w['y0']) for w in g) * DPI) - 4,
                     round(float(g[1]['x1']) * DPI) + 8, round(max(float(w['y1']) for w in g) * DPI) + 2)]
    raise Refused('"Filed 03/09/26" is not in the header of the complaint\'s first page')
def ballard_marks(): return [tuple(int(r[k]) for k in ('x0', 'y0', 'x1', 'y1')) for r in words_tsv('page_images/ballard_ld1_marks.tsv')]
CROPS = {  # crop id: (picture, box in pixels, marks, words marked, label)
 'complaint_header': ('page_images/complaint_p1-01.png', (480, 30, 2080, 125), complaint_marks, 'Filed 03/09/26',
                      'Complaint, Anthropic PBC v. U.S. Department of War, N.D. Cal. No. 3:26-cv-01996, page 1'),
 'ballard_ld1_date': ('page_images/ballard_ld1_rendered.png', (1700, 1010, 3190, 1112), ballard_marks, '1. Effective Date of Registration | 3/9/2026',
                      'Ballard Partners, Form LD-1 for Anthropic, PBC, filed Apr. 10, 2026, line 1'),
}

class Card:
    def __init__(self, name, n):
        self.name, self.n = name, n
        self.im = Image.new('RGB', (W, MAXH + 1500), PAPER); self.dr = ImageDraw.Draw(self.im)
        self.el, self.lay, self.svg, self.crop_rows = [], [], [], []
    def string(self, x, y, t, k, s, col, anchor='ls'):
        if s < SMALLEST: raise CannotDraw(f'a string under {SMALLEST} px: {t!r}')
        if col not in PALETTE: raise CannotDraw(f'a colour outside the table: {col}')
        xy = (round(x), round(y + s * 0.95)) if anchor in ('ls', 'rs') else (round(x), round(y))
        self.dr.text(xy, t, font=F(k, s), fill=col, anchor=anchor)
        bb = self.dr.textbbox(xy, t, font=F(k, s), anchor=anchor)
        if bb[0] < 40 or bb[2] > W - 40: raise CannotDraw(f'text runs off the card: {t!r}')
        fam, wt = WEIGHTS[k]; ta = {'ls': 'start', 'ms': 'middle', 'rs': 'end'}[anchor]
        self.svg.append(f'<text x="{xy[0]}" y="{xy[1]}" font-family="{fam}" font-weight="{wt}" font-size="{s}" fill="{col}" text-anchor="{ta}" '
                        f'textLength="{F(k, s).getlength(t):.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{html.escape(t, quote=False)}</text>')
        return bb
    def record(self, kind, text, font, size, col, box, ref=None):
        ref = ref or {}
        self.el.append(dict(card=self.name, element=f'{self.name[:6]}e{len(self.el) + 1}', kind=kind, text=text.strip(), fmt=ref.get('fmt', ''),
                            table=ref.get('table', ''), key=ref.get('key', ''), column=ref.get('column', ''), cell=ref.get('cell', ''),
                            quotation=ref.get('quotation', ''), saved_source=ref.get('saved_source', ''), start=ref.get('start', ''), end=ref.get('end', ''),
                            font=font, size=size, color=col, x0=box[0], y0=box[1], x1=box[2], y1=box[3]))
    def text(self, x, y, runs, width, lh=1.2):
        """runs: (text, font, size, colour, kind, reference dict or None). Wraps on spaces. Returns the new y."""
        words = []
        for ri, r in enumerate(runs):
            for m in re.finditer(r'(\S+)(\s*)', r[0]): words.append([m.group(1), bool(m.group(2)), ri])
            if r[0][:1] == ' ' and ri:
                for w in reversed(words):
                    if w[2] < ri: w[1] = True; break
        lines, cur, cw = [], [], 0
        for w in words:
            f = F(runs[w[2]][1], runs[w[2]][2]); wl = f.getlength(w[0])
            if cur and cw + wl > width: lines.append(cur); cur, cw = [], 0
            cur.append(w); cw += wl + (f.getlength(' ') if w[1] else 0)
        if cur: lines.append(cur)
        boxes = {}
        for ln in lines:
            size, xx, i = max(runs[w[2]][2] for w in ln), x, 0
            while i < len(ln):
                j = i
                while j + 1 < len(ln) and ln[j + 1][2] == ln[i][2] and ln[j][1]: j += 1
                seg = ' '.join(w[0] for w in ln[i:j + 1]); r = runs[ln[i][2]]
                bb = self.string(xx, y + (size - r[2]) * 0.95, seg, r[1], r[2], r[3])
                boxes.setdefault(ln[i][2], []).append(bb)
                xx += F(r[1], r[2]).getlength(seg) + (F(r[1], r[2]).getlength(' ') if ln[j][1] else 0); i = j + 1
            y += size * lh
        for ri, r in enumerate(runs):
            b = boxes[ri]; ref = dict(r[5] or {})
            if ref.get('quotation'):
                s, a, e = locate(ref['quotation']); ref.update(saved_source='sources/' + s, start=a, end=e)
                if '"' + Q[ref['quotation']][0] + '"' not in r[0]: raise Refused(f'the drawn words are not the quotation {ref["quotation"]}: {r[0]!r}')
            if ref.get('fmt') and FMT[ref['fmt']](ref['cell']) not in r[0]: raise Refused(f'the drawn string does not hold its cell: {r[0]!r} {ref}')
            self.record(r[4], r[0], r[1], r[2], r[3], (min(v[0] for v in b), min(v[1] for v in b), max(v[2] for v in b), max(v[3] for v in b)), ref)
        return y
    def label(self, x, y, t, k, s, col, kind, ref=None, anchor='ms'):
        bb = self.string(x, y, t, k, s, col, anchor)
        if ref and ref.get('fmt') and FMT[ref['fmt']](ref['cell']) not in t: raise Refused(f'the drawn label does not hold its cell: {t!r} {ref}')
        self.record(kind, t, k, s, col, bb, ref); return bb
    def rect(self, kind, x0, y0, x1, y1, col, detail=''):
        if col not in PALETTE: raise CannotDraw(f'a colour outside the table: {col}')
        x0, y0, x1, y1 = map(round, (x0, y0, x1, y1))
        self.dr.rectangle([x0, y0, x1 - 1, y1 - 1], fill=col)
        self.svg.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{col}"/>')
        self.lay.append(dict(card=self.name, kind=kind, x0=x0, y0=y0, x1=x1, y1=y1, color=col, detail=detail))
    def rule(self, y, col=HAIR, h=4, kind='rule', x0=MARGIN, x1=W - MARGIN): self.rect(kind, x0, y, x1, y + h, col)
    def crop(self, cid, x, y, width):
        pic, box, marks, words, lab = CROPS[cid]
        pg = Image.open(os.path.join(ROOT, pic)).convert('RGB')
        if not (0 <= box[0] < box[2] <= pg.width and 0 <= box[1] < box[3] <= pg.height): raise CannotDraw(f'{cid}: the crop runs off its page')
        sc = width / (box[2] - box[0]); h = round((box[3] - box[1]) * sc)
        cut = pg.crop(box).resize((round(width), h), Image.LANCZOS)
        tint = Image.new('RGB', cut.size, SHEET); td = ImageDraw.Draw(tint); und = []; mb = marks()
        for m in mb:
            if not (box[0] <= m[0] < m[2] <= box[2] and box[1] <= m[1] < m[3] <= box[3]): raise CannotDraw(f'{cid}: a mark outside its crop: {m} {box}')
            r = [round((m[0] - box[0]) * sc), round((m[1] - box[1]) * sc), round((m[2] - box[0]) * sc), round((m[3] - box[1]) * sc)]
            td.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=TINT); und.append(r)
        x, y = round(x), round(y)
        self.im.paste(ImageChops.multiply(cut, tint), (x, y))
        self.svg.append(f'<svg x="{x}" y="{y}" width="{round(width)}" height="{h}" viewBox="{box[0]} {box[1]} {box[2] - box[0]} {box[3] - box[1]}" preserveAspectRatio="none">'
                        f'<image href="../{pic}" width="{pg.width}" height="{pg.height}"/></svg>')
        for r in und:
            self.svg.append(f'<rect x="{x + r[0]}" y="{y + r[1]}" width="{r[2] - r[0]}" height="{r[3] - r[1]}" fill="{TINT}" style="mix-blend-mode:multiply"/>')
        self.lay.append(dict(card=self.name, kind='crop', x0=x, y0=y, x1=x + round(width), y1=y + h, color='', detail=f'{cid} scale={sc:.3f}'))
        for r in und: self.rect('underline', x + r[0], y + r[3] + 2, x + r[2], y + r[3] + 9, ACCENT, cid)
        self.crop_rows.append(dict(crop=cid, page_image=pic, box=','.join(map(str, box)), marked_boxes=';'.join(','.join(map(str, m)) for m in mb),
                                   marked_words=words, scale=f'{sc:.3f}', card_box=f'{x},{y},{x + round(width)},{y + h}', label=lab))
        return y + h + 9
    def head(self, headline_runs):
        self.text(MARGIN, 96, [p(KICK, 'b', SIZE['kicker'], MUTED, 'kicker')], W - 2 * MARGIN - 300)
        bb = self.string(W - MARGIN, 96, f'{self.n} / 3', 'b', SIZE['kicker'], MUTED, 'rs'); self.record('kicker', f'{self.n} / 3', 'b', SIZE['kicker'], MUTED, bb)
        self.rule(206)
        return self.text(MARGIN, 250, headline_runs, W - 2 * MARGIN, 1.07) + 30
    def foot(self, y, t):
        self.rule(y); y += 40
        return self.text(MARGIN, y, [p(t, 'r', SIZE['small'], MUTED, 'foot')], W - 2 * MARGIN, 1.2) + 60
    def finish(self, y):
        self.h = round(y)
        if self.h > MAXH: raise CannotDraw(f'{self.name} is {self.h} px high; the rule allows {MAXH}')
        self.im = self.im.crop((0, 0, W, self.h))

def p(t, k='r', s=None, col=INK, kind='plain', ref=None): return (t, k, s or SIZE['body'], col, kind, ref)
def num(t, table, key, column, fmt, k='b', s=None, col=INK, kind='number'):
    v, ref = cell(table, key, column); ref['fmt'] = fmt
    return (t.format(FMT[fmt](v)), k, s or SIZE['body'], col, kind, ref)
def q(key, k='r', s=None, col=INK, after=''): return ('"' + Q[key][0] + '"' + after, k, s or SIZE['body'], col, 'quotation', dict(quotation=key))

# ------------------------------------------------------------------ card 1
def card1():
    c = Card('card_1_dated_line', 1); DL = 'dated_line.tsv'; LB = lake_ballard()
    d6, r6 = cell(DL, {'saved_file': 'prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html'}, 'date')
    y = c.head([num('{}: Anthropic sues the Pentagon. ', DL, {'saved_file': 'suit_3.pdf'}, 'date', 'long date', 'h', SIZE['headline'], INK, 'headline'),
                p('The same date is on its registration with Ballard Partners.', 'h', SIZE['headline'], ACCENT_TEXT, 'headline')])
    y = c.text(MARGIN, y, [p('Susie Wiles, White House chief of staff at the time, had been a registered lobbyist at Ballard Partners from ', 'r', SIZE['deck'], SECOND, 'deck'),
                           (LB['first'], 'r', SIZE['deck'], SECOND, 'year', dict(saved_source='sources/' + LAKE, cell=LB['first'], key='BALLARD PARTNERS', column='first posted')),
                           (' to ', 'r', SIZE['deck'], SECOND, 'deck', None),
                           (LB['last'] + '.', 'r', SIZE['deck'], SECOND, 'year', dict(saved_source='sources/' + LAKE, cell=LB['last'], key='BALLARD PARTNERS', column='last posted')),
                           p(" Another of Anthropic's outside firms, Continental Strategy, employs her daughter.", 'r', SIZE['deck'], SECOND, 'deck')],
               W - 2 * MARGIN, 1.2) + 26
    LX, TX = MARGIN, MARGIN + 500
    rows = TABLES[DL]
    texts = {  # the words of each row, with its quotations as runs
     'EXCERPT__AP_via_PBS__2024-11-07.md': [p(rows[0]['words'])],
     rows[1]['saved_file']: [p("Continental Strategy announces her daughter's promotion: "), q('release', after='.'),
                             p(' The firm, later: '), q('spokes', after='.'), p(" None of the firm's lobbying filings names her.")],
     'prints/bcba8bc2-f110-44eb-b076-b49bedea9a7c.html': [p("Anthropic's registration with Continental Strategy takes effect. Issue as filed: "), q('cont_issue', after='.')],
     'EXCERPT__Anthropic__2026-03-05.md': [p(rows[3]['words'])],
     'suit_3.pdf': [p('Anthropic sues the Department of War.', 'x', None, INK)],
     'prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html': [p("Anthropic's registration with Ballard Partners takes effect. Issue as filed: ", 'x', None, INK), q('ball_issue', 'x')],
    }
    for i, r in enumerate(rows):
        point = r['date'] == d6
        if point and not rows[i - 1]['date'] == d6: c.rule(y, ACCENT, 10, 'accent rule'); y += 24
        else: c.rule(y); y += 16
        key = {'saved_file': r['saved_file']}
        c.text(LX, y, [num('{}', DL, key, 'date', 'as is', 'x', SIZE['body'], ACCENT_TEXT if point else INK, 'date')], 480, 1.17)
        yr = c.text(TX, y, texts[r['saved_file']], W - MARGIN - TX, 1.2)
        yr = c.text(TX, yr + 2, [num('{}', DL, key, 'source_label', 'as is', 'b', SIZE['small'], MUTED, 'source label')], W - MARGIN - TX, 1.17)
        y = yr + 6
    c.rule(y, ACCENT, 10, 'accent rule'); y += 10
    top = y; c.rect('panel', 0, top, W, MAXH + 1500, PANEL); pan = len(c.lay) - 1; svg_i = len(c.svg) - 1
    y += 32
    for cid in ('complaint_header', 'ballard_ld1_date'):
        y = c.crop(cid, MARGIN, y, W - 2 * MARGIN) + 6
        y = c.text(MARGIN, y, [p(CROPS[cid][4], 'b', SIZE['small'], SECOND, 'crop label')], W - 2 * MARGIN, 1.17) + 22
    c.lay[pan]['y1'] = y
    c.svg[svg_i] = f'<rect x="0" y="{top}" width="{W}" height="{y - top}" fill="{PANEL}"/>'
    c.dr.rectangle([0, y, W - 1, MAXH + 1499], fill=PAPER)
    y += 30
    y = c.text(MARGIN, y, [p('Dates and issues as the firms filed them under the Lobbying Disclosure Act; registrations read Dec. 18, 2026. Susie Wiles is listed as a lobbyist on ', 'r', SIZE['small'], MUTED, 'foot'),
                           (LB['filings'] + ' Ballard Partners filings, ' + LB['first'] + ' to ' + LB['last'] + '.', 'r', SIZE['small'], MUTED, 'number',
                            dict(saved_source='sources/' + LAKE, key='BALLARD PARTNERS', column='filings; first posted; last posted', cell=f"{LB['filings']}; {LB['first']}; {LB['last']}"))],
               W - 2 * MARGIN, 1.2) + 50
    c.finish(y); return c

# ------------------------------------------------------------------ card 2
def card2():
    c = Card('card_2_two_firms_by_quarter', 2); TF, SU = 'two_firms_by_quarter.tsv', 'two_firms_sums.tsv'
    both = {'what': 'Continental Strategy and Ballard Partners together, through Sept. 30, 2026'}
    y = c.head([p("Two of Anthropic's outside lobbying firms reported receiving ", 'h', SIZE['headline'], INK, 'headline'),
                num('{} from Anthropic through Sept. 30, 2026.', SU, both, 'computed', 'musd2', 'h', SIZE['headline'], INK, 'headline')])
    v, ref = cell(SU, both, 'computed'); ref['fmt'] = 'musd2'
    y += 10
    bb = c.string(MARGIN + 40, y, musd(v, 2), 'h', SIZE['big'], INK); c.record('big number', musd(v, 2), 'h', SIZE['big'], INK, bb, ref)
    c.rect('number bar', MARGIN, y + 30, MARGIN + 16, y + SIZE['big'] + 10, ACCENT)
    vc, rc = cell(SU, {'what': 'Continental Strategy, 2025 Q2 to 2026 Q3'}, 'computed'); rc['fmt'] = 'usd'
    vb, rb = cell(SU, {'what': 'Ballard Partners, 2026 Q1 to Q3'}, 'computed'); rb['fmt'] = 'usd'
    y = c.text(MARGIN + 40, y + SIZE['big'] + 40, [('Continental Strategy ' + usd(vc), 'b', SIZE['body'], CONTINENTAL, 'number', rc), p(' + ', 'b', SIZE['body'], SECOND, 'plain'),
                         ('Ballard Partners ' + usd(vb), 'b', SIZE['body'], ACCENT_TEXT, 'number', rb)],
               W - 2 * MARGIN - 40, 1.2) + 50
    # the bars: one column a quarter, 2025 Q2 to 2026 Q3, both firms on one scale
    QS = [('2025', 'Q2'), ('2025', 'Q3'), ('2025', 'Q4'), ('2026', 'Q1'), ('2026', 'Q2'), ('2026', 'Q3')]
    colw = (W - 2 * MARGIN) / len(QS); bw = 200
    vals = {(r['firm'], r['year'], r['quarter']): int(r['reported_income']) for r in TABLES[TF]}
    top = max(vals.values()); H = 640
    for firm, name, col, tcol in (('CONTINENTAL STRATEGY, LLC', 'Continental Strategy', CONTINENTAL, CONTINENTAL), ('BALLARD PARTNERS', 'Ballard Partners', BALLARD, ACCENT_TEXT)):
        c.rule(y); y += 26
        fq = [k for k in QS if (firm, *k) in vals]
        y = c.text(MARGIN, y, [(name, 'x', SIZE['body'], tcol, 'firm', None)], 1500, 1.1) + 10
        hmax = max(vals[(firm, *k)] for k in fq) / top * H
        base = y + SIZE['value'] + 30 + hmax
        for i, k in enumerate(QS):
            cx = MARGIN + colw * (i + 0.5)
            if (firm, *k) not in vals: continue
            key = {'firm': firm, 'year': k[0], 'quarter': k[1]}; v, ref = cell(TF, key, 'reported_income'); ref['fmt'] = 'usd'
            h = int(v) / top * H
            c.rect('bar', cx - bw / 2, base - h, cx + bw / 2, base, col, f'{firm} {k[0]} {k[1]} {v}')
            c.label(cx, base - h - 22, usd(v), 'b', SIZE['value'], INK, 'number', ref)
            _, ry = cell(TF, key, 'year'); _, rq = cell(TF, key, 'quarter')
            c.label(cx, base + 22 + SIZE['small'], f'{k[0]} {k[1]}', 'b', SIZE['small'], SECOND, 'quarter', dict(ry, fmt='as is', column='year;quarter', cell=f'{k[0]} {k[1]}'))
        c.rule(base, HAIR, 4, 'axis')
        y = base + SIZE['small'] + 60
    # the mark: Mar. 9, 2026 inside the 2026 Q1 column (day 68 of 90), across both panels
    d, rd_ = cell('dated_line.tsv', {'saved_file': 'prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html'}, 'date'); rd_['fmt'] = 'as is'
    mx = MARGIN + colw * (3 + 68 / 90)
    c.rect('mark', mx - 5, base - 90, mx + 5, base + 14, ACCENT, 'Mar. 9, 2026 on the time axis')
    y = c.text(mx - 4, y - 10, [(d + ': the suit; Ballard\'s registration takes effect', 'x', SIZE['small'], ACCENT_TEXT, 'date', rd_)], W - MARGIN - mx + 4, 1.17) + 30
    c.rule(y); y += 30
    y = c.text(MARGIN, y, [p("Ballard's first report for Anthropic lists two bodies: the White House Office and the Executive Office of the President.", 'r', SIZE['body'], INK, 'plain',
                             dict(table='tables/bodies_named_by_report.tsv', key='filer=BALLARD PARTNERS || year=2026 || quarter=Q1',
                                  column="all entities named (union over the report's activities, as the API prints them)",
                                  cell=cell('bodies_named_by_report.tsv', {'filer': 'BALLARD PARTNERS', 'year': '2026', 'quarter': 'Q1'},
                                            "all entities named (union over the report's activities, as the API prints them)")[0]))], W - 2 * MARGIN, 1.2) + 20
    v1, r1 = cell('outside_firms_2026.tsv', {'rank': '1'}, 'total_q1_q3_2026'); r1['fmt'] = 'usd'
    if cell('outside_firms_2026.tsv', {'rank': '1'}, 'filer')[0] != 'BALLARD PARTNERS': raise Refused('Ballard is not first')
    y = c.text(MARGIN, y, [(usd(v1) + " is the most any of Anthropic's outside firms reported in those three quarters.", 'r', SIZE['body'], INK, 'number', r1)], W - 2 * MARGIN, 1.2) + 30
    y = c.foot(y, 'Income as each firm reported it on its quarterly lobbying reports (Form LD-2), latest report per quarter.')
    c.finish(max(y, 3000)); return c

# ------------------------------------------------------------------ card 3
def card3():
    c = Card('card_3_continental_income_by_year', 3); CI = 'continental_income_by_year.tsv'
    v24, r24 = cell(CI, {'year': '2024'}, 'income'); r24['fmt'] = 'musd1'
    v26, r26 = cell(CI, {'year': '2026'}, 'income'); r26['fmt'] = 'musd1'
    y = c.head([p("Continental Strategy's reported lobbying income, all clients: ", 'h', SIZE['headline'], INK, 'headline'),
                (musd(v24, 1) + ' in 2024.', 'h', SIZE['headline'], INK, 'headline', r24),
                (' ' + musd(v26, 1) + ' in the first three quarters of 2026.', 'h', SIZE['headline'], ACCENT_TEXT, 'headline', r26)])
    y += 40
    rows = TABLES[CI]; top = max(int(r['income']) for r in rows); H = 1350
    colw = (W - 2 * MARGIN) / 3; bw = 520
    base = y + SIZE['bigvalue'] + SIZE['body'] + 110 + H
    for i, r in enumerate(rows):
        cx = MARGIN + colw * (i + 0.5); key = {'year': r['year']}
        v, ref = cell(CI, key, 'income'); ref['fmt'] = 'usd'; n, rn = cell(CI, key, 'clients'); rn['fmt'] = 'as is'
        h = max(int(v) / top * H, 6)
        last = i == len(rows) - 1
        c.rect('bar', cx - bw / 2, base - h, cx + bw / 2, base, CONTINENTAL, f'{r["year"]} {v}')
        c.label(cx, base - h - 40 - SIZE['body'] - 10, usd(v), 'h' if last else 'b', SIZE['bigvalue'] if last else SIZE['value'] + 10,
                ACCENT_TEXT if last else INK, 'number', ref)
        c.label(cx, base - h - 30, f'{n} clients', 'r', SIZE['body'], SECOND, 'number', rn)
        per, rp = cell(CI, key, 'period'); rp['fmt'] = 'as is'
        c.label(cx, base + 30 + SIZE['body'], per, 'x', SIZE['body'], INK, 'period', rp)
    c.rule(base, HAIR, 4, 'axis')
    y = base + SIZE['body'] + 80
    # the mark: Apr. 24, 2025 under the 2025 bar, at its place in the year (day 114 of 365)
    d, rd_ = cell('dated_line.tsv', {'saved_file': 'prints/bcba8bc2-f110-44eb-b076-b49bedea9a7c.html'}, 'date'); rd_['fmt'] = 'as is'
    mx = MARGIN + colw * 1 + (colw - bw) / 2 + bw * 114 / 365
    c.rect('mark', mx - 5, base - 90, mx + 5, base + 14, ACCENT, 'Apr. 24, 2025 on the time axis')
    y = c.text(mx - 4, y - 10, [(d + ": Anthropic's registration with the firm takes effect.", 'x', SIZE['small'], ACCENT_TEXT, 'date', rd_)],
               W - MARGIN - mx + 4, 1.17) + 40
    c.rule(y); y += 30
    vs, rs = cell('two_firms_sums.tsv', {'what': 'Continental Strategy, 2025 Q2 to 2026 Q3'}, 'computed'); rs['fmt'] = 'usd'
    y = c.text(MARGIN, y, [p('From Anthropic: ', 'r', SIZE['body'], INK, 'plain'), (usd(vs) + ' reported, Apr. 2025 to Sept. 30, 2026.', 'b', SIZE['body'], INK, 'number', rs)], W - 2 * MARGIN, 1.2) + 30
    y = c.foot(y, 'Sum of the income the firm reported on its quarterly lobbying reports, latest report per client and quarter; Senate filing pages read Dec. 18, 2026.')
    c.finish(max(y, 3000)); return c

def tsv(name, rows):
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write('\t'.join(rows[0]) + '\n')
        for r in rows: f.write('\t'.join(str(v).replace('\t', ' ') for v in r.values()) + '\n')

def main():
    os.makedirs(os.path.join(ROOT, 'cards'), exist_ok=True)
    try:
        for k in Q: locate(k)
        cards = [card1(), card2(), card3()]
    except Refused as e: print('REFUSED:', e); return 2
    except CannotDraw as e: print('CANNOT DRAW:', e); return 3
    faces = ''.join(f"@font-face{{font-family:{n};src:url(../build/fonts/{f}) format('woff2');font-weight:100 900}}" for n, f in FONTS.items())
    el, lay, cr = [], [], []
    for c in cards:
        c.im.save(os.path.join(ROOT, 'cards', c.name + '.png'))
        with open(os.path.join(ROOT, 'cards', c.name + '.html'), 'w', encoding='utf-8') as f:
            f.write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(KICK)} {c.n} / 3</title><style>{faces}body{{margin:0;background:{PAPER}}}svg{{display:block}}</style>\n'
                    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{c.h}" viewBox="0 0 {W} {c.h}"><rect width="{W}" height="{c.h}" fill="{PAPER}"/>\n' + '\n'.join(c.svg) + '\n</svg></html>\n')
        el += c.el; lay += c.lay; cr += c.crop_rows
        print(c.name, W, c.h, round(c.h / W, 3))
    tsv('elements.tsv', el); tsv('layout.tsv', lay); tsv('crops.tsv', cr)
    return 0

if __name__ == '__main__': sys.exit(main())
