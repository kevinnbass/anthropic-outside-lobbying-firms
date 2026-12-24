"""Reads the papers in data/ again and holds this page and its tables against them.
python3 -IB build/count.py --check            everything on the page, from this folder alone
python3 -IB build/count.py --papers FOLDER    looks for every quotation in your own copies of the papers, known by their SHA-256"""
import hashlib,html,json,re,shutil,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:120]}')
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
def same(n,want):
    got=[list(r.values()) for r in rows(n)]; want=[[str(v) for v in w] for w in want]
    if len(got)!=len(want): bad(f'{n}: {len(got)} rows and not {len(want)}')
    for i,(g,w) in enumerate(zip(got,want),1):
        if g!=w: bad(f'{n} row {i}: {[(a,b) for a,b in zip(g,w) if a!=b]}'[:300])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sq=lambda t:re.sub(r'[^0-9a-z]','',t.lower().replace('\ufb01','fi').replace('\ufb02','fl'))
def page(p): return html.unescape(re.sub(r'<[^>]+>',' ',p.read_text(errors='replace')))
def parts(t): return [z for s in t.split('; ') for z in re.split(r'(?<=[a-z]\.) (?=[A-Z])',s)]
S={s['source_id']:s for s in rows('sources.tsv')}; Q=rows('tables/quotations.tsv'); T={z['id']:z['words'] for z in Q}; QQ={z['id']:z for z in Q}
A={k:v['address'] for k,v in S.items()}; H={k:v['sha256_of_the_saved_file'] for k,v in S.items()}
if len(sys.argv)>2 and sys.argv[1]=='--papers':
    mine={sha(p):p for p in Path(sys.argv[2]).rglob('*') if p.is_file()}; n=0; no=[]; eye=[]; miss=[]
    for z in Q:
        p=mine.get(z['sha256_of_the_saved_file'])
        if not p: no.append(z['id']); continue
        if z['how_it_was_read'].startswith('by eye'): eye.append(f"{z['id']} ({z['where']})"); continue
        if p.read_bytes()[:5]==b'%PDF-':
            if not shutil.which('pdftotext'): no.append(z['id']); continue
            t=[sq(subprocess.run(['pdftotext',*a,str(p),'-'],capture_output=True,text=True).stdout) for a in ([],['-layout'])]
        else: t=[sq(page(p))]
        if all(any(sq(w) in x for x in t) for w in parts(z['words'])): n+=1
        else: miss.append(z['id'])
    print(f'{n} of {len(Q)} quotations found. A picture, read it by eye: {", ".join(eye) or "none"}. No copy of the paper: {", ".join(no) or "none"}. NOT FOUND: {", ".join(miss) or "none"}'); print('FAIL' if miss or not n else 'PASS'); sys.exit(bool(miss) or not n)
# the files
if list(S)!=[f'S{i}' for i in range(1,32)]: bad('the ids of the sources')
DF=dict(S8='register_mary_croghan_2025.json',S9='register_mary_croghan_2026.json',S10='register_meghan_dorn_2024.json',S11='register_meghan_dorn_2025.json',S12='register_meghan_dorn_2026.json',S13='register_google_2026.json',S14='senate_travel_regulations.html',S15='house_travel_regulations_2021.pdf')
OTH=[('Marty Reiser', 'S-3 GROUP', 31), ('Dan Ziegler', 'WILLIAMS AND JENSEN, PLLC', 33), ('Tom Wickham', 'CHAMBER OF COMMERCE OF THE U.S.A.', 33), ('Kyle Nevins', 'HARBINGER STRATEGIES, LLC', 33), ('Ben Howard', 'THE DUBERSTEIN GROUP INC.', 33), ('Meg McGaughey', 'FAN DUEL INC.', 34), ('Chris Jaarda', 'HOLLAND & KNIGHT LLP', 34)]
DF.update({f'S{i}':'report_'+n.lower().replace(' ','_')+'.json' for i,(n,*_) in enumerate(OTH,25)})
for k,s in S.items():
    f=s['file_in_data']
    if f!=('data/'+DF[k] if k in DF else ''): bad('the file of '+k)
    if f and sha(O/f)!=H[k]: bad('sha256 of '+k)
    if not re.fullmatch('[0-9a-f]{64}',H[k]) or not A[k].startswith('https://') or s['day_read']!='2026-12-24': bad('source '+k)
if (O/'SHA256SUMS').exists():
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
for p in O.rglob('*'):
    if p.is_file() and p.suffix not in ('.png','.pdf') and re.search('/(home|mnt|tmp)/',p.read_text(errors='ignore')): bad('a path of a computer in '+p.relative_to(O).as_posix())
