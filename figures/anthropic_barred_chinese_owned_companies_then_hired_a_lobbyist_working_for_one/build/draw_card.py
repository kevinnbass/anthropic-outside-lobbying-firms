"""Draws CARD.png and three previews: what a lobbying firm reported from LONGi and from Anthropic, quarter by quarter, in one chart."""
import csv
import datetime as dt
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4400, 110, 3490
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, MARK, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2a66a8', '#f6df8e', '#f7ecc6'
START = {'January to March': 1, 'April to June': 4, 'July to September': 7, 'October to December': 10}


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
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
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
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    R = [r for r in table('every_filing_for_longi_and_anthropic') if r['kind'] != 'registration']
    who = {'L': [r for r in R if r['client'][0] == 'L'], 'A': [r for r in R if r['client'][0] == 'A']}
    total = {k: sum(int(r['income reported, dollars']) for r in v) for k, v in who.items()}
    need((len(who['L']), total['L'], len(who['A']), total['A']) == (21, 1220000, 4, 190000), 'the sums')
    need(all(r["the firm's founder named as a lobbyist"] == 'yes' for r in R), 'the founder')
    word = {(r['who'], r['what']): r['words'] for r in table('the_words')}
    form = {(r['form'], r['line']): r['words'] for r in table('the_forms')}

    t(L, 230, 'Anthropic barred Chinese-owned companies,', 176, 600, serif=True, width=RR-L)
    t(L, 422, 'then hired a lobbyist working for one.', 176, 600, RUST, serif=True, width=RR-L)
    t(L, 560, 'What a Washington lobbying firm took in from two clients, in thousands of dollars a quarter.', 76, 450, SEC, width=RR-L)

    # 1: every quarter of both clients, one scale, the days as upright lines
    first, last = dt.date(2021, 4, 1), dt.date(2026, 10, 1)
    X = lambda day: L+(RR-L)*(day-first).days/(last-first).days
    tall = 560/60000
    base = {'L': 1760, 'A': 2760}
    rule, hire, end = dt.date(2025, 9, 4), dt.date(2025, 12, 17), dt.date(2026, 6, 14)
    need((hire-rule).days == 104 and (end-hire).days == 179, 'the days')
    d.rectangle((X(hire), 930, X(end), base['A']), fill=BAND)
    for day, y, a, b, c in ((end, 800, 'June 14, 2026', 'LONGi’s account ends', SEC), (hire, 910, 'Dec. 17, 2025', 'Anthropic hires the firm', BLUE), (rule, 1020, 'Sept. 4, 2025', 'Anthropic bars Chinese-owned companies from its AI', INK)):
        x = X(day)
        d.line((x, y-50, x, base['L']), fill=c, width=6)
        d.line((x, base['L']+160, x, base['A']), fill=c, width=6)
        z = t(x-26, y, b, 66, 560, c, a='r')
        t(x-26-z-24, y, a, 66, 780, c, a='r')
    for k, col in (('L', RUST), ('A', BLUE)):
        d.line((L, base[k], RR, base[k]), fill=INK, width=4)
        for r in who[k]:
            m = START[r['months']]
            a = dt.date(int(r['year']), m, 1)
            b = dt.date(int(r['year'])+(m == 10), (m+2) % 12+1, 1)
            x1, x2, v = X(a)+14, X(b)-14, int(r['income reported, dollars'])
            y = base[k]-v*tall
            d.rounded_rectangle((x1, y, x2, base[k]-2), 10, fill=col, corners=(True, True, False, False))
            z = d.textlength(str(v//1000), font=font(60, 700))/2+8
            inside = k == 'L' and hire < (a+(b-a)/2) < end or k == 'A' and r['year'] == '2026' and m < 7
            d.rectangle(((x1+x2)/2-z, y-70, (x1+x2)/2+z, y-1), fill=BAND if inside else PAPER)
            t((x1+x2)/2, y-18, str(v//1000), 60, 700, a='m')
    for y in range(2021, 2027):
        a, b = max(first, dt.date(y, 1, 1)), min(last, dt.date(y+1, 1, 1))
        for k in 'LA':
            t((X(a)+X(b))/2, base[k]+92, str(y), 72, 640, SEC, a='m')
            if y > 2021:
                d.line((X(a), base[k], X(a), base[k]+104), fill='#bdb6a6', width=3)
    t(L, 800, 'LONGi, from China', 92, 780, RUST)
    t(L, 892, f"${total['L']:,}", 76, 560)
    t(L, 2160, 'Anthropic', 92, 780, BLUE)
    t(L, 2252, f"${total['A']:,}", 76, 560)
    para(L+920, 2180, 'For almost six months, the firm’s founder was listed as a lobbyist for both.', 128, 1560, 560, lh=1.12)
    t(X(hire)+(X(end)-X(hire))/2, 1010, '179 days', 66, 780, a='m')
    t(X(hire)+(X(end)-X(hire))/2, 1078, 'for both', 60, 560, a='m')
    t(L, 3000, 'It’s legal. LONGi came first, and its account ended June 14, 2026.', 76, 640, width=RR-L)
    t(L, 3112, 'The client was LONGi’s American arm. The 2021 registration says that LONGi, a solar company from Xi’an, China, owns 100 percent of it.', 54, 450, SEC, width=RR-L)
    t(L, 3184, 'The firm’s LONGi reports since October 2023 list no contact with Congress or agencies. Anthropic’s rule is about who may use Claude, not about lobbyists.', 54, 450, SEC, width=RR-L)
    t(L, 3270, 'Income is the firm’s, rounded to $10,000. Sources: 25 reports and two registrations at lda.gov; Anthropic, Sept. 4, 2025.', 48, 450, MUTE, width=RR-L)
    y = 3290
    return im.crop((0, 0, W, int(y+60)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
