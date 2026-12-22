"""Rebuilds tables/reports.tsv from this repository's own copies of the filings, or compares it with --check, and looks whether every sentence of the README's three lists stands in the filings and in the complaint.

    python3 -IB build/count.py --check          (inside the repository)
    python3 -IB build/count.py --check --sources <folder>

Sources: lda_api_filings_client_anthropic_2025.json, _2026.json, _2026_p2.json, prints/ (the Senate's pages of the same filings) and suit_3.pdf (read with pdftotext, if it is installed)."""
import csv,html,json,re,shutil,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;S=Path(sys.argv[sys.argv.index('--sources')+1]) if '--sources' in sys.argv else H.parent/'sources';T=H/'tables';e=[]
q=lambda s:' '.join(str(s or '').replace('\u200b',' ').split());N=lambda f:q(html.unescape(re.sub(r'<[^>]+>',' ',f.read_text(encoding='utf-8',errors='replace'))))
R={}
for f in('2025','2026','2026_p2'):
    for r in json.loads((S/f'lda_api_filings_client_anthropic_{f}.json').read_text(encoding='utf-8'))['results']:
        if r['registrant']['name'] in('CONTINENTAL STRATEGY, LLC','BALLARD PARTNERS'):R[r['filing_uuid']]=r
K=('firm','form','period','posted','effective_date','reported_income','issue_as_filed','lobbyists_with_covered_position_as_filed','offices_listed','filing','address');O=[]
for u,r in sorted(R.items(),key=lambda x:(x[1]['registrant']['name']!='CONTINENTAL STRATEGY, LLC',x[1]['dt_posted'])):
    A=r['lobbying_activities'];p=S/'prints'/f'{u}.html';t=N(p) if p.exists() else '';m=re.search(r'Effective Date of Registration (\d+/\d+/\d+)',t);reg=r['filing_type']=='RR'
    if not t:e.append('no print of '+u)
    L=[q(f"{l['lobbyist']['first_name']} {l['lobbyist']['last_name']}".title())+(f" ({q(l['covered_position'])})" if l['covered_position'] else '') for a in A for l in a['lobbyists']]
    O.append((r['registrant']['name'].title().replace('Llc','LLC'),'registration' if reg else 'report',f"{r['filing_year']} Q{ {'first':1,'second':2,'third':3,'fourth':4}[r['filing_period'].split('_')[0]]}",r['dt_posted'][:10],m[1] if reg and m else '','' if reg else f"{float(r['income']):.0f}",q('; '.join(a['description'] for a in A)),'; '.join(L),'; '.join(sorted({g['name'] for a in A for g in a['government_entities']})),u,f'https://lda.senate.gov/filings/public/filing/{u}/print/'))
D=[dict(zip(K,o)) for o in O];C=[d for d in D if d['firm'].startswith('Cont') and d['form']=='report'];B=[d for d in D if d['firm'].startswith('Ball') and d['form']=='report'];s=lambda x:sum(int(d['reported_income']) for d in x)
def need(w,ok):
    if not ok:e.append(w)
need('six Continental and three Ballard reports, two registrations',(len(C),len(B),len(D))==(6,3,11));need('$740,000',s(C)==740000);need('$890,000',s(B)==890000)
need('Martinez on all six',all('Alberto Martinez (Former Chief of Staff to Marco Rubio)' in d['lobbyists_with_covered_position_as_filed'] for d in C))
need('Ketchel on all three',all('Micah Ketchel (Senior Advisor, State Dept. 2025;' in d['lobbyists_with_covered_position_as_filed'] for d in B))
w=lambda n,x:[d['period'] for d in x if n in d['offices_listed']]
need('NSC on Continental only in 2026 Q2',w('Natl Security Council',C)==['2026 Q2']);need('Defense on Continental only in 2026 Q2',w('Defense, Dept',C)==['2026 Q2']);need('State on Continental only in 2026 Q3',w('State, Dept',C)==['2026 Q3'])
need('no lobbyist named Wiles',not any('wiles' in d['lobbyists_with_covered_position_as_filed'].lower() for d in D))
g=[d for d in D if d['form']=='registration'];need('effective dates',[d['effective_date'] for d in g]==['4/24/2025','3/9/2026']);need('DOW procurement on the registration',g[-1]['issue_as_filed']=='Advocacy regarding DOW procurement.')
if shutil.which('pdftotext'):
    pg=lambda a:q(re.sub(r'(?m)^\s*\d{1,2}(?=\s|$)',' ',subprocess.run(['pdftotext','-layout','-f',str(a),'-l',str(a),str(S/'suit_3.pdf'),'-'],capture_output=True,text=True).stdout))
    need('complaint page 1',all(x in pg(1) for x in('Filed 03/09/26','U.S. DEPARTMENT OF WAR','U.S. DEPARTMENT OF STATE')));need('complaint page 2','MARCO RUBIO, in his official capacity as Secretary of State' in pg(2));need('17 officials in their official capacity',sum(len(re.findall(r'in (?:his|her) official capacity',pg(i))) for i in(1,2,3))==17)
else:print('pdftotext is not installed: the two lines of the complaint were not read')
o='\n'.join('\t'.join(x) for x in [K]+O)+'\n'
if '--check' in sys.argv:need('tables/reports.tsv differs',(T/'reports.tsv').read_text(encoding='utf-8')==o)
else:(T/'reports.tsv').write_text(o,encoding='utf-8')
t=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
if t:
    for x in(f'${s(C):,}',f'${s(B):,}',f'${s(C)+s(B):,}'):need('README lacks '+x,x in t)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