# a short print of every saved paper
if [h[:10] for h in H.values()]!='8ab829fc6a 3780369343 ac2ed17eb6 31c132cb6a e611a6c4a0 aed1ed64fc ff219df51e 3ee421bdab 048badc605 7baea869c4 bcf7b4e84d d320a0c2dc fe8b22cf9e 8a1a9108ec baf979aa53 2b13be7c56 1ba4cd6c27 a192bebd1f 026bd47780 b7c5608141 2256818a5f 686b71687b e49bcf37ae 2575df6c4c 5193e107fe 3d65a99a4e be771bb86a 629e81bdad 2bca423b9b 5c76138568 27853475fc'.split(): bad('the SHA-256 of a paper')
# the filings and the sources
D,SC,CH='Legislative and Communications Directors Conference','Schedulers and Operations Directors Conference','Chiefs of Staff Conference'
FL={z['number']:z for z in rows('tables/filings.tsv')}; NUM={'600009298':('S1',D,'2026-08-10 to 2026-08-12','August 10 to 12, 2026'),'600009303':('S2',SC,'2026-08-12 to 2026-08-13','August 12 to 13, 2026'),'500034253':('S3',CH,'2026-06-21 to 2026-06-23','June 21 to 23, 2026'),'500031730':('S4',D,'2025-08-04 to 2025-08-06','August 4 to 6, 2025'),'500027575':('S5',D,'2024-02-07 to 2024-02-09','February 7 to 9, 2024')}
if list(FL)!=list(NUM): bad('the filings')
for n,(k,c,d,w) in NUM.items():
    z=FL.get(n,{}); 
    if [z.get(x) for x in ('conference','days','address','sha256')]!=[c,d,A.get(k),H.get(k)] or A.get(k)!=f'https://disclosures-clerk.house.gov/gtimages/ST/{d[:4]}/{n}.pdf' or S.get(k,{}).get('what')!=f'Filing {n}, {c}, {w}': bad('filing '+n)
if [z['pages_used'] for z in FL.values()]!=['9, 11 to 14, 31 to 34, 35 to 37 and 43 to 52 (counted only), 39 to 42','4 to 6, 7, 8, 9, 10 to 11 and 16 to 21 (counted only), 12, 13 to 15','4 to 6, 8 to 10 and 19 to 24 (counted only), 11 to 14','20, 21','36']: bad('the pages of the filings')
# the quotations
if [z['id'] for z in Q]!=[f'Q{i}' for i in range(1,50)]: bad('the ids of the quotations')
WHERE='S1 '*6+'S2 '*6+'S3 '*3+'S1 S2 S2 '+'S14 '*6+'S16 S15 S15 S17 S17 S18 S18 S1 S1 S1 S2 S4 S5 S19 S19 S20 S22 S21 S23 S6 S8 S24 S1 S1 S2'
if [z['source_id'] for z in Q]!=WHERE.split(): bad('where a quotation is from')
DAY=['2026-08-10']*6+['2026-08-12']*6+['2026-06-22']*3+['2026-08-10','2026-08-12','2026-08-12']+['2025-01-01']*6+['2025-01-16','2021-04-01','2021-04-01','2026-12-24','2026-12-24','2022-12-01','2022-12-01']+['2026-06-24']*4+['2025-08-05','2024-02-08','2024-09-22','2024-09-22','2026-08-03','2026-08-13','2026-03-09','2026-12-24','2026-10-20','2025-04-21','2025-05-30','2026-08-10','2026-06-24','2026-08-12']
CI,SE,HE='Congressional Institute','Senate Select Committee on Ethics','House Committee on Ethics'; WHO=[CI]*18+[SE]*6+['House of Representatives']+[HE]*6+[CI]*6+['Howard Center for Investigative Journalism with Politico']*2+['CNBC','The Washington Post','POPVOX Foundation','Congress','Anthropic','Anthropic','Semafor']+[CI]*3
for z,d,w in zip(Q,DAY,WHO):
    if (z['day'],z['who'])!=(d,w): bad('day or name of '+z['id'])
    if (z['address'],z['sha256_of_the_saved_file'])!=(A.get(z['source_id']),H.get(z['source_id'])): bad('address or sha256 of '+z['id'])
    if z['how_it_was_read']!=('by eye, the page is a picture' if z['id'] in ('Q34','Q37') else 'by program and by eye'): bad('how '+z['id']+' was read')
SENATE=page(O/'data'/DF['S14'])
for z in Q:
    if z['source_id']=='S14' and sq(z['words']) not in sq(SENATE): bad('not in the Senate\'s rules: '+z['id'])
