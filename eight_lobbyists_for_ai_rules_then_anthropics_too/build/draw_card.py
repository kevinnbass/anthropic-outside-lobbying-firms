"""Draws CARD.png out of tables/fifteen_by_quarter.tsv, tables/other_ai_companies.tsv and tables/clients_of_the_two_firms.tsv, with the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from collections import defaultdict
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 3560
mx, split, rx = 110, 2400, 2510
QS = [f'{y}Q{q}' for y in (2024, 2025, 2026) for q in (1, 2, 3, 4)][:11]
KDCR, NAV = 'Kountoupes Denham Carr & Reid', 'Navigators Global'
SUB = "That's 8 of the 15 outside lobbyists of ARI, the lobby for AI rules that former congressman Brad Carson runs."
NOW = "In the newest reports, July to September 2026, three of them lobby for both at once: David Peluso, MJ Kenny and Leslie Zelenko."
DAYS = [('Nov. 26', '2025', "Carson's Public First Action was incorporated.", 0),
        ('Dec. 17', '', "Kountoupes, ARI's firm since 2024, started for Anthropic.", 1),
        ('Feb. 11', '2026', "Navigators, ARI's firm in 2024, started for Anthropic.", 1),
        ('Feb. 12', '', "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections.", 1)]
FOOT = "ARI is Americans for Responsible Innovation. The 15 are the outside lobbyists that its four firms have named on its papers since 2024. ARI has seven of its own besides. All eight were on ARI's papers first. Outlined: named on the firm's registration for Anthropic, on no report. The most that we found at any other client since 2023 is six of the 15, all of one firm; Intel, to 2024, is one such client. The days of Dec. 17 and Feb. 11 are those on the two registrations. Anthropic has nine outside firms and signed six of them between November 2025 and March 2026, these two among them. Public First Action and ARI are two groups, and we found no company money from Anthropic to ARI. Lobbying for two clients is legal and common."
SOURCES = "Sources: lobbying registrations and reports at lda.gov, 2023 to September 2026; Anthropic, Feb. 12 and July 21, 2026; Delaware's register, file 10417736."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """who stood on whose papers in which quarter, the other AI companies, the clients of the two firms"""
    on, firm = defaultdict(dict), {}
    for r in table('fifteen_by_quarter.tsv'):
        p = r['first_name'].replace('Mj', 'MJ') + ' ' + r['last_name']
        firm[p] = r['firm']
        c = 'ARI' if r['client'].startswith('Americans') else r['client']
        if r['quarter'] not in QS or c not in ('ARI', 'Anthropic'):
            raise ValueError('a quarter or a client that the card has no place for')
        if on[p, c].get(r['quarter']) != 'report':
            on[p, c][r['quarter']] = r['paper']
    both = [p for p in firm if on[p, 'Anthropic']]
    if len(firm) != 15 or len(both) != 8 or any(min(on[p, 'ARI']) >= min(on[p, 'Anthropic']) for p in both):
        raise ValueError('not eight of fifteen')
    three = {p for p in both if on[p, 'ARI'].get('2026Q3') == on[p, 'Anthropic'].get('2026Q3') == 'report'}
    if three != {'David Peluso', 'MJ Kenny', 'Leslie Zelenko'}:
        raise ValueError('not the three that the card names')
    two = table('clients_of_the_two_firms.tsv')
    if sorted(r['client'] for r in two if r['both'] == '1') != ['AMERICANS FOR RESPONSIBLE INNOVATION', 'DISA TECHNOLOGIES']:
        raise ValueError('not two clients of both firms')
    return on, firm, both, [(r['company'], int(r['of_the_15'])) for r in table('other_ai_companies.tsv')], len(two)


def draw():
    from PIL import Image, ImageDraw, ImageFont
    on, firm, both, others, n2 = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f

    serif = lambda s: font('newsreader.woff2', s, 640)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, f, width, fill, lh):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        for line in out + [cur]:
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    mid = lambda x, w, y, t, f, fill: D.text((x + (w - D.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    right = lambda x, y, t, f, fill: D.text((x - D.textlength(t, font=f), y), t, font=f, fill=fill)
    D.text((mx, 85), 'WHO LOBBIES CONGRESS FOR WHOM', font=sans(58, 600), fill=MUT)
    D.line((mx, 180, W - mx, 180), fill=HAIR, width=4)
    D.text((mx, 207), "8 lobbyists worked for AI rules.", font=serif(176), fill=INK)
    D.text((mx, 395), "Then they became Anthropic's, too.", font=serif(176), fill=ACCT)
    D.text((mx, 634), SUB, font=sans(62, 400), fill=SEC)
    # ---- panel 1, the fifteen by quarter
    top1 = 770
    D.line((mx, top1, W - mx, top1), fill=INK, width=5)
    D.text((mx, top1 + 28), '1  Whose reports they were on', font=sans(66, 700), fill=INK)
    y = top1 + 128
    D.rectangle((mx, y + 10, mx + 40, y + 50), fill=SEC)
    D.text((mx + 58, y), "Carson's lobby, ARI", font=sans(50, 700), fill=INK)
    D.rectangle((mx, y + 82, mx + 40, y + 122), fill=ACC)
    D.text((mx + 58, y + 72), 'Anthropic', font=sans(50, 700), fill=ACCT)
    gx = 700
    cw = (split - gx) / 11
    yh = top1 + 128
    for i, yr in enumerate(('2024', '2025', '2026')):
        D.text((gx + i * 4 * cw + 8, yh), yr, font=sans(56, 700), fill=INK)
    for i in range(11):
        mid(gx + i * cw, cw, yh + 74, 'Q' + str(i % 4 + 1), sans(44, 400), MUT)
    rh, y = 107, yh + 146

    def bars(p, c, y, fill):
        q = on[p, c]
        i = 0
        while i < 11:
            k = q.get(QS[i])
            if not k:
                i += 1
                continue
            j = i
            while j + 1 < 11 and q.get(QS[j + 1]) == k:
                j += 1
            box = (gx + i * cw + 5, y, gx + (j + 1) * cw - 5, y + 40)
            if k == 'report':
                D.rectangle(box, fill=fill)
            else:
                D.rectangle(box, outline=fill, width=7)
            i = j + 1

    order = lambda f, g: sorted((p for p in firm if firm[p] == f and (p in both) == g), key=lambda p: (min(on[p, 'Anthropic'] or on[p, 'ARI']), p.split()[-1]))
    groups = [(KDCR, order(KDCR, True)), (NAV, order(NAV, True)), ('7 for ARI only', [p for f in (KDCR, NAV, 'Mindset Advocacy', 'Neil Hill Global Strategies') for p in order(f, False)])]
    tall = sum(84 + rh * len(who) for name, who in groups)
    for i in (4, 8):
        D.line((gx + i * cw, y, gx + i * cw, y + tall), fill=HAIR, width=4)
    for name, who in groups:
        seven = name.startswith('7')
        D.line((mx, y, split, y), fill=INK if seven else HAIR, width=4 if seven else 3)
        D.text((mx, y + 18), name if seven else f'{len(who)} at {name}', font=sans(46, 700), fill=INK if seven else SEC)
        y += 84
        for p in who:
            D.text((mx, y + 20), p, font=sans(54, 400 if seven else 700), fill=SEC if seven else INK)
            bars(p, 'ARI', y + (30 if seven else 8), GREY if seven else SEC)
            bars(p, 'Anthropic', y + 52, ACC)
            y += rh
    D.line((mx, y + 4, split, y + 4), fill=HAIR, width=4)
    end1 = para(mx, y + 32, NOW, sans(56, 600), split - mx, INK, 70)
    # ---- panel 2, the other AI companies
    rw = W - mx - rx
    D.text((rx, top1 + 28), '2  Just busy firms? No.', font=sans(66, 700), fill=INK)
    y = para(rx, top1 + 124, 'How many of the 15 have been on papers for these AI companies, since 2023', sans(50, 400), rw, SEC, 60) + 16
    bx = rx + 300
    bw = rw - 300 - 90
    for name, n in [('Anthropic', len(both))] + others:
        hot = name == 'Anthropic'
        D.text((rx, y + 10), name, font=sans(52, 700 if hot else 400), fill=ACCT if hot else SEC)
        if n:
            D.rectangle((bx, y + 6, bx + bw * n / 8, y + 72), fill=ACC if hot else GREY)
        right(W - mx, y + 6, str(n), serif(76), ACCT if hot else INK)
        y += 88
    y = para(rx, y + 20, f"Of {n2} clients of Kountoupes and Navigators in 2024 and 2025, two used both firms: ARI and a company that cleans up uranium mines.", sans(52, 600), rw, INK, 65)
    # ---- panel 3, the days
    y += 34
    D.line((rx, y, W - mx, y), fill=INK, width=5)
    D.text((rx, y + 28), '3  The same two firms,', font=sans(66, 700), fill=INK)
    D.text((rx + 71, y + 104), 'then $40 million', font=sans(66, 700), fill=INK)
    y += 210
    dot, last = rx + 18, None
    for day, year, what, hot in DAYS:
        if last:
            D.line((dot, last + 17, dot, y + 17), fill=GREY, width=6)
        last = y + 34
        D.ellipse((dot - 17, y + 17, dot + 17, y + 51), fill=ACC if hot else SEC)
        D.text((rx + 62, y + 4), day + (', ' + year if year else ''), font=sans(50, 700), fill=ACCT if hot else INK)
        y = para(rx + 62, y + 66, what, sans(50, 400), rw - 62, INK, 60) + 22
    end3 = y
    # ---- the foot
    y = max(end1, end3) + 24
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 60) + 8
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 60)
    if y >= H - 30:
        raise ValueError(f'the card is too long: {y}')
    return im


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    d = ImageChops.difference(old, im)
    if not d.getbbox():
        return 0
    r, g, b = d.split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
