"""Draws CARD.png and three previews: three name lists, three passages of the briefs, who was on which report, the promise."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'
NEWS = '#a39d90'
DARK = '#2b2a27'

def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        lines, y0 = lines+[line], y
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.82, x2+8, y0+size*.25), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    q = {r['key']: r['the words'] for r in table('the_words')}
    rep = {(r['client'], r['quarter']): r for r in table('the_14_reports')}
    people = table('the_people')
    names = {c: rep[c, '2026Q1']['names, in the order of the form'].split('; ') for c in ('RIAA', 'Anthropic', 'News/Media Alliance')}
    need(len(names['RIAA']) == 6 and set(names['RIAA']) == set(names['Anthropic']) == set(names['News/Media Alliance']), 'the six names')

    def said(key, words):
        """words that stand on the card in quotation marks must stand in the table"""
        need(words in q[key], 'not in the table: '+words)
        return words

    def paste(name, x, y, width, tops, marks, pitch=110):
        """lines cut out of the saved paper, each by itself, set closer together; tops = where each line begins, marks = line, left, right, on yellow, as shares"""
        c = Image.open(ROOT/'build/crops'/(name+'.png')).convert('RGB')
        c = c.resize((width, round(c.height*width/c.width)), Image.Resampling.LANCZOS)
        high = len(tops)*pitch+8
        d.rectangle((x-3, y-3, x+width+44+2, y+high+2), fill='white', outline='#bdb7a9', width=3)
        for i, (top, end) in enumerate(tops):
            a = round((top+end)/2*c.height)-(pitch-14)//2
            strip = Image.new('RGB', (width, pitch-14), 'white')
            strip.paste(c.crop((0, max(a, 0), width, min(a+pitch-14, c.height))), (0, max(-a, 0)))
            over = Image.new('RGB', strip.size, 'white')
            for k, u, v in marks:
                if k == i:
                    u, v = u if u > .01 else 0, v if v < .99 else 1
                    d.rectangle((x+22+u*width-7, y+15+pitch*i, x+22+v*width+7, y+pitch*i+pitch-7), fill=MARK)
                    ImageDraw.Draw(over).rectangle((u*width, 4, v*width, pitch-18), fill=MARK)
            im.paste(ImageChops.multiply(strip, over), (round(x+22), round(y+11+pitch*i)))
        return y+high

    def rows(name, x, y, width, pitch):
        """the six rows of a name list, each cut out of the form by itself and set closer together"""
        c = Image.open(ROOT/'build/crops'/(name+'.png')).convert('RGB')
        c = c.resize((width, round(c.height*width/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((x-3, y-3, x+width+2, y+6*pitch+2), fill='white', outline='#bdb7a9', width=3)
        for i in range(6):
            m, h = c.height*(12.54+21.6*i)/132.07-3, pitch//2-3
            im.paste(c.crop((0, round(m)-h, width, round(m)+h)), (round(x), round(y+pitch*i+3)))
            if i:
                d.line((x, y+pitch*i, x+width-1, y+pitch*i), fill=INK, width=4)
        return y+6*pitch

    t(L, 190, 'Six lobbyists who work for Anthropic', 214, 600, serif=True, width=RR-L)
    t(L, 380, 'also work for the record labels', 214, 600, RUST, serif=True, width=RR-L)
    y = para(L, 480, 'Counted: the reports of one Washington lobbying firm, Fierce Government Relations, for three of its clients. The RIAA is the record labels’ lobby. The News/Media Alliance is the news publishers’ lobby.', 66, RR-L, 500, SEC, 1.26, serif=False)
    d.line((L, y-34, RR, y-34), fill=INK, width=4)

    # 1: the three name lists as they stand on the forms, one line from name to name
    y += 48
    t(L, y, '1  Three clients, the same six names', 84, 780)
    t(RR, y, 'Reports for January to March 2026, line 18', 54, 500, SEC, a='r')
    cw = 800
    xs = {'RIAA': L, 'Anthropic': (L+RR-cw)//2, 'News/Media Alliance': RR-cw}
    files = {'RIAA': 'names_riaa', 'Anthropic': 'names_anthropic', 'News/Media Alliance': 'names_newsmedia'}
    head = y+112
    top = head+86
    pitch = 92
    mid = {c: {n: top+pitch*(i+.5) for i, n in enumerate(v)} for c, v in names.items()}
    for a, b in (('RIAA', 'Anthropic'), ('Anthropic', 'News/Media Alliance')):
        x0, x1 = xs[a]+cw, xs[b]
        for n in names[a]:
            ya, yb = mid[a][n], mid[b][n]
            pts = []
            for k in range(61):
                s = k/60
                pts.append((x0+(x1-x0)*s, ya+(yb-ya)*(3*s*s-2*s*s*s)))
            d.line(pts, fill=RUST, width=9, joint='curve')
            for px, py in (pts[0], pts[-1]):
                d.ellipse((px-13, py-13, px+13, py+13), fill=RUST)
    for c, x in xs.items():
        t(x, head, c, 92, 640, RUST if c == 'Anthropic' else INK, serif=True, width=cw)
        t(x, head+60, f"${int(rep[c, '2026Q1']['income reported, dollars']):,} reported for the quarter", 50, 540, SEC, width=cw)
        end = rows(files[c], x, top, cw, pitch)
    y = end+34
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: what the two others told the court about the third
    y += 84
    t(L, y, '2  In court, those two clients went after the third', 84, 780)
    y += 82
    t(L, y, 'Aug. 5, 2024, both on one brief, on Anthropic’s argument:', 54, 640)
    t(L, y+98, '“'+said('napster', 'made by other mass infringers such as Napster and Grokster in their heyday')+'”', 100, 600, RUST, serif=True, width=RR-L)
    y = paste('napster', L, y+130, RR-L-44, ((.0277, .1748), (.2935, .4407), (.5593, .7065), (.8252, .9723)), ((1, .3504, .9992), (2, .0012, .5582), (2, .5728, .999), (3, .0012, .2941)))
    t(L, y+62, 'COP is two tech groups that sided with Anthropic. The nine groups on the brief backed the music publishers who sued.', 50, 500, SEC)
    for key, when, short, tops, marks in (
            ('inexcusable', 'March 30, 2026, the RIAA’s brief, on AI developers:', 'both inexcusable and harmful', ((.0554, .4132), (.5868, .9446)), ((0, .8536, .9992), (1, .0012, .96))),
            ('massive', 'The same day, the news publishers’ brief, on Anthropic:', 'infringement on a massive scale', ((.0628, .3342), (.6658, .9372)), ((0, .4779, .9986), (1, .0014, .3576)))):
        y += 172 if key == 'inexcusable' else 100
        x = L+t(L, y, when, 54, 640)+36
        t(x, y, '“'+said(key, short)+'”', 100, 600, RUST, serif=True, width=RR-x)
        y = paste(key, L, y+34, RR-L-44, tops, marks)
    y += 38
    d.line((L, y, RR, y), fill=INK, width=4)

    # 3: who was on which client's papers, 2004 to 2026
    y += 84
    first = y
    t(L, y, '3  Four of the six were on the firm’s RIAA form in 2004', 76, 780, width=2060)
    cols = ('2004', '2024Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3')
    lab = (('2004', 'form'), ('Jul–Sep', '2024'), ('Oct–Dec', '2025'), ('Jan–Mar', '2026'), ('Apr–Jun', '2026'), ('Jul–Sep', '2026'))
    gx, step = 720, 262
    key = (('RIAA', INK), ('News/Media Alliance', NEWS), ('Anthropic', RUST))
    kx = L
    for c, col in key:
        d.rectangle((kx, y+46, kx+44, y+90), fill=col)
        kx += 62+t(kx+62, y+86, 'on the report for '+c if c == 'RIAA' else c, 50, 560, SEC)+56
    y += 158
    for i, (u, v) in enumerate(lab):
        t(gx+i*step+100, y, u, 48, 640, INK, a='m')
        t(gx+i*step+100, y+54, v, 48, 500, SEC, a='m')
    y += 78
    rh = 62
    for r in people:
        d.line((L, y, 2240, y), fill=RULE, width=3)
        t(L, y+50, r['person'], 56, 600)
        for i, k in enumerate(cols):
            for j, (c, col) in enumerate(key):
                if r.get(f'{c} {k}') == 'yes':
                    x = gx+i*step+j*70
                    d.rectangle((x, y+4, x+58, y+rh-5), fill=col)
        y += rh
    d.line((L, y, 2240, y), fill=RULE, width=3)
    left = y

    # 4: the promise and the two logos of the client page
    x4 = 2400
    t(x4, first, '4  The firm’s promise', 76, 780, width=RR-x4)
    y = para(x4, first+112, '“… will '+said('promise', 'work tirelessly on your side until your goals are achieved.')+'”', 106, RR-x4, 580, lh=1.08, mark='on your side')
    t(x4, y-14, 'Both logos are on its client page:', 52, 560, SEC, width=RR-x4)
    ly = round(y+4)
    for f, x, w in (('logo_anthropic', x4, 560), ('logo_riaa', x4+720, 200)):
        g = Image.open(ROOT/'build/crops'/(f+'.png')).convert('RGBA')
        if f == 'logo_anthropic':
            g = g.crop(g.getbbox())
        g = g.resize((w, round(g.height*w/g.width)), Image.Resampling.LANCZOS)
        im.paste(g, (x, ly+(204-g.height)//2), g)
    y = max(left, ly+204)+26
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+80, 'The six are on 47 of the firm’s 48 reports for January to March 2026. It’s legal, and the firm shows its clients. Its reports for Anthropic never name copyright, and a report names the subject, not the client’s side. Law firms signed the briefs. The RIAA isn’t suing. The judge hadn’t ruled on fair use by Dec. 10, 2026. Another firm had six people of its own on the RIAA, Meta, Amazon and Apple in late 2025.', 74, RR-L, 460, INK, 1.16, serif=False)
    y = para(L, y+4, 'Sources: 14 lobbying reports, the firm’s list of filings for 2026 and its 2004 registration for the RIAA, lda.gov; briefs in Concord v. Anthropic; fiercegr.com, Dec. 30, 2026. Others at the firm and the years between aren’t shown. The rust lines and the yellow are mine, and I set the lines of the cut-outs closer together.', 66, RR-L, 540, DARK, 1.16, serif=False)
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