if 'effective for all trips beginning on or after January 1, 2025' not in re.sub(r'\s+',' ',SENATE): bad('the first day of the Senate\'s rules')
# a short print of every quotation, so that a changed word is seen also where the paper itself is not in this folder
PRINT='86593f0f78 00363ed320 33789bf583 045e9394fe 9f66fcf758 12c4582e51 44983fc1d9 fa45603a2e 831660402a 8984bdfb2e 2cb7505521 e5dc221c39 23faecd300 d84e15a480 57334aa245 1d15e6c2f4 b688cb54c1 40d302349a 5249b8fb80 63cf7414ba 5a0570a2d5 12b44a35d5 f3b5f16833 debb892ccf ec4088ba6e b54f1a9d13 98122ba62f f3d404add2 c67e126ffe 0217ae68f0 24674a4b79 ba9b7f40a6 ec6cb6e1ff 8c01827a93 ffe5be8300 ee108f5d5d e30b2dc432 a29761a408 a04db00df1 77220251f6 459b0a11f4 e716bfcaf4 7bc61bf0eb fb0b218628 78e9f9e509 fba0c6ee31 7e228e15c2 04c7407f06 6f819df935'.split()
if [hashlib.sha256(z['words'].encode()).hexdigest()[:10] for z in Q]!=PRINT: bad('changed words: '+', '.join(z['id'] for z,p in zip(Q,PRINT) if hashlib.sha256(z['words'].encode()).hexdigest()[:10]!=p))
whole=set(T.values())
for t in (R,X):
    for l in t.split('\n'):
        if l.startswith('> '):
            if l[2:] not in whole: bad('a passage that is in no table: '+l[:80])
        elif not l.startswith('| ') or '**' not in l:
            for w in whole:   # a quotation with quotation marks inside
                if '"' in w: l=l.replace(w,'')
            for x in re.findall(r'"([^"]+)"',l):
                if not any(x in w for w in whole) and x!='Not on a report': bad('a passage that is in no table: '+x[:80])
# the lobbying register
def get(k): return json.loads((O/'data'/DF[k]).read_text())['results']
def who(a): return [' '.join(y['lobbyist'][k].title() for k in ('first_name','last_name')) for y in a['lobbyists']]
def names(x): return {n for a in x['lobbying_activities'] for n in who(a)}
qn=lambda x:f"{x['filing_period'].split('_')[0]} quarter of {x['filing_year']}"
CR=sorted(get('S8')+get('S9'),key=lambda x:x['dt_posted']); DO=sorted(get('S10')+get('S11')+get('S12'),key=lambda x:x['dt_posted']); GO=get('S13'); by={x['filing_uuid']:x for x in CR+DO}
AN,OA='d0b9f104-2212-4fcc-8304-5c978c366768','81e83fa3-9a11-4cbd-be37-3032cb4696f4'; an=json.loads((O/'data/anthropic_2026_q3.json').read_text()); oa=json.loads((O/'data/openai_2026_q3.json').read_text())
if an!=by.get(AN) or oa!=by.get(OA): bad('a report cut out of the answer of the register')
for x,k in ((an,'S6'),(oa,'S7')):
    if x['filing_document_url']!=A.get(k) or x['filing_period']!='third_quarter' or x['filing_year']!=2026 or x['dt_posted'][:10]!='2026-10-20': bad('the report '+k)
