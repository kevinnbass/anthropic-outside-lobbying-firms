"""Reads the reports in data/ again and holds this page and its tables against them.  python3 -IB build/count.py --check"""
import hashlib,html,json,re,sys
from datetime import date,datetime
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text()
WANT='![Line 16 and line 18 of the two reports, cut from the printed forms side by side, with the same sentence and the same three names marked](CARD.png)'
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:110]}')
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
def same(n,want):
    got=rows(n)
    if len(got)!=len(want): bad(f'{n}: {len(got)} rows and not {len(want)}')
    for i,(g,w) in enumerate(zip(got,want),1):
        if list(g.values())!=[str(v) for v in w]: bad(f'{n} row {i}: {list(g.values())} and not {w}'[:300])
    return got
def flat(t): return re.sub(r'\s+',' ',t.replace('’',"'").replace('\u200b','').replace('\xa0',' ')).strip()
# the files
S={s['source_id']:s for s in rows('sources.tsv')}; Q=rows('tables/quotations.tsv'); T={z['id']:z['words'] for z in Q}
A={k:v['address'] for k,v in S.items()}
if list(S)!=[f'S{i}' for i in range(1,23)]: bad('the ids of the sources')
FILES='anthropic_2026q3.html ari_2026q3.html lda_kdcr_anthropic.json lda_kdcr_ari.json kdcr_2026q3_p1.json kdcr_2026q3_p2.json kdcr_2026q3_p3.json nav_ari.json nav_anthropic.json ari_all_p1.json ari_all_p2.json ari_all_p3.json anthropic_firms_2026q3.json pfa_990ez_2025.xml'.split()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if [s['file_in_data'] for s in S.values()]!=['data/'+f for f in FILES]+['']*8: bad('the files of the sources')
for k,s in S.items():
    if s['file_in_data'] and sha(O/s['file_in_data'])!=s['sha256_of_the_saved_file']: bad('sha256 of '+k)
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']) or not s['address'].startswith('https://') or s['day_read'] not in ('2026-12-23','2026-11-30','2026-12-24'): bad('source '+k)
if (O/'SHA256SUMS').exists():                                   # the finished folder has MANIFEST.sha256 in its place
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines())
    have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
        if f!='build/count.py' and f!='CARD.png' and re.search('/(home|mnt|tmp)/',(O/f).read_text()): bad('a path of a computer in '+f)
# the reports
def get(*fs): return sorted((x for f in fs for x in json.loads((O/'data'/f).read_text())['results']),key=lambda x:x['dt_posted'])
AN,GR,ALL,NG,NA=get(FILES[2]),get(FILES[3]),get(*FILES[4:7]),get(FILES[7]),get(FILES[8]); OF=[x for x in get(FILES[12]) if x['registrant']['name']!='ANTHROPIC']
RI=get(*FILES[9:12]); GA=[x for x in RI if x['client']['name'] in ('AMERICANS FOR RESPONSIBLE INNOVATION','AMERICANS FOR RESPONSIBLE INNOVATION (ARI)')]
if len(RI)!=52 or {x['registrant']['name'] for x in RI if x not in GA}!={'THE DUBERSTEIN GROUP INC.'}: bad('the reports for the group')
REC={}   # a report that stands in two files is the same in both
for f in FILES[2:13]:
    for x in get(f):
        v=json.dumps([x[k] for k in ('filing_type','filing_year','filing_period','income','dt_posted','termination_date','posted_by_name','lobbying_activities')]+[x['registrant']['name'],x['client']['name'],x['client']['effective_date']],sort_keys=True)
        if REC.setdefault(x['filing_uuid'],v)!=v: bad('two files differ on '+x['filing_uuid'])
OLD='Issues relating to safety, development and use of artificial intelligence.'; NEW='Issues relating to safety, development, economic impact, and use of artificial intelligence.'; A3='Leslie Zelenko','David Peluso','MJ Kenny'
def who(x):
    d={}
    for a in x['lobbying_activities']:
        for y in a['lobbyists']:
            f=y['lobbyist']['first_name']; d[(f if f=='MJ' else f.title())+' '+y['lobbyist']['last_name'].title()]=1
    return list(d)
