"""Check the tables, the page, the card and all pixels. --papers FOLDER counts again from the register's answers and looks up every quotation in its saved paper."""
import argparse
import csv
import datetime as dt
import glob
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
MONEY, FOUNDER = 'income reported, dollars', "the firm's founder named as a lobbyist"


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    t = re.sub(r'<input[^>]*\bchecked\b[^>]*>', '[X]', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u200b', '')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t)


def check(args):
    A, C, B, W, F = [draw_card.table(n) for n in ('every_filing_for_longi_and_anthropic', 'the_firms_clients_2026', 'lobbyists_of_anthropic_2026', 'the_words', 'the_forms')]
    S = {k: [r for r in A if r['client'][0] == k and r['kind'] != 'registration'] for k in 'LA'}
    need([len(S['L']), len(S['A']), len(A)] == [21, 4, 27], 'the filings')
    need([sum(int(r[MONEY]) for r in S[k]) for k in 'LA'] == [1220000, 190000], 'the income')
    need(all(r[FOUNDER] == 'yes' for r in A), 'the founder on all 27')
    need([r['Congress and agencies'] for r in S['L'][-11:]] == ['none listed']*11 and S['L'][-12]['Congress and agencies'] == 'Senate', 'whom the reports name')
    need(sum(int(r[MONEY]) for r in S['L'][-11:]) == 660000 and S['L'][-11]['year'] == '2023' and S['L'][-11]['months'] == 'October to December', 'the income on the last eleven')
    more = [r for r in S['L'] if int(r['other lobbyists named'])]
    need(len(more) == 13 and (more[-1]['year'], more[-1]['months']) == ('2024', 'July to September'), 'others beside the founder')
    need(len(C) == 75 and sum(list(r.values())[1] == 'yes' for r in C) == 29, 'the clients')
    n = [(int(r['lobbyists named in 2026']), int(r['of them not named in a row above'])) for r in B]
    need(len(n) == 10 and sum(b for a, b in n) == 45, 'the lobbyists')
    d = dt.date
    need((d(2025, 12, 17)-d(2025, 9, 4)).days == 104 and (d(2026, 6, 14)-d(2025, 12, 17)).days == 179, 'the days')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Anthropic barred Chinese-owned companies, then hired a lobbyist working for one\n') and len(alt) < 1000, 'headline or ALT')
    need(all(w in page for w in ('$1,220,000', '$190,000', '$660,000', '75 clients', '29 of them', '45 people', '104 days', '179 days', '13 of the 21 reports')), 'numbers of the page')
    for r in W:
        need(flat(r['words']) in flat(page), 'quotation of the page: '+r['what'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t'))
    for r in listed:
        if args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}
        for r in W+F:
            f = r['saved file']
            text.setdefault(f, flat((args.papers/f).read_text(encoding='utf-8', errors='replace')))
            need(flat(r['words']) in text[f] and flat(r['words'])+'zz' not in text[f], f+': '+r['words'][:60])
        R = {}
        for f in glob.glob(str(args.papers/'lda_client_longi_p*.json')):
            for r in json.loads(Path(f).read_text(encoding='utf-8'))['results']:
                R[r['filing_uuid']] = r
        mine = [r for r in R.values() if r['registrant']['id'] == 320918]
        need(len(mine) == 22 and sum(float(r['income'] or 0) for r in mine) == 1220000, 'the register, counted again')
        need(all(any(p['lobbyist']['last_name'] == 'KOUNTOUPES' for a in r['lobbying_activities'] for p in a['lobbyists']) for r in mine), 'the founder, counted again')
        need(sum(len({p['lobbyist']['id'] for a in r['lobbying_activities'] for p in a['lobbyists']}) > 1 for r in mine) == 13, 'others beside the founder, counted again')
        order = ['first_quarter', 'second_quarter', 'third_quarter', 'fourth_quarter']
        late = [r for r in mine if (r['filing_year'], order.index(r['filing_period'])) >= (2023, 3)]
        need(len(late) == 11 and sum(float(r['income']) for r in late) == 660000 and not any(a['government_entities'] for r in late for a in r['lobbying_activities']), 'the last eleven, counted again')
        K = {}
        for f in glob.glob(str(args.papers/'lda_firm_kdcr_2026_p*.json')):
            for r in json.loads(Path(f).read_text(encoding='utf-8'))['results']:
                K[r['filing_uuid']] = r
        need(len({r['client']['name'] for r in K.values()}) == 75, 'the clients, counted again')
        print(len(W+F), 'quotations found in their papers, 22 filings counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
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
