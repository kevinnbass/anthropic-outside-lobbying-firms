"""Writes the tables of this page again out of the saved papers. IT NEEDS THE PAPERS, which are not in this folder
(the register's raw answers print street addresses and telephone numbers). sources.tsv gives the public address of each.
python3 -IB build/make_tables.py --papers FOLDER OUT      writes the tables into the folder OUT
build/count.py --papers FOLDER does the same in memory and compares every cell."""
import json, re, sys
from collections import defaultdict
from pathlib import Path

QN = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
GROUP = 'AMERICANS FOR RESPONSIBLE INNOVATION'
ARI, ANT = 'Americans for Responsible Innovation', 'Anthropic'
KDCR, NAV, MIN, NHG = 'Kountoupes Denham Carr & Reid', 'Navigators Global', 'Mindset Advocacy', 'Neil Hill Global Strategies'
FIRM = {'KOUNT': KDCR, 'NAVIG': NAV, 'MINDS': MIN, 'NEIL ': NHG}
OTHER = {'AQUIA': 'Aquia Group', 'TOWER': 'Tower 19', 'CONTI': 'Continental Strategy', 'FIERC': 'Fierce Government Relations', 'THORN': 'Thorn Run Partners',
         'AVENU': 'Avenue Solutions', 'BALLA': 'Ballard Partners', 'ANTHR': 'Anthropic itself', 'AMERI': 'the group itself'}
PRINT = lambda u: f'https://lda.gov/filings/public/filing/{u}/print/'
one = lambda t: re.sub(r'\s+', ' ', t or '').strip()
clean = lambda x: ' '.join(re.sub(r'\b(INC|LLC|LP|LLP|CORP|CORPORATION|CO|COMPANY|THE|LTD)\b', '', re.sub(r'[^A-Z0-9 ]', '', x.upper())).split())
low = lambda n: 'MJ' if n.upper() == 'MJ' else n.title()


def register(P, who):
    seen = {}
    for f in sorted(P.glob(f'lda_{who}_*.json')):
        for r in json.loads(f.read_text(encoding='utf-8'))['results']:
            seen[r['filing_uuid']] = r
    return sorted(seen.values(), key=lambda r: r['dt_posted'])


def person(l):
    p = l['lobbyist']
    return one(re.sub(r'\(.*?\)', '', p['last_name'])).title(), one(p['first_name']).title()


def names(r, a=None):
    out = []
    for x in ([a] if a else r['lobbying_activities']):
        for l in x['lobbyists']:
            if person(l) not in out:
                out.append(person(l))
    return out


kind = lambda r: 'registration' if r['filing_type'][0] == 'R' else 'report'
quarter = lambda r: f"{r['filing_year']}Q{QN[r['filing_period']]}"
house = lambda r: {**FIRM, **OTHER}[r['registrant']['name'][:5]]
show = lambda p: f'{low(p[1])} {p[0]}'