def txt(x): return '\n'.join(a['description'] or '' for a in x['lobbying_activities'])
def usd(x): return int(float(x['income'])) if x['income'] else 0
last=lambda n:n.split()[-1]
def shared(P,Z): return '; '.join(sorted({n for x in P for n in who(x)}&{n for x in Z for n in who(x)},key=last))
ORD={'first_quarter':'first','second_quarter':'second','third_quarter':'third','fourth_quarter':'fourth'}
qu=lambda x:f"{ORD[x['filing_period']]} quarter of {x['filing_year']}"
MO='January February March April May June July August September October November December'.split()
def day(s): return f'{MO[int(s[5:7])-1]} {int(s[8:10])}, {s[:4]}'
def when(s): h=int(s[11:13]); return f"{day(s)}, {h-12 if h>12 else h}:{s[14:16]} {'PM' if h>=12 else 'AM'}"
# the two printed forms
def form(n):
    t=html.unescape(re.sub(r'<[^>]+>','\n',re.sub(r'<(script|style).*?</\1>','',(O/'data'/n).read_text(),flags=re.S))); L=[z for z in map(flat,t.split('\n')) if z]
    i=L.index('16. Specific lobbying issues'); j=L.index('New',i); k=next(n for n in range(j,len(L)) if L[n].startswith('19.')); v=L[j+1:k]
    return dict(client=L[L.index('7. Client Name')+3],work=L[i+1],names=[f'{a} {b}' for a,b in zip(v[::2],v[1::2])],usd=L[L.index('$')+1],signed=L[L.index('Date',L.index('Signature'))+1])
f1,f2=form(FILES[0]),form(FILES[1])
for f,x in ((f1,AN[-1]),(f2,GR[-1])):
    a=next(a for a in x['lobbying_activities'] if NEW in a['description'])
    if flat(a['description'])!=f['work'] or {n for n in who(dict(lobbying_activities=[a]))}!=set(f['names']) or f['usd']!=f'{usd(x):,.2f}' or f['client'].upper()!=x['client']['name'] or datetime.strptime(f['signed'],'%m/%d/%Y %I:%M:%S %p').isoformat()!=x['dt_posted'][:19]: bad('form and register: '+f['client'])
if not f1['work']==NEW or not f2['work'].startswith(NEW+' '): bad('line 16')
if set(f1['names'])&set(f2['names'])!=set(A3): bad('the three names')
same('tables/reports.tsv',[(f'R{i}',f['client'],f['work'],'; '.join(f['names']),x['filing_document_url']) for i,f,x in ((1,f1,AN[-1]),(2,f2,GR[-1]))])
b=lambda n:f'**{n}**' if n in A3 else n
need(f"| Third quarter of 2026 | [Report for Anthropic]({AN[-1]['filing_document_url']}) | [Report for Americans for Responsible Innovation]({GR[-1]['filing_document_url']}) |"); need(f"| Filed, Washington time | {when(AN[-1]['dt_posted'])} | {when(GR[-1]['dt_posted'])} |")
need(f"| The work, line 16 | **{NEW}** | **{NEW}**{f2['work'][len(NEW):]} |"); need(f"| The lobbyists, line 18 | {', '.join(map(b,f1['names']))} | {', '.join(map(b,f2['names']))} |"); need(f"| Income of the firm in the quarter | ${usd(AN[-1]):,} | ${usd(GR[-1]):,} |")
if any([a['general_issue_code'] for a in x['lobbying_activities']]!=['SCI','BUD'] for x in (AN[-1],GR[-1])): bad('the second entry')
# four quarters
W=[]
for a in AN[1:]:
    g=next(x for x in GR if usd(x) and qu(x)==qu(a)); s=[z for z in (OLD,NEW) if z in txt(a) and z in txt(g)]; W.append((qu(a),a['dt_posted'],g['dt_posted'],'/'.join(s),shared([a],[g])))
