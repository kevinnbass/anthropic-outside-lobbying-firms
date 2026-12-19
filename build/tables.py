#!/usr/bin/env python3
"""tables.py: builds every table of the three cards from the saved pages in sources/ (nothing typed in but the card's own wording,
the ruled figures it is compared with, and the strings it searches for). python3 -I build/tables.py

Writes tables/dated_line.tsv, two_firms_by_quarter.tsv, two_firms_sums.tsv, outside_firms_2026.tsv, continental_income_by_year.tsv,
bodies_named_by_report.tsv. Stops (exit 2) when a sum differs from the ruled figure, a date or an issue is not on its filing, or a
quotation is not found in its source."""
import collections, glob, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = lambda *a: os.path.join(ROOT, 'sources', *a)
T = lambda n: os.path.join(ROOT, 'tables', n)
CLIENT_PAGES = ['lda_api_filings_client_anthropic_2025.json', 'lda_api_filings_client_anthropic_2026.json', 'lda_api_filings_client_anthropic_2026_p2.json']
QN = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
CONT, BALL = 'CONTINENTAL STRATEGY, LLC', 'BALLARD PARTNERS'
# The supervisor's ruled figures (FACTS_RULED_1.md F6, F11, F13, F14, E09): the tables must give these to the dollar.
RULED = {'sum_continental': 740000, 'sum_ballard': 890000, 'sum_both': 1630000, 'next_after_ballard': 450000,
         'cont_2024': (1804936, 28), 'cont_2025': (27621864, 131), 'cont_2026': (35706760, 188), 'reports': 48, 'both_chambers': 38}
MON = ['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']

class Stop(Exception): pass

def straight(t):
    for a, b in (('\u2018', "'"), ('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\xa0', ' '), ('\u200b', '')): t = t.replace(a, b)
    return t

def text_of(name):
    """A saved source as searchable text (tags out, entities read, marks straight, runs of space made one)."""
    p = S(name)
    if p.endswith('.pdf'): t = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True, check=True).stdout
    else:
        t = open(p, encoding='utf-8', errors='replace').read()
        if p.endswith('.html'):
            t = re.sub(r'(?is)<script.*?</script>|<style.*?</style>', ' ', t)
            t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return re.sub(r'\s+', ' ', straight(t))

def need(name, words):
    t = text_of(name)
    if words not in t: raise Stop(f'not in {name}: {words!r}')
    return t

def day(m, d, y): return f'{MON[int(m) - 1]} {int(d)}, {int(y)}'

def write(name, head, rows, tail=None):
    os.makedirs(os.path.join(ROOT, 'tables'), exist_ok=True)
    with open(T(name), 'w', encoding='utf-8') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows: f.write('\t'.join(str(r[h]) for h in head) + '\n')
        if tail: f.write(tail + '\n')

def latest(results, key):
    best = {}
    for r in results:
        if r['filing_type'] in ('RR', 'RA'): continue          # registrations carry no income
        k = key(r)
        if k not in best or r['dt_posted'] > best[k]['dt_posted']: best[k] = r
    return best

def client_reports():
    out = []
    for f in CLIENT_PAGES:
        for r in json.load(open(S(f), encoding='utf-8'))['results']: r['_page'] = f; out.append(r)
    return out

