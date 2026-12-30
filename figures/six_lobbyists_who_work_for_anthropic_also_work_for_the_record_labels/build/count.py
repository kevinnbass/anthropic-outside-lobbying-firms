"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage, name and sum in its saved paper."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Six lobbyists who work for Anthropic also work for the record labels'
CLIENTS = ('RIAA', 'News/Media Alliance', 'Anthropic')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def words(p):
    t = p.read_text(encoding='utf-8-sig', errors='replace')
    if p.suffix == '.html':
        t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>|<[^>]+>', ' ', t)
    return t


def check(args):
    S, R, W, A = [draw_card.table(n) for n in ('the_words', 'the_14_reports', 'the_people', 'another_firm')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(R), len(W), len(A)) == (17, 14, 7, 4), 'a row is missing')
    names = {(r['client'], r['quarter']): r['names, in the order of the form'].split('; ') for r in R}
    money = {(r['client'], r['quarter']): int(r['income reported, dollars']) for r in R}
    need(all(len(names[r['client'], r['quarter']]) == int(r['lobbyists']) for r in R), 'a count of names')
    first = [set(names[c, '2026Q1']) for c in CLIENTS]
    need(len(first[0]) == 6 and first[0] == first[1] == first[2], 'the same six')
    for k in ('2025Q4', '2026Q1', '2026Q2', '2026Q3'):
        need(len(names['Anthropic', k]) == 6 and all(set(names['Anthropic', k]) <= set(names[c, k]) for c in CLIENTS), 'six of six, '+k)
    need(money['Anthropic', '2026Q3'] == 90000 == money['RIAA', '2026Q3']+money['News/Media Alliance', '2026Q3'], 'as much as both')
    for r in W:
        for (c, k), n in names.items():
            need((r[f'{c} {k}'] == 'yes') == (r['person'] in n), 'a square: '+r['person'])
    old = {r['person'] for r in W if r['RIAA 2004'] == 'yes'}
    need(len(old) == 4 and old < first[0], 'four of the six')
    riaa = set(A[0]['names'].split('; '))
    need(len(riaa) == 6 and all(riaa <= set(r['names'].split('; ')) for r in A), 'the other firm')
    need(not any(riaa & set(n) for n in names.values()), 'the other firm has other people')
    need(set(names['Anthropic', '2026Q1'])-set(names['Anthropic', '2026Q3']) == {'Mike Chappell'} and set(names['Anthropic', '2026Q3'])-set(names['Anthropic', '2026Q1']) == {'James Williams'}, 'one left, one came')
    need(not any('copyright' in r['subjects on line 16'].lower() for r in R if r['client'] == 'Anthropic'), 'copyright')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) < 1100, 'headline or ALT')
    for (c, k), v in money.items():
        need(k == '2024Q3' or f'${v:,}' in page, 'a sum on the page')
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for name, text in (('the page', page), ('the limits', limits), ('the description', alt), ('the card', drawn)):
        for bad in ('betray', 'secret', 'conflict of interest', 'double agent', 'paid twice', 'both sides', 'Nvidia', 'accepted the brief'):
            need(bad not in text, name+' says: '+bad)
    said = [flat(r['the words']) for r in S]+[flat(S[2]['the words']+S[3]['the words']), flat('Fair Use')]
    for name, text in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', text):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat(words(args.papers/n)) for n in {r['saved file'] for r in S+R+A}}
        for r in S:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        for r in R+A:
            t = text[r['saved file']]
            sums = f"{int(r['income reported, dollars']):,}.00"
            need(flat(sums) in t and flat(r['subjects on line 16'].split(' | ')[0]) in t, 'a report: '+r['saved file'])
            who = r.get('client', r.get('client of Salt Point Strategies'))
            need(flat({'RIAA': 'Recording Industry Association of America'}.get(who, who)) in t, 'a client: '+who)
            for n in r.get('names', r.get('names, in the order of the form')).split('; '):
                need(flat(n) in t, r['saved file']+': '+n)
        eye = flat(words(args.papers/'form_riaa_registration_2004_read_by_eye.txt'))
        need(all((flat(r['person']) in eye) == (r['RIAA 2004'] == 'yes') for r in W), 'the form of 2004')
        need('copyright' not in flat(words(args.papers/'form_anthropic_registration_2025.html')), 'copyright on the registration')
        rows, n = [], 0
        for i in range(1, 8):
            got = json.loads((args.papers/f'lda_fierce_2026_p{i}.json').read_text(encoding='utf-8'))
            rows, n = rows+got['results'], got['count']
        need(got['next'] is None and n == len(rows) == len({r['filing_uuid'] for r in rows}), 'not the whole list of the firm')
        quarter = [r for r in rows if r['filing_type'] == 'Q1' and r['filing_period'] == 'first_quarter']
        on = {r['client']['name']: {x['lobbyist']['id'] for a in r['lobbying_activities'] for x in a['lobbyists']} for r in quarter}
        six = on['ANTHROPIC']
        last = {x['lobbyist']['last_name'].title() for r in quarter for a in r['lobbying_activities'] for x in a['lobbyists']}
        need(len(on) == len(quarter) and last == {x.split()[-1] for x in first[0]} and set.union(*on.values()) == six and len(six) == 6, 'the six are all the names')
        small = f'{sum(six <= v for v in on.values())} of the firm\'s {len(quarter)} reports for January to March 2026'
        need(small in limits and small in alt and small in drawn.replace('’', "'"), 'the firm is small: '+small)
        need(f'[{len(quarter)} quarterly reports for January to March 2026]' in page and f'all six are on {sum(six <= v for v in on.values())} of them' in page, 'the firm is small, on the page')
        print('The six are on', small+'.')
        for f, me, n, said_so in (('lda_anthropic_all_2026Q3.json', 'ANTHROPIC', 9, 'nine firms reported lobbying for [Anthropic]'), ('lda_riaa_all_2026Q3.json', 'RECORDING INDUSTRY ASSOCIATION OF AMERICA', 6, 'and six for the [RIAA]')):
            got = json.loads((args.papers/f).read_text(encoding='utf-8'))
            need(got['next'] is None and got['count'] == len(got['results']), 'not the whole list: '+f)
            firms = {r['registrant']['name'] for r in got['results']}-{me}
            need(len(firms) == n and 'FIERCE GOVERNMENT RELATIONS' in firms and said_so in page, 'the firms of '+me)
        print(len(S), 'passages and', len(R+A), 'reports found in their papers.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