same('tables/four_quarters.tsv',W)
for q,a,g,s,n in W: need(f"| {q.capitalize()} | {when(a)} | {when(g)} | {s} | {n.replace('; ',', ')} |")
if [w[3] for w in W]!=[OLD,OLD,NEW,NEW] or [set(w[4].split('; '))==set(A3) for w in W]!=[False,False,True,True] or len(W[0][4].split('; '))!=2 or len(W[1][4].split('; '))!=2 or W[0][4]==W[1][4]: bad('the four quarters')
gap=(datetime.fromisoformat(W[2][2])-datetime.fromisoformat(W[2][1])).total_seconds()
if round(gap/60)!=5: bad('five minutes')
need('The two reports of July 17 came in at 5:10:21 PM and 5:15:07 PM.')
if (W[2][1][:19],W[2][2][:19])!=('2026-07-17T17:10:21','2026-07-17T17:15:07'): bad('July 17')
o=next(x for x in GR if OLD in txt(x))
if o['dt_posted'][:10]!='2024-10-15' or OLD not in txt(AN[0]) or AN[0]['dt_posted'][:10]!='2026-01-16' or AN[0]['filing_type']!='RR': bad('who had the sentence first')
need(f"It stands there since [the report of October 15, 2024]({A.get('S4')}): \"{OLD}\" The firm's [registration for Anthropic]({A.get('S3')}), filed on January 16, 2026, has it word for word.")
# 69 papers
n=len(ALL); rr=sum(x['filing_type']=='RR' for x in ALL); cl=len({x['client']['name'] for x in ALL}); three=[x['client']['name'] for x in ALL if set(A3)<=set(who(x))]; sent=[x['client']['name'] for x in ALL if NEW in txt(x)]; ai=[x['client']['name'] for x in ALL if 'artificial intelligence' in txt(x).lower()]
yn=lambda v:'yes' if v else 'no'
same('tables/all_69_papers.tsv',[(x['client']['name'],x['filing_type_display'],'; '.join(who(x)),yn(set(A3)<=set(who(x))),yn(NEW in txt(x)),yn('artificial intelligence' in txt(x).lower()),x['filing_document_url']) for x in sorted(ALL,key=lambda x:(x['client']['name'],x['dt_posted']))])
if len({x['filing_uuid'] for x in ALL})!=69 or sorted(three)!=sorted(sent) or sorted(three)!=['AMERICANS FOR RESPONSIBLE INNOVATION','ANTHROPIC, PBC'] or sorted(set(ai)-set(three))!=['ADVAMED IMAGING','MOZILLA CORPORATION','PINTEREST INC.']: bad('the 69 papers')
need(f"The firm filed {n} papers for the third quarter of 2026: {n-rr} quarterly reports and {rr} registrations, for {cl} clients. The three names stand together on two of them, the one for Anthropic and the one for the group. The sentence stands on the same two and on no other. {len(ai)} of the {n} name artificial intelligence. The other {len(ai)-2} are for AdvaMed Imaging, Mozilla and Pinterest."); need(f'## All {n} papers of the firm'); need(f'[all {n} papers of the firm]')
# income
W=[]; tot={}
for c,Z in (('Anthropic',AN),('Americans for Responsible Innovation',GR)):
    d={}
    for x in Z:
        k='no money on it' if not usd(x) else 'no, the same quarter a second time' if qu(x) in d else 'yes'
        if k=='yes': d[qu(x)]=usd(x)
        W.append((c,x['filing_type_display'],x['dt_posted'],qu(x),usd(x) or '',k,x['filing_document_url']))
    tot[c]=d
same('tables/income_by_report.tsv',W); a,g=tot.values()
tw=[r[2] for r in W if r[3]=='first quarter of 2025']
if len(tw)!=2 or (datetime.fromisoformat(tw[1])-datetime.fromisoformat(tw[0])).total_seconds()!=8 or [v for v in g.values()][3:]!=[90000]*8 or [v for v in a.values()][1:]!=[60000]*3: bad('the income')
need(f"- **Americans for Responsible Innovation:** ${sum(g.values()):,} from March 2024 to September 2026, and $90,000 in every quarter since the end of 2024. The report for the first quarter of 2025 was filed twice, eight seconds apart. It is counted once."); need(f"- **Anthropic:** ${sum(a.values()):,} from December 17, 2025 to September 2026, and $60,000 in every quarter of 2026.")
# the outside firms
W=[]; out={}
for x in GA:
    if x['registrant']['name']!='AMERICANS FOR RESPONSIBLE INNOVATION': out.setdefault(x['registrant']['name'],[]).append(x)