# ------------------------------------------------------------------ card 1: the dated line
def dated_line():
    rows = []
    ap = 'EXCERPT__AP_via_PBS__2024-11-07.md'; t = need(ap, 'President-elect Donald Trump has named Susie Wiles')
    m = re.search(r'Nov (\d+), (\d{4})', t); d1 = f'Nov. {m.group(1)}, {m.group(2)}'
    rows.append(dict(date=d1, words='Trump names Susie Wiles White House chief of staff.', quotations='', source_label='AP, Nov. 7, 2024',
                     saved_file=ap, rows_id='A02'))
    wsj = 'EXCERPT__Wall_Street_Journal_via_To_Vima__2026-12-10.md'
    t = need(wsj, 'taking on lobbying and business development responsibilities'); need(wsj, 'it was decided that Katie would not lobby')
    m = re.search(r'press release from Continental dated (Nov)\. (\d+), (\d{4})', t); d2 = f'{m.group(1)}. {m.group(2)}, {m.group(3)}'
    # no federal lobbying filing names her: every lobbyist on every Continental filing of 2024 to 2026 (the Senate's pages)
    names = set()
    for f in sorted(glob.glob(S('continental_20*', '*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['results']:
            for a in r['lobbying_activities'] or []:
                for l in a.get('lobbyists') or []: names.add((l['lobbyist']['first_name'] or '', l['lobbyist']['last_name'] or ''))
    if not names or any('WILES' in (a + ' ' + b).upper() for a, b in names): raise Stop('a lobbyist named Wiles on a Continental filing, or no names read')
    if 'Susan Wiles' not in text_of('prints/58cfb902-9293-428c-b060-4a1c2bca8c72.html'): raise Stop('control: the 2017 Ballard filing should list Susan Wiles')
    rows.append(dict(date=d2, words="Continental Strategy announces her daughter's promotion: \"taking on lobbying and business development responsibilities\". "
                     "The firm, later: \"it was decided that Katie would not lobby\". None of the firm's lobbying filings names her.",
                     quotations='taking on lobbying and business development responsibilities | it was decided that Katie would not lobby',
                     source_label="The firm's release and spokeswoman, as quoted by the Wall Street Journal, Dec. 10, 2026",
                     saved_file=f'{wsj}; continental_2024, continental_2025, continental_2026 ({len(names)} lobbyist names, none Wiles)', rows_id='A03 A04 A05 A12'))
    for uid, firm, issue, rid in (('bcba8bc2-f110-44eb-b076-b49bedea9a7c', 'Continental Strategy', 'AI development and national security', 'B01 B02 B03'),
                                  ('bed8a620-9864-40dc-b2f7-ad2983a33d9b', 'Ballard Partners', 'Advocacy regarding DOW procurement.', 'D07 D08 D09')):
        f = f'prints/{uid}.html'; t = need(f, issue)
        if 'Anthropic, PBC' not in t: raise Stop(f'{f}: the client is not Anthropic, PBC')
        e = re.search(r'1\. Effective Date of Registration (\d+)/(\d+)/(\d{4})', t); s = re.search(r'Digitally Signed By: .{0,60}? Date (\d+)/(\d+)/(\d{4})', t)
        q = issue.rstrip('.') if issue.endswith('.') and firm == 'Continental Strategy' else issue
        rows.append(dict(date=day(*e.groups()), words=f"Anthropic's registration with {firm} takes effect. Issue as filed: \"{q}\"" + ('.' if not q.endswith('.') else ''),
                         quotations=q, source_label=f'Form LD-1, filed {day(*s.groups())}', saved_file=f, rows_id=rid))
    st = 'EXCERPT__Anthropic__2026-03-05.md'; t = need(st, 'Yesterday (March 4) Anthropic received a letter from the Department of War')
    rows.append(dict(date='Mar. 4, 2026' if 'Yesterday (March 4)' in t and '2026-03-05' in st else '?', words="A Department of War letter confirms Anthropic's designation as a supply chain risk.",
                     quotations='', source_label="Anthropic's statement of Mar. 5, 2026", saved_file=st, rows_id='D18'))
    t = need('suit_3.pdf', 'Case 3:26-cv-01996 Document 1 Filed 03/09/26'); need('suit_3.pdf', 'NORTHERN DISTRICT OF CALIFORNIA')
    m = re.search(r'Filed (\d\d)/(\d\d)/(\d\d)', t)
    rows.append(dict(date=day(m.group(1), m.group(2), '20' + m.group(3)), words='Anthropic sues the Department of War.', quotations='',
                     source_label='Complaint, N.D. Cal. No. 3:26-cv-01996', saved_file='suit_3.pdf', rows_id='D10 D11'))
    key = lambda r: (int(r['date'][-4:]), MON.index(r['date'].split()[0]), int(r['date'].split()[1].rstrip(',')), r['saved_file'] != 'suit_3.pdf')
    rows.sort(key=key)
    # the two Mar. 9 rows in the order of the card: the suit, then the registration
    write('dated_line.tsv', ['date', 'words', 'quotations', 'source_label', 'saved_file', 'rows_id'], rows)
    if [r['date'] for r in rows] != ['Nov. 7, 2024', 'Nov. 8, 2024', 'Apr. 24, 2025', 'Mar. 4, 2026', 'Mar. 9, 2026', 'Mar. 9, 2026']: raise Stop('dates: ' + str([r['date'] for r in rows]))
    return rows

# ------------------------------------------------------------------ card 2: the two firms by quarter, and every outside firm
def money(v): return int(round(float(v or 0)))

def two_firms():
    best = latest(client_reports(), lambda r: (r['registrant']['name'], r['filing_year'], QN[r['filing_period']]))
    rows = []
    for (firm, y, q), r in sorted(best.items(), key=lambda x: (x[0][0] != CONT, x[0][1], x[0][2])):
        if firm not in (CONT, BALL): continue
        if (y, q) < (2025, 2) or (y, q) > (2026, 3): continue
        rows.append(dict(firm=firm, year=y, quarter=f'Q{q}', reported_income=money(r['income']), filing_uuid=r['filing_uuid'], filing_type=r['filing_type'],
                         posted=r['dt_posted'][:10], saved_page=r['_page']))
    write('two_firms_by_quarter.tsv', ['firm', 'year', 'quarter', 'reported_income', 'filing_uuid', 'filing_type', 'posted', 'saved_page'], rows)
    sc = sum(r['reported_income'] for r in rows if r['firm'] == CONT); sb = sum(r['reported_income'] for r in rows if r['firm'] == BALL)
    sums = [dict(what='Continental Strategy, 2025 Q2 to 2026 Q3', computed=sc, ruled=RULED['sum_continental'], ruled_fact='F6'),
            dict(what='Ballard Partners, 2026 Q1 to Q3', computed=sb, ruled=RULED['sum_ballard'], ruled_fact='F11'),
            dict(what='Continental Strategy and Ballard Partners together, through Sept. 30, 2026', computed=sc + sb, ruled=RULED['sum_both'], ruled_fact='F14')]
    for s in sums: s['equal'] = 'yes' if s['computed'] == s['ruled'] else 'NO'
    write('two_firms_sums.tsv', ['what', 'computed', 'ruled', 'ruled_fact', 'equal'], sums)
    if [r['quarter'] for r in rows if r['firm'] == CONT] != ['Q2', 'Q3', 'Q4', 'Q1', 'Q2', 'Q3'] or [r['quarter'] for r in rows if r['firm'] == BALL] != ['Q1', 'Q2', 'Q3']:
        raise Stop('quarters missing: ' + str([(r['firm'], r['year'], r['quarter']) for r in rows]))
    if any(s['equal'] != 'yes' for s in sums): raise Stop('a sum differs from the ruled figure: ' + str(sums))
    return rows, sums

def outside_firms():
    best = latest(client_reports(), lambda r: (r['registrant']['name'], r['filing_year'], QN[r['filing_period']]))
    by = collections.defaultdict(dict)
    for (firm, y, q), r in best.items():
        if y == 2026 and q <= 3: by[firm][q] = r
    rows = []
    for firm, qs in by.items():
        inc = [money(qs[q]['income']) if q in qs else 0 for q in (1, 2, 3)]
        exp = sum(money(qs[q]['expenses']) for q in qs)
        kind = 'in-house (reports expenses, not income)' if (exp and not sum(inc)) else 'outside firm (reports income)'
        rows.append(dict(filer=firm, kind=kind, q1_2026=inc[0], q2_2026=inc[1], q3_2026=inc[2], total_q1_q3_2026=sum(inc), rank=''))
    out = sorted([r for r in rows if r['kind'].startswith('outside')], key=lambda r: -r['total_q1_q3_2026'])
    for i, r in enumerate(out, 1): r['rank'] = i
    rows = out + [r for r in rows if not r['kind'].startswith('outside')]
    write('outside_firms_2026.tsv', ['rank', 'filer', 'kind', 'q1_2026', 'q2_2026', 'q3_2026', 'total_q1_q3_2026'], rows)
    if out[0]['filer'] != BALL or out[0]['total_q1_q3_2026'] != RULED['sum_ballard'] or out[1]['total_q1_q3_2026'] != RULED['next_after_ballard'] or out[1]['filer'] != CONT:
        raise Stop('Ballard is not the most, or the next is not Continental at 450,000: ' + str(out[:2]))
    return rows

# ------------------------------------------------------------------ card 3: Continental's income from all clients, by year
def continental():
    rows = []
    for y, key in ((2024, 'cont_2024'), (2025, 'cont_2025'), (2026, 'cont_2026')):
        res = []
        for f in sorted(glob.glob(S(f'continental_{y}', '*.json'))): res += json.load(open(f, encoding='utf-8'))['results']
        best = latest([r for r in res if r['filing_year'] == y], lambda r: (r['client']['id'], r['filing_year'], r['filing_period']))
        if y == 2026: best = {k: r for k, r in best.items() if QN[r['filing_period']] <= 3}
        inc = sum(money(r['income']) for r in best.values()); clients = len({k[0] for k in best})
        rows.append(dict(year=y, period='2026, Jan. to Sept.' if y == 2026 else str(y), reports_kept=len(best), clients=clients, income=inc,
                         ruled_income=RULED[key][0], ruled_clients=RULED[key][1], equal='yes' if (inc, clients) == RULED[key] else 'NO',
                         saved_pages=f'continental_{y}/ ({len(glob.glob(S(f"continental_{y}", "*.json")))} pages)'))
    write('continental_income_by_year.tsv', ['year', 'period', 'reports_kept', 'clients', 'income', 'ruled_income', 'ruled_clients', 'equal', 'saved_pages'], rows)
    if any(r['equal'] != 'yes' for r in rows): raise Stop('Continental by year differs from F13: ' + str(rows))
    return rows

# ------------------------------------------------------------------ the bodies named on each report (the E table, rebuilt)
def bodies():
    best = latest(client_reports(), lambda r: (r['registrant']['name'], r['filing_year'], QN[r['filing_period']]))
    rows = []
    for (firm, y, q), r in sorted(best.items(), key=lambda x: (x[0][1], x[0][2], x[0][0])):
        ents = []
        for a in r['lobbying_activities'] or []:
            for g in a.get('government_entities') or []:
                if g['name'] not in ents: ents.append(g['name'])
        yn = lambda c: 'yes' if c else 'no'
        rows.append({'year': y, 'quarter': f'Q{q}', 'filer': firm, 'filing_type': r['filing_type'], 'filing_uuid': r['filing_uuid'], 'posted': r['dt_posted'][:10],
                     'income_or_expenses': r['income'] or r['expenses'], 'activities': len(r['lobbying_activities'] or []),
                     'SENATE named': yn('SENATE' in ents), 'HOUSE named': yn('HOUSE OF REPRESENTATIVES' in ents),
                     'White House Office or EOP named': yn(any(e in ('White House Office', 'Executive Office of the President (EOP)') for e in ents)),
                     'Treasury named': yn('Treasury, Dept of' in ents), 'Commerce named': yn('Commerce, Dept of (DOC)' in ents),
                     "all entities named (union over the report's activities, as the API prints them)": '; '.join(ents) if ents else '(none listed)',
                     'saved page': r['_page']})
    both = sum(r['SENATE named'] == 'yes' and r['HOUSE named'] == 'yes' for r in rows)
    head = list(rows[0].keys())
    write('bodies_named_by_report.tsv', head, rows, f'# count: {len(rows)} reports (latest per filer and quarter, 2025 Q1 to 2026 Q3); {both} name both the Senate and the House')
    if (len(rows), both) != (RULED['reports'], RULED['both_chambers']): raise Stop(f'bodies: {len(rows)} reports, {both} both chambers')
    b1 = [r for r in rows if r['filer'] == BALL and r['year'] == 2026 and r['quarter'] == 'Q1'][0]
    if set(b1["all entities named (union over the report's activities, as the API prints them)"].split('; ')) != {'White House Office', 'Executive Office of the President (EOP)'}:
        raise Stop('Ballard 2026 Q1 does not list exactly the two bodies')
    return rows

def main():
    try:
        dl = dated_line(); tf, sums = two_firms(); of = outside_firms(); ct = continental(); bd = bodies()
    except Stop as e:
        print('STOPPED:', e); return 2
    print('tables:', len(dl), 'dated rows;', len(tf), 'firm-quarters; sums', ', '.join(f"{s['computed']:,}" for s in sums), ';',
          len(of), 'filers 2026;', ', '.join(f"{r['year']} {r['income']:,} ({r['clients']} clients)" for r in ct), ';', len(bd), 'reports')
    return 0

if __name__ == '__main__': sys.exit(main())