kind=lambda x:'amendment' if 'Amend' in x['filing_type_display'] else 'report'
same('tables/reports_with_the_two_names.tsv',[(n,x['registrant']['name'],qn(x),kind(x),x['dt_posted'][:10],x['filing_document_url']) for n,Z in (('Mary Croghan',CR),('Meghan Dorn',DO)) for x in Z])
if any(n not in names(x) for n,Z in (('Mary Croghan',CR),('Meghan Dorn',DO)) for x in Z): bad('a report without the name')
W=['','one','two','three','four','five','six','seven','eight','nine']; ORD=['first','second','third','fourth']
def seq(Z,c): return [qn(x) for x in Z if x['registrant']['name'].startswith(c) and kind(x)=='report'],sum(kind(x)!='report' for x in Z if x['registrant']['name'].startswith(c))
a,am=seq(CR,'ANTHROPIC'); o,om=seq(DO,'OPENAI')
if a!=[f'{q} quarter of {y}' for y in (2025,2026) for q in ORD][:7] or am!=1 or om!=1 or o!=['fourth quarter of 2024']+[f'{q} quarter of 2025' for q in ORD[1:]]+[f'{q} quarter of 2026' for q in ORD[:3]]: bad('the quarters')
need(f'Mary Croghan is on {W[len(a)]} quarterly reports of Anthropic in a row, from the {a[0]} to the {a[-1]}, and on one amendment.'); need(f'Meghan Dorn is on {W[len(o)]} quarterly reports of OpenAI, from the {o[0]} to the {o[-1]}, and on one amendment. The register gave us none with that name for the first quarter of 2025.')
same('tables/the_two_reports_line_by_line.tsv',[(x['registrant']['name'],z['general_issue_code_display'],len(set(re.findall(r'H\.R\.(\d+)',z['description']))),'; '.join(who(z)),'; '.join(g['name'] for g in z['government_entities']),x['filing_document_url']) for x in (an,oa) for z in x['lobbying_activities']])
ca,co=an['lobbying_activities'][0],oa['lobbying_activities'][0]; B=re.findall(r'(H\.R\.\d+) - (.*?); (provisions related to .*?)(?= H\.R\.| S\.\d)',ca['description'])
same('tables/house_bills.tsv',B)
if ca['general_issue_code']!='CPI' or co['general_issue_code']!='CPI' or len(set(re.findall(r'H\.R\.\d+',ca['description'])))!=len(B) or 'H.R.' in co['description'] or not co['description'].replace('\ufb01','fi').startswith('Artificial intelligence') or 'Mary Croghan' not in who(ca) or 'Meghan Dorn' not in who(co): bad('Computer Industry')
P=lambda u:f'https://lda.gov/filings/public/filing/{u}/print/'
need(f"**Anthropic.** The [report for July to September 2026]({P(AN)}) was filed on October 20, 2026. It gives ${int(float(an['expenses'])):,} in lobbying expenses. Line 18 of the form asks for the \"{T.get('Q44')}\". Under Computer Industry it lists {W[len(who(ca))]} people, and Mary Croghan is one of them. The same entry has {W[len(B)]} House bills: {', '.join(b[0].replace('H.R.','H.R. ') for b in B)}. The form doesn't say who worked on which bill.")
need(f"**OpenAI.** The [report for July to September 2026]({P(OA)}) was filed on October 20, 2026, too. It gives ${int(float(oa['expenses'])):,} in lobbying expenses. Under Computer Industry it lists {W[len(who(co))]} people, and Meghan Dorn is one of them. It names no House bill by number. Its subjects there begin with artificial intelligence.")
# the seven others
def lastn(n): return n.split()[-1].lower()
want=[]; hours=[r.get('hour','') for r in rows('tables/other_lobbyists_on_the_program.tsv')]; qp=T.get('Q47','').split('; ')
for (n,firm,pg),k,h,w in zip(OTH,[f'S{i}' for i in range(25,32)],hours,qp):
    x=json.loads((O/'data'/DF[k]).read_text()); z=[y for y in names(x) if lastn(y)==lastn(n)]
    if x['registrant']['name']!=firm or (x['filing_year'],x['filing_period'])!=(2026,'third_quarter') or len(z)!=1 or not w.startswith(n+', ') or A.get(k)!=x['url'] or S[k]['what']!=f'A lobbying report for the third quarter of 2026 with the name of {n}, the public register of lobbying reports, lda.gov': bad('one of the seven others: '+n)
    want.append((n,w[len(n)+2:],h,pg,z[0] if z else '',firm,x['client']['name'],qn(x),x['filing_document_url']))