for f,Z in sorted(out.items(),key=lambda z:z[1][0]['client']['effective_date']):
    P=AN if f.startswith('KOUNT') else NA if f.startswith('NAVIG') else []; d={qu(x):usd(x) for x in Z}
    W.append((f,Z[0]['client']['effective_date'],Z[0]['dt_posted'],Z[-1]['dt_posted'],Z[-1]['termination_date'] or '',sum(d.values()),P[0]['client']['effective_date'] if P else '',shared(Z,P)))
same('tables/firms_of_the_group.tsv',W); same('tables/firms_of_anthropic_2026q3.tsv',[(x['registrant']['name'],x['client']['name'],x['client']['effective_date'],usd(x),x['filing_document_url']) for x in OF])
if len(W)!=4 or len(OF)!=9 or not W[0][0].startswith('NAVIG') or not W[1][0].startswith('KOUNT') or {w[0] for w in W[2:]}&{x['registrant']['name'] for x in OF} or W[0][7]!='Ryan Berger; Andy Keiser; Sarah (Beatty) Rogers': bad('the outside firms')
need(f"It has worked for Americans for Responsible Innovation since {day(GR[0]['client']['effective_date'])} and for Anthropic since {day(AN[0]['client']['effective_date'])}.")
need(f"Navigators Global worked for the group from [{day(W[0][1])} to {day(W[0][4])}]({A.get('S8')}) and reported ${sum(map(usd,NG)):,}. It has worked for Anthropic [since {day(W[0][6])}]({A.get('S9')}) and reported ${sum(map(usd,NA)):,}. Andy Keiser, Ryan Berger and Sarah (Beatty) Rogers stand on reports for both clients, not at the same time.")
need('The group has had four outside firms. Navigators Global and Kountoupes Denham Carr & Reid were the first two.')
def months(p,q): p,q=date.fromisoformat(p),date.fromisoformat(q); return (q.year-p.year)*12+q.month-p.month-(q.day<p.day)
# passages
AD='S1 S2 S4 S3 S15 S15 S15 S18 S18 S19 S20 S21 S22 S22'.split(); FI='Kountoupes Denham Carr & Reid'
if [(z['id'],z['source_id'],z['day'],z['who']) for z in Q]!=[(f'Q{i+1}',AD[i],*z) for i,z in enumerate([('2026-10-15',FI),('2026-10-15',FI),('2024-10-15',FI),('2026-01-16',FI)]+[('2026-03-19','Brad Carson')]*3+[('2026-10-19','Brad Carson')]*2+[('2026-02-12','Anthropic'),('2026-07-21','Anthropic'),('2026-12-24',FI),('2026-12-24','United States Code'),('2026-12-24','United States Code')])]: bad('who, when and where of a passage')
for z in Q:
    if z['source_id'] in S and (z['address'],z['sha256_of_the_saved_file'])!=(A[z['source_id']],S[z['source_id']]['sha256_of_the_saved_file']): bad('address or sha256 of '+z['id'])
    if z['source_id'] in S and z['source_id'] not in ('S1','S2','S3','S4') and day(z['day']) not in S[z['source_id']]['what']: bad('day of '+z['id'])