def tables(P):
    P = Path(P)
    T = {}
    A, B = register(P, 'ari'), register(P, 'anthropic')
    T['all_122_papers.tsv'] = (['client', 'filed_by', 'paper', 'quarter', 'filed_washington_time', 'address'],
        [(c, house(r), kind(r), quarter(r), r['dt_posted'][:19].replace('T', ' '), PRINT(r['filing_uuid'])) for c, R in ((ARI, A), (ANT, B)) for r in R])
    # ---- the fifteen, one row a paper
    on, firm = defaultdict(set), {}
    for who, R in ((ARI, A), (ANT, B)):
        for r in R:
            if r['registrant']['name'].startswith(GROUP):
                continue
            for p in names(r):
                on[p, who].add((r['filing_year'], QN[r['filing_period']], kind(r), r['dt_posted'][:10], r['filing_uuid']))
                if who == ARI:
                    firm[p] = house(r)
    people = sorted(firm)
    T['fifteen_by_quarter.tsv'] = (['last_name', 'first_name', 'firm', 'client', 'quarter', 'paper', 'posted', 'filing'],
        [(p[0], p[1], firm[p], w, f'{y}Q{q}', k, d, PRINT(u)) for p in people for w in (ARI, ANT) for y, q, k, d, u in sorted(on[p, w])])
    both = [p for p in people if on[p, ANT]]
    rows = []
    for p in sorted(people, key=lambda p: (p not in both, [KDCR, NAV, MIN, NHG].index(firm[p]), p)):
        a, b = sorted(on[p, ARI], key=lambda x: x[3]), sorted(on[p, ANT], key=lambda x: x[3])
        ra, rb = ({f'{y}Q{q}' for y, q, k, *_ in x if k == 'report'} for x in (a, b))
        s = lambda x, i: f'{x[i][0]}Q{x[i][1]}' if x else '-'
        rows.append((show(p), firm[p], 'yes' if b else 'no', s(a, 0), a[0][3], s(a, -1), a[-1][3], s(b, 0), b[0][3] if b else '-', s(b, -1), b[-1][3] if b else '-',
                     ', '.join(sorted(ra & rb)) or '-', 'no paper' if not b else 'reports' if rb else 'the registration only'))
    T['the_eight_and_the_seven.tsv'] = (['lobbyist', 'firm', 'also_for_anthropic', 'group_first_quarter', 'group_first_paper_filed', 'group_last_quarter', 'group_last_paper_filed',
        'anthropic_first_quarter', 'anthropic_first_paper_filed', 'anthropic_last_quarter', 'anthropic_last_paper_filed', 'quarters_on_reports_for_both', 'named_for_anthropic_on'], rows)
    # ---- the firms: dates and income (a report filed twice within a minute counts once)
    rows = []
    for f in (NAV, KDCR, MIN, NHG):
        for w, R in ((ARI, A), (ANT, B)):
            R = [r for r in R if house(r) == f]
            if not R:
                rows.append((f, w, '-', '-', '-', '-', '-', '0', '0'))
                continue
            inc = {quarter(r): float(r['income']) for r in R if r['income']}
            end = [r['termination_date'] for r in R if r['termination_date']]
            rows.append((f, w, R[0]['client']['effective_date'], R[0]['dt_posted'][:10], min(inc), max(inc), end[0] if end else '-', str(len(inc)), f'{sum(inc.values()):.0f}'))
    T['firms_of_the_group.tsv'] = (['firm', 'client', 'with_effect_from', 'registration_filed', 'first_quarter_with_income', 'last_quarter_with_income', 'ended', 'quarters_with_income', 'income_reported_dollars'], rows)
    rows = []
    for w, R in ((ARI, A), (ANT, B)):
        for r in R:
            if house(r) in (KDCR, NAV):
                for a in r['lobbying_activities']:
                    rows.append((house(r), w, kind(r), quarter(r), r['dt_posted'][:19].replace('T', ' '), a['general_issue_code'], one(a['description']), '; '.join(show(p) for p in names(r, a)),
                                 f"{float(r['income']):.0f}" if r['income'] else '-', PRINT(r['filing_uuid'])))
    T['sentences_of_the_reports.tsv'] = (['firm', 'client', 'paper', 'quarter', 'filed_washington_time', 'subject_code', 'the_work_word_for_word', 'lobbyists', 'income_of_the_whole_report_dollars', 'address'], rows)
    # ---- the names on Anthropic's reports for July to September 2026, and the group's own lobbyists
    q3 = defaultdict(list)
    for r in B:
        if quarter(r) == '2026Q3' and kind(r) == 'report':
            for p in names(r):
                q3[p].append(house(r))
    T['anthropics_names_july_to_september_2026.tsv'] = (['lobbyist', 'on_the_report_of', 'one_of_the_15'], [(show(p), '; '.join(f), 'yes' if p in firm else 'no') for p, f in sorted(q3.items())])
    own = {w: sorted({p for r in R if r['registrant']['name'].startswith(n) for p in names(r)}) for w, R, n in ((ARI, A, GROUP), (ANT, B, 'ANTHROPIC'))}
    T['own_lobbyists_of_both.tsv'] = (['client', 'lobbyist'], [(w, show(p)) for w in (ARI, ANT) for p in own[w]])
    # ---- the clients of the two firms in 2024 and 2025
    two = defaultdict(lambda: defaultdict(set))
    disa = []
    for line in (P / 'four_firms_2024_2025.jsonl').read_text(encoding='utf-8').splitlines():
        r = json.loads(line)
        if r['r'][:5] in ('KOUNT', 'NAVIG'):
            two[clean(r['c'])][FIRM[r['r'][:5]]].add(r['c'])
            if re.match('DISA|EXELON|CONSTELLATION ENERGY', r['c']):
                disa += [(r['c'], FIRM[r['r'][:5]], r['t'], r['d'][:10], a['general_issue_code'], one(a['description']), PRINT(r['u'])) for a in json.loads(r['a'])]
    T['clients_of_the_two_firms.tsv'] = (['client', 'at_kountoupes_as', 'at_navigators_as', 'both'],
        [(c, ' | '.join(sorted(v[KDCR])), ' | '.join(sorted(v[NAV])), str(int(bool(v[KDCR] and v[NAV])))) for c, v in sorted(two.items())])
    T['disa_exelon_constellation.tsv'] = (['client_as_printed', 'firm', 'paper', 'filed', 'subject_code', 'the_work_word_for_word', 'address'], sorted(disa, key=lambda x: (x[0][:4], x[1], x[3], x[4])))
    # ---- the other clients of the fifteen, 2023 to 2026
    C = [l.split('\t') for l in (P / 'fifteen_clients.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')][1:]
    me = lambda x: show((re.sub(r'\(.*?\) ?', '', x.split(', ')[0]), x.split(', ')[1]))
    span = lambda s: sorted({(int(z[:4]), 1 if z[5] == 'R' else int(z[5] if z[5].isdigit() else z[6])) for z in s.split(', ') if z[5] != 'R'})
    top = defaultdict(lambda: [set(), set(), set(), set()])
    for p, c, f, q in C:
        k = top[clean(c)]
        k[0].add(me(p)); k[1].add(FIRM[f[:5]]); k[2].update(span(q)); k[3].add(c)
    rows = [('ANTHROPIC, PBC', str(len(both)), '; '.join(sorted(show(p) for p in both)), f'{KDCR}; {NAV}', '2025Q4', '2026Q3')]
    for c, (who, f, q, asp) in sorted(top.items(), key=lambda x: (-len(x[1][0]), x[0])):
        if len(who) >= 5 and not c.startswith(('ANTHROPIC', GROUP)):
            rows.append((sorted(asp)[0], str(len(who)), '; '.join(sorted(who)), '; '.join(sorted(f)), '%dQ%d' % min(q), '%dQ%d' % max(q)))
    T['top_clients_of_the_15.tsv'] = (['client_as_printed', 'of_the_15', 'lobbyists', 'firm', 'first_quarter_from_2023_on', 'last_quarter'], rows)
    # ---- the other AI companies: our list of the fifteen's clients, and every saved paper of the register on Google and Meta of 2026 and on OpenAI
    who = {show(p): p for p in people}
    seen = defaultdict(lambda: [set(), set(), set()])
    AI = (('Google', 'GOOGLE'), ('Meta', 'META PLATFORMS'), ('Amazon', 'AMAZON'), ('OpenAI', 'OPENAI'), ('OpenAI', 'OPEN AI'))
    for p, c, f, q in C:
        for name, start in AI:
            if c.startswith(start):
                k = seen[name, me(p)]
                k[0].update(span(q)); k[1].add(FIRM[f[:5]]); k[2].add(c)
    for f in sorted(P.glob('other_*.json')):
        for r in json.loads(f.read_text(encoding='utf-8'))['results']:
            name = [n for n, s in AI if s in r['client']['name'].upper()]
            for x in names(r):
                if x in firm and name:
                    if r['registrant']['name'][:5] not in FIRM:
                        raise ValueError('one of the fifteen at another firm: ' + str(x))
                    k = seen[name[0], show(x)]
                    k[0].add((r['filing_year'], QN[r['filing_period']])); k[1].add(house(r)); k[2].add(r['client']['name'])
    rows, few = [], []
    for name in ('Google', 'Meta', 'Amazon', 'OpenAI'):
        g = sorted((w, v) for (n, w), v in seen.items() if n == name)
        rows += [(name, ' | '.join(sorted(v[2])), w, '; '.join(sorted(v[1])), '%dQ%d' % min(v[0]), '%dQ%d' % max(v[0])) for w, v in g] or [(name, 'no paper', '-', '-', '-', '-')]
        q = [z for w, v in g for z in v[0]]
        few.append((name, str(len(g)), '; '.join(', '.join((who[w][0], low(who[w][1]))) for w, v in g), '; '.join(sorted({f for w, v in g for f in v[1]})), '%d Q%d to %d Q%d' % (*min(q), *max(q)) if q else 'none'))
    T['other_ai_companies_by_person.tsv'] = (['company', 'client_as_printed', 'lobbyist', 'firm', 'first_quarter_from_2023_on', 'last_quarter'], rows)
    T['other_ai_companies.tsv'] = (['company', 'of_the_15', 'lobbyists', 'firm', 'papers'], few)
    # ---- the nine outside firms of Anthropic, by the first day on the registration
    T['anthropics_firms.tsv'] = (['firm', 'with_effect_from', 'registration_filed', 'also_a_firm_of_the_group', 'one_of_the_six_of_that_winter', 'lobbyists_on_the_registration', 'address'],
        [(house(r), r['client']['effective_date'], r['dt_posted'][:10], 'yes' if house(r) in (KDCR, NAV) else 'no', 'yes' if '2025-11-01' <= r['client']['effective_date'] <= '2026-03-31' else 'no',
          '; '.join(show(p) for p in names(r)), PRINT(r['filing_uuid'])) for r in sorted(B, key=lambda r: r['client']['effective_date']) if kind(r) == 'registration' and not r['registrant']['name'].startswith('ANTHROPIC')])
    return {n: (h, [tuple(map(str, r)) for r in R]) for n, (h, R) in T.items()}


if __name__ == '__main__':
    if '--papers' not in sys.argv or len(sys.argv) != 4:
        sys.exit(__doc__)
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for n, (h, R) in tables(sys.argv[2]).items():
        (out / n).write_text('\n'.join('\t'.join(r) for r in [h] + R) + '\n', encoding='utf-8')
        print(n, len(R), 'rows')