same('tables/other_lobbyists_on_the_program.tsv',want)
if [hashlib.sha256(h.encode()).hexdigest()[:10] for h in hours]!='3b3663af9d 9a1e470c4e 4c4a6b20b8 4c4a6b20b8 4c4a6b20b8 d71f82c616 7ae079e71f'.split(): bad('the hours of the seven others')
need(f"At least {W[len(want)]} other people on the program of August 10 to 12 are on a lobbying report for the same quarter, each with the same firm or group: {', '.join(n for n,*_ in OTH[:-1])} and {OTH[-1][0]} (",X)
# the eight hours
QR={'06':'second_quarter','08':'third_quarter'}; NO='not on a report of that company for the quarter'; TI='not of the company'
PEOPLE={'Q14':['Meghan Dorn','Lauren Oliphant','Lisa Camooso Miller'],'Q15':['Macaulay Porter','Lisa Camooso Miller']}
SES=[('2026-06-22',CH,'2:15 pm','3:15 pm','Q13','OpenAI','ChatGPT','Q14','500034253','5'),('2026-06-22',CH,'3:30 pm','4:30 pm','Q13','Google','Gemini','Q15','500034253','6'),('2026-08-10',D,'2:00 pm','3:00 pm','Q1','OpenAI','ChatGPT','Q2','600009298','31'),('2026-08-10',D,'3:00 pm','4:00 pm','Q3','Google','Gemini','Q4','600009298','32'),('2026-08-10',D,'4:00 pm','5:00 pm','Q5','Anthropic','Claude','Q6','600009298','32'),('2026-08-12',SC,'2:30 pm','3:30 pm','Q7','OpenAI','ChatGPT','Q8','600009303','8'),('2026-08-12',SC,'3:30 pm','4:30 pm','Q9','Google','Gemini','Q10','600009303','8'),('2026-08-12',SC,'4:30 pm','5:30 pm','Q11','Anthropic','Claude','Q12','600009303','8')]
if len(GO)!=3 or {x['registrant']['name'] for x in GO}!={'GOOGLE CLIENT SERVICES LLC'}: bad('the reports of Google')
MD={'2026-06-22':'June 22','2026-08-10':'August 10','2026-08-12':'August 12'}; SHORT={CH:'Chiefs of staff',D:'Legislative and communications directors',SC:'Schedulers and operations directors'}; out=[]
for d,c,s,e,t,comp,prod,n,f,pg in SES:
    w=T.get(n,''); pp=PEOPLE.get(n) or [re.sub(',.*','',k) for k in re.split('; | and ',w)]
    rep=[x for x in {'OpenAI':DO,'Anthropic':CR,'Google':GO}[comp] if x['registrant']['name'].upper().startswith(comp.upper()) and x['filing_year']==2026 and x['filing_period']==QR[d[5:7]]]
    if not rep: bad('no report of '+comp)
    ans=[TI if k=='Lisa Camooso Miller' else 'yes' if any(k in names(x) for x in rep) else NO for k in pp]
    role=['Moderator' if z.endswith('Moderator') else {'Meghan Dorn':'Congressional Affairs Lead','Lauren Oliphant':'Solutions Engineering Leader for Government and Education','Macaulay Porter':'Civic Outreach Manager'}[k] if d[5:7]=='06' else 'no word' for k,z in zip(pp,w.split('; ') if '; ' in w else [w]*len(pp))]
    if any(r not in w for r in role if r!='no word'): bad('what the program calls a name')
    u=[x['filing_document_url'] for x in rep] if 'yes' in ans else []
    out.append((d,c,s,e,T.get(t),comp,prod,w,'; '.join(role),'; '.join(ans),'; '.join(u),f,pg))
    need(f"| {MD[d]} | {SHORT[c]} | {s[:-3]} to {e} | {comp}, {prod} | {w} | {'. '.join(f'**{k}: [yes]({u[0]})**' if z=='yes' else f'{k}: {z}' for k,z in zip(pp,ans))}. |")