if [T.get(f'Q{i}') for i in range(1,5)]!=[f1['work'],f2['work'],txt(o).split('\n')[0],txt(AN[0])]: bad('a passage of the reports')
need(f"On [The Chuck ToddCast, March 19, 2026]({A.get('S15')}), Brad Carson said of the group: \"{T.get('Q5')}\" In the same talk Brad Carson said: \"{T.get('Q7')}\".")
need('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.'); need(f"[February 12]({A.get('S19')}): \"{T.get('Q10')}\". [July 21]({A.get('S20')}): \"{T.get('Q11')}\"")
need(f"Brad Carson is also the president of [Public First Action]({A.get('S14')}), by its tax return for 2025."); p=(O/'data'/FILES[13]).read_text()
if not re.search(r'<PersonNm>BRAD CARSON</PersonNm>\s*<TitleTxt>PRESIDENT</TitleTxt>',p) or 'PUBLIC FIRST ACTION' not in p or '<TaxPeriodEndDt>2025-12-31<' not in p: bad('the tax return')
KEEP='We take no money from the tech sector at all.|We don\'t take any kind of corporate contributions like you might see in other groups in Washington|you should know that that super PAC network of which Anthropic is a contributor, I actually run that as well|the bill text that\'s circulating does not meet the minimum requirements necessary for federal guardrails to keep AI development safe|It\'s worth acknowledging the seriousness with which Anthropic has approached this issue and some strong sections in their draft text|Anthropic is contributing $20 million to Public First Action|We\'re contributing an additional $20 million to Public First Action, bringing our total support to $40 million.'.split('|')+['Since founding KDCR Partners in 2007','on the request of the official at the time of the lobbying contact','identify the client on whose behalf the lobbying contact is made']
if [z['words'] for z in Q[4:]]!=KEEP: bad('a passage from a talk or a web page')
for t in (R,X):
    for x in re.findall(r'"([^"\n]+)"',t):
        if not any(x in w for w in T.values()): bad('a passage that is in no table: '+x[:80])
# Lisa Kountoupes, and who has to say which client is calling
LK='Lisa Kountoupes'; g25=[x for x in GR if x['filing_year']<2026]; g26=[x for x in GR if x['filing_year']==2026]; a26=[x for x in AN if x['filing_year']==2026]
if not g25 or not all(LK in who(x) for x in g25) or not g26 or any(LK in who(x) for x in g26) or len(AN)!=5 or not all(LK in who(x) for x in AN): bad('where Lisa Kountoupes stands')
four={n for x in a26 for n in who(x)}
if four!={LK,*A3} or not four<={n for x in GR for n in who(x)} or set(who(AN[0]))-four!={'Adam Hechavarria','Lori Denham'} or set(who(AN[0]))-{n for x in GR for n in who(x)}!={'Lori Denham'}: bad('the four, and the two more names')
need("The name is on the firm's registration for the group and on all of its reports for the group for 2024 and 2025, and on none for 2026. It is on all five papers of the firm for Anthropic."); need('So all four lobbyists on the firm\'s reports for Anthropic for 2026 have also stood on reports for the group: Lisa Kountoupes, Leslie Zelenko, MJ Kenny and David Peluso. The registration for Anthropic has two more names. Adam Hechavarria is on the group\'s reports, too. Lori Denham is on no paper for the group.')
need(f"\"{T.get('Q12')}\" ([the firm]({A.get('S21')}))"); need(f"[United States Code, title 2, section 1609]({A.get('S22')}). A lobbyist who speaks with a member of Congress or their staff has to \"{T.get('Q14')}\", but only \"{T.get('Q13')}\".")
# the other sentences
for w in ('# Anthropic and the group that asks Congress for AI rules have the same three lobbyists, and their reports describe the work in the same sentence','Kountoupes Denham Carr & Reid is a lobbying firm in Washington.','Leslie Zelenko, David Peluso and MJ Kenny stand on both accounts in the second and the third quarter of 2026. In July 2026 the sentence that describes the work changed. It changed in both reports on one day, about five minutes apart.','Each report has a second entry on the federal budget. The table shows the first.','a busy firm may use one text for two clients in one field.','Times are Washington time. The new words are "economic impact".',"The older sentence was in the group's reports first.",'Brad Carson is the president of Americans for Responsible Innovation.','are two organizations. That money went to the first.','The last line is `PASS`.','an AI model made by Anthropic, one of the two clients on this page.'): need(w)
from collections import defaultdict
by=defaultdict(lambda:dict(lobbying_activities=[]),{x['client']['name']:x for x in ALL}); clients=set(by); 
if not all({'David Peluso','MJ Kenny'}<=set(who(by[z])) for z in ('MOZILLA CORPORATION','PINTEREST INC.')) or 'Leslie Zelenko' not in who(by['ADVAMED IMAGING']): bad('the other three with artificial intelligence')
goo=by['GOOGLE CLIENT SERVICES, LLC']; two=sum({'David Peluso','MJ Kenny'}<=set(who(x)) for x in ALL)-2
if {re.sub(' D ',' ',x['posted_by_name']) for x in ALL+[AN[-2],GR[-2]]}!={'Teresa Schofield'}: bad('who filed')
if 'David Peluso' not in who(goo) or 'data centers' not in txt(goo) or 'artificial' in txt(goo).lower() or not {'HP INC','MOZILLA CORPORATION','PINTEREST INC.','DISCORD INC','T-MOBILE USA, INC.'}<=clients: bad('the other clients')
if set(f1['names'])-set(who(GR[-1]))!={'Lisa Kountoupes'} or set(f2['names'])-set(who(AN[-1]))!={'Adam Hechavarria','Denise Northrup'}: bad('who stands on one report only')
if {z['name'] for x in (AN[-1],GR[-1]) for q in x['lobbying_activities'] for z in q['government_entities']}!={'HOUSE OF REPRESENTATIVES','SENATE'}: bad('House and Senate')
for w in ('**The plain reading: a busy firm with one text for two AI clients.**',f'One person at the firm, Teresa Schofield, filed all {n} papers of the quarter, and both reports of July 17.','**Nothing says that either client knew**',"The reports don't say who wrote the sentence.",'**No paper says who met whom.** The reports name the House and the Senate. They name no member, no day and no meeting.',"They don't say that the three spoke for both clients in one talk",'**It is legal and common.**',f"**The group hired the firm first,** {months(GR[0]['client']['effective_date'],AN[0]['client']['effective_date'])} months before Anthropic did. The older sentence was in the group's reports first, too.",
f"**The group has publicly criticized Anthropic's draft bill.** Brad Carson in [the statement of October 19, 2026]({A.get('S18')}): \"{T.get('Q8')}\". The same statement has praise, too: \"{T.get('Q9')}\".",'**Brad Carson says openly that Brad Carson runs the network, too,** the one that Anthropic gave money to.',f"**Nothing here says that Anthropic pays the group.** Brad Carson on the group: \"{T.get('Q6')}\". Just before that, Brad Carson said that some people who give to the group work at the AI companies.",'another organization with the same president.',"**The two reports are not the same.** The group's goes on with biosecurity and data centers. Lisa Kountoupes stands only on Anthropic's in that quarter, Adam Hechavarria and Denise Northrup only on the group's.",'**The three are together on both accounts in two quarters,** the second and the third of 2026. In the two quarters before, two names stood on both, and not the same two.',f'**The firm has {cl} clients on its papers of that quarter.** Google, HP, Mozilla, Pinterest, Discord and T-Mobile are among them. David Peluso stands on the report for Google, too. That report names data centers and not artificial intelligence. David Peluso and MJ Kenny stand together on {two} more reports of the quarter. Two of those, for Mozilla and Pinterest, name artificial intelligence, too, and so does the report for AdvaMed Imaging, with Leslie Zelenko on it.',
'**Anthropic had nine outside firms in that quarter,** one of them as a helper of another. The group has had four since 2024. The other two of the group, Mindset Advocacy and Neil Hill Global Strategies, are not among',f'more than {months(W[0][4],W[0][6])} months before it began for Anthropic.','rounded to $10,000.','**Responsible Innovation Labs is another organization.** Its firm, The Duberstein Group, is not counted here','each passage twice','**We have not searched everywhere**'): need(w,X)
if [l for l in R.split('\n') if l.startswith('![') or l=='PICTURE_LINE_HERE']!=[WANT] or R.split('\n')[2]!=WANT: bad('the picture line')
for m in re.findall(r'\]\(((?!https:)[^)]+)\)',R+X):
    if m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
print('\n'.join('WRONG '+f for f in F) if F else f'{n} papers of the firm, {len(AN)} and {len(GR)} for the two clients, ${sum(a.values()):,} and ${sum(g.values()):,}, {len(Q)} passages, {len(S)} sources'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