same('tables/sessions.tsv',out)
if {k for z in out for k,y in zip(re.split('; | and ',z[7]),z[9].split('; ')) if y=='yes' for k in [re.sub(',.*','',k)]}!={'Mary Croghan','Meghan Dorn'}: bad('who is on a report')
need(f"These are all {W[len(out)]} hours by an AI company at the institute's three staff conferences of 2026 that we found. The programs: [June, pages 5 and 6]({A.get('S3')}), [August 10, pages 31 and 32]({A.get('S1')}), [August 12, page 8]({A.get('S2')}).")
if any(sum(z[0]==d for z in out)!=3 for d in ('2026-08-10','2026-08-12')): bad('three hours')
# how many people
same('tables/how_many_people.tsv',[(CH,'500034253',317,122),(D,'600009298',514,132),(SC,'600009303',279,70)]); need('The list of participants has 132 people for the directors and 70 for the schedulers. We give no names of staff.')
# the rules
RUL=[('Senate','trips on one day: the ride and the event','Q20'),('Senate','all other trips','Q21'),('Senate','the exception for negligible contact','Q22'),('Senate','a speaker','Q23'),('Senate','whose lobbyist','Q24'),('House','the rule','Q25'),('House','what a segment is','Q26'),('House','the ride','Q27'),('House','the ride, in the manual','Q28'),('House','rides at the destination, in the manual','Q29'),('House','a training, in the rule on gifts and free food, not on trips','Q30'),('House','who gives such a training, in the rule on gifts and free food, not on trips','Q31')]
if set(QQ)>={i for *_,i in RUL}: same('tables/rules.tsv',[(c,w,T[i],S.get(QQ[i]['source_id'],{}).get('what'),QQ[i]['where'],QQ[i]['address'],QQ[i]['sha256_of_the_saved_file']) for c,w,i in RUL])
for i in range(19,32): need('> '+T.get(f'Q{i}','?')+'\n')
# the other sentences, each with its address and its quotation
L=lambda t,i:f'[{t}]({A.get(i)})'; q=lambda i:'"'+T.get(f'Q{i}','?')+'"'
if len(R.split('\n')[0])>232: bad('the first line is too long')
if not R.startswith('# At two conferences for House staff in August 2026, OpenAI, Google and Anthropic each had an hour to train them on their own AI. For OpenAI and Anthropic, a registered lobbyist was on the program.\n\n'): bad('the first line')
if R.split('\n')[2]!='PICTURE_LINE_HERE' and not re.fullmatch(r'!\[[^\]]+\]\(CARD\.png\)',R.split('\n')[2]): bad('the picture line')
need(f'''It was at a hotel on the Chesapeake Bay in Cambridge, Maryland. The Congressional Institute, a nonprofit, ran a conference for legislative and communications directors on August 10 to 12, 2026, and one for schedulers and operations directors on August 12 and 13. Mary Croghan of Anthropic and Meghan Dorn of OpenAI are on both programs. Both names are also on the lobbying report of their company for July to September 2026.'''+'\n')
need(f'''No House rule we read forbids it, the House's ethics committee approved the trips, and a nonprofit paid. The Senate's own rule for a trip longer than a day doesn't allow a lobbyist on the program. The program is a plan and doesn't prove who stood there.'''+'\n')
need(f'''| Day in 2026 | Conference for | Hour | Company and product | Names, word for word | On the company's lobbying report for that quarter? |'''+'\n')
need(f'''These are all eight hours by an AI company at the institute's three staff conferences of 2026 that we found. The programs: {L("""June, pages 5 and 6""","""S3""")}, {L("""August 10, pages 31 and 32""","""S1""")}, {L("""August 12, page 8""","""S2""")}. In June the staff could choose among three rooms in each of the two hours. The program calls Meghan Dorn and Mary Croghan "Moderator" on August 10. On August 12 it gives them no such word.'''+'\n')
need(f'''- **The tables:** [the eight hours](tables/sessions.tsv), [the rules](tables/rules.tsv), [every report with the two names](tables/reports_with_the_two_names.tsv), [the two reports line by line](tables/the_two_reports_line_by_line.tsv), [the House bills](tables/house_bills.tsv), [seven other lobbyists on the program](tables/other_lobbyists_on_the_program.tsv), [how many people](tables/how_many_people.tsv), [the filings](tables/filings.tsv), [every quotation](tables/quotations.tsv).'''+'\n')
need(f'''- **The papers:** [Anthropic's report](data/anthropic_2026_q3.json), [OpenAI's report](data/openai_2026_q3.json), [the Senate's rules](data/senate_travel_regulations.html), [the House's rules](data/house_travel_regulations_2021.pdf), and the answers of the lobbying register in [data](data).'''+'\n')
need(f'''- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256. The filings on the trips are not copied here, because they have the names and contact data of staff. The addresses lead to them.'''+'\n')
need(f'''- **What speaks against it, and what this page does not show:** [LIMITS.md](LIMITS.md).'''+'\n')
need(f'''## What is not new here'''+'\n')
need(f'''That lobbyists speak at this institute's conferences was reported in September 2024 by the Howard Center for Investigative Journalism with Politico. {L("""Their report""","""S19""")} says of the conference of February 2024: {q(38)}'''+'\n')
need(f'''That OpenAI trains people in Congress was reported by {L("""CNBC on August 3, 2026""","""S20""")}: {q(40)}'''+'\n')
need(f'''## The invitation said "AI WORKSHOPS"'''+'\n')
need(f'''A draft program went out with each invitation. It names no company and no speaker for the AI hours.'''+'\n')
need(f'''| Conference | The draft | The final program |'''+'\n')
need(f'''| Legislative and communications directors, August 10 | "AI WORKSHOPS", two times one hour. "Attendees will learn about specific AI tools and potential applications in their work." ({L("""page 40""","""S1""")}) | Three hours: {q(1)}, {q(3)}, {q(5)} ({L("""pages 31 and 32""","""S1""")}) |'''+'\n')
need(f'''| Schedulers and operations directors, August 12 | "AI WORKSHOPS", one hour. "How to use/apply the tools." Before it, a lunch: {q(49)} ({L("""page 14""","""S2""")}) | Three hours: {q(7)}, {q(9)}, {q(11)} ({L("""page 8""","""S2""")}) |'''+'\n')
need(f'''The draft for the schedulers also has an hour with the title "HOW TO TREAT TIME". It says of the staff: "Attendees will leave with a renewed understanding of their responsibility as stewards of a Member's most valuable resource" ({L("""page 15""","""S2""")}).'''+'\n')
need(f'''## The lobbying reports'''+'\n')
need(f'''The [first of these reports](https://lda.gov/filings/public/filing/1fc93141-c0f8-4174-98dd-850afbed1b12/print/), for January to March 2025, prints the older jobs of Mary Croghan in government. The last one is in the House: {q(45)}.'''+'\n')
need(f'''**Google.** None of the names on Google's hours is on the reports of Google Client Services LLC for the second or the third quarter of 2026.'''+'\n')
need(f'''## The two rules side by side'''+'\n')
need(f'''| | Senate | House |'''+'\n')
need(f'''| The ride | No lobbyist "on any segment of the trip" | No lobbyist "on any segment of a Trip". That is the way there and back. |'''+'\n')
need(f'''| The event | On a trip of one day a lobbyist "may accompany a Senate traveler at events in the trip location". On any longer trip, not "at any point throughout the trip". | The rule on going along doesn't reach the event. |'''+'\n')
need(f'''| A speaker | Being "a speaker or panelist at an event appearing on a trip itinerary is not de minimis accompaniment", so the exception for negligible contact doesn't help. | We found no sentence on a lobbyist as a speaker. |'''+'\n')
need(f'''The Senate's rule binds senators and their staff. It does not bind the staff of the House.'''+'\n')
need(f'''**The Senate,** {L("""Regulations and Guidelines for Privately-Sponsored Travel""","""S14""")}, for trips beginning on or after January 1, 2025, from the section Trip Accompaniment:'''+'\n')
need(f'''A list of four things to weigh follows, and a paragraph on chance meetings. Then:'''+'\n')
need(f'''**The House,** {L("""Rule XXV, clause 5(c)(1)(A)""","""S16""")}, page 48 of the file:'''+'\n')
need(f'''{L("""Travel Regulations, effective April 1, 2021""","""S15""")}, section 104(aa), page 5, and section 204.2, page 10:'''+'\n')
need(f'''{L("""The web manual of the House Committee on Ethics""","""S17""")}:'''+'\n')
need(f'''## What the House calls a training'''+'\n')
need(f'''This is from the {L("""House Ethics Manual of December 2022, printed page 59""","""S18""")}. It belongs to the rule on gifts and free food and not to the rule on trips. We have left out the numbers of two footnotes.'''+'\n')
need(f'''## Who paid, and who was invited'''+'\n')
need(f'''The sponsor's form for each of the two trips in August names one payer in box 1, the Congressional Institute. Box 3a is ticked: {q(32)}. Box 8b is ticked, too: {q(33)}. ({L("""Directors, page 11""","""S1""")}, {L("""schedulers, page 4""","""S2""")}.)'''+'\n')
need(f'''An addendum says who was invited.'''+'\n')
need(f'''- **Directors,** {L("""page 14""","""S1""")}: {q(34)}'''+'\n')
need(f'''- **Schedulers,** {L("""page 12""","""S2""")}: {q(35)}'''+'\n')
need(f'''The list of participants has 132 people for the directors and 70 for the schedulers. We give no names of staff.'''+'\n')
need(f'''Each filing has the approval of the House Committee on Ethics for the person who filed it. The letters are of {L("""August 6, page 9""","""S1""")}, and {L("""August 11, page 7""","""S2""")}.'''+'\n')
need(f'''## The same conference in the two years before'''+'\n')
need(f'''- **August 2025:** {L("""one talk of an hour on AI""","""S4""")} by Adam Thierer of the R Street Institute, a think tank: {q(36)} (page 21). Microsoft, Google and Meta are on the list of a resource fair (page 20). No company had an hour for its own AI.'''+'\n')
need(f'''- **February 2024:** {L("""one panel on AI""","""S5""")} with people from Microsoft, Meta and Google: {q(37)} (page 36).'''+'\n')
need(f'''This is the conference for legislative and communications directors.'''+'\n')
need(f'''## Check it'''+'\n')
need(f'''python3 -IB build/count.py --check'''+'\n')
need(f'''It counts everything on this page again from the tables and data. The last line is `PASS`. With your own copies of the papers in a folder, `python3 -IB build/count.py --papers FOLDER` looks for every quotation in them. It knows the files by their SHA-256. For PDF files it needs the program pdftotext.'''+'\n')
need(f'''## Who read it'''+'\n')
need(f'''The papers were read by Claude, an AI model made by Anthropic, one of the companies on this page. So please open the two programs and the two reports yourself.'''+'\n')
need(f'''# What speaks against a big reading, and what this page does not show'''+'\n',X)
need(f'''- **Lobbyists are on these programs anyway.** At least seven other people on the program of August 10 to 12 are on a lobbying report for the same quarter, each with the same firm or group: Marty Reiser, Dan Ziegler, Tom Wickham, Kyle Nevins, Ben Howard, Meg McGaughey and Chris Jaarda ([the table](tables/other_lobbyists_on_the_program.tsv)). Their hours on the program are about how ideas win, how the House works, oversight and American history. None of the seven is listed for a company's product. We looked up nine such names in the register, and not every name on the program.'''+'\n',X)
need(f'''- **The program is a plan.** It shows who was listed for the hour. No paper here says who came, who spoke or what was said.'''+'\n',X)
need(f'''- **On August 10, Mary Croghan and Meghan Dorn are the moderators.** Another name of the same company comes first in each of the two hours. Only on August 12, before the schedulers, are they listed without that word.'''+'\n',X)
need(f'''- **Schedulers don't write bills.** They plan the days of a member. The people who work on bills were at the conference of August 10.'''+'\n',X)
need(f'''- **A lesson in a product is not lobbying by the law's definition.** {L("""The law""","""S23""")} asks for a talk on behalf of a client about things like {q(43)}. Nobody knows from these papers that a bill came up.'''+'\n',X)
need(f'''- **All three companies had the same hour.** Google had it, too, and no name on Google's hours is on a report of Google for the quarter.'''+'\n',X)
need(f'''- **The House had approved the tools for its staff.** {L("""The Washington Post, August 13, 2026""","""S22""")}: {q(41)} There were conditions. {L("""POPVOX Foundation""","""S21""")}, which read the House's policy: {q(42)}'''+'\n',X)
need(f'''- **It was open.** Names and companies are printed on the program, and the filing is public. Only the word lobbyist is not there.'''+'\n',X)
need(f'''- **The House's rules we read don't forbid it.** No paper here shows that anybody broke a rule. The House also has a rule on who may plan a trip, section 204 of the same regulations. No paper here says that anybody from the three companies planned one.'''+'\n',X)
need(f'''- **The Senate's rule doesn't bind House staff.** It is on this page to compare. It has an exception for negligible contact, and it lets a lobbyist be at the events of a trip of one day.'''+'\n',X)
need(f'''- **No paper here says that a company paid for the trips.** The sponsor's form says that no other source gave money for them.'''+'\n',X)
need(f'''- **The sponsor's form has a sentence on lobbyists, and we don't say that it is wrong.** Box 11a is ticked for both trips: {q(48)} By the House's own definition a segment is only the way there and back. An hour at the hotel is not part of it.'''+'\n',X)
need(f'''- **Same name, same company, same quarter.** That is how we tie the program to the report. For Meghan Dorn there is a second paper, the program of June, which gives the job of Congressional Affairs Lead at OpenAI. For Mary Croghan there is {L("""Semafor of May 30, 2025""","""S24""")}: {q(46)}'''+'\n',X)
need(f'''- **The lobbying report doesn't say who worked on which bill.** Nine people stand in the same entry as the seven House bills.'''+'\n',X)
need(f'''- **Part of this was reported before.** The Howard Center for Investigative Journalism with Politico wrote in {L("""September 2024""","""S19""")} on this institute's conferences: {q(39)} CNBC wrote on {L("""August 3, 2026""","""S20""")} on OpenAI's training for Congress. We have not read every paper behind a paywall, so we don't say that nobody wrote about these hours.'''+'\n',X)
need(f'''- **There was other talk of AI in June.** The program for the chiefs of staff has a panel with a think tank on AI, too. In August no one else had an hour with AI in its title.'''+'\n',X)
need(f'''- **"Not on a report" is about the company's own report** for that quarter. It says nothing else about the person.'''+'\n',X)
need(f'''- **The filings are those of one traveler each.** The program and the lists in them are for the whole conference.'''+'\n',X)
need(f'''- **The number of people was counted by program** from lists that are not copied here, because they have the names of staff. A list of participants comes from the sponsor.'''+'\n',X)
need(f'''- **We have not read every conference of 2024 and 2025.** The two years before are shown for one of them, the one for the directors.'''+'\n',X)
need(f'''- **Curly quotation marks** are written as straight ones here. The Senate's page has the word agent twice in one place, and it stands here as it is there.'''+'\n',X)
for m in re.findall(r'\]\(((?!https:)[^)]+)\)',R+X):
    if m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
for m in re.findall(r'\]\((https:[^)]+(?:\([^)]*\))?[^)]*)\)',R+X):
    if m not in A.values() and m not in {x['filing_document_url'] for x in CR+DO}: bad('an address that is in no table: '+m)
print('\n'.join('WRONG '+f for f in F) if F else f'{len(out)} hours, {len(a)} and {len(o)} quarterly reports with the two names, {len(B)} House bills, {len(Q)} quotations, {len(S)} sources, {len(FL)} filings'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
