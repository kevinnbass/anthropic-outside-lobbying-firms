"""Counts everything again from data/ and holds the tables and pages against the count.
python3 -IB build/count.py --check    compares, changes nothing, last line PASS or FAIL
python3 -IB build/count.py --write    writes tables, sources.tsv, README.md and LIMITS.md anew from data/"""
import hashlib,html,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; BAD=[]
def must(c,t):
    if not c: BAD.append(t)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MO='January February March April May June July August September October November December'.split()
day=lambda s:f'{MO[int(s[5:7])-1]} {int(s[8:10])}, {s[:4]}'
N='zero one two three four five six seven eight nine ten eleven twelve'.split()
# the fingerprint of every file in data/: the numbers below were counted from these and no others
PIN='964380271e6396c11918c895730dcfce8d8df0865085bf33536a1ae8774abbf7'
DF=sorted(p for p in (O/'data').iterdir()); FP=hashlib.sha256(''.join(f'{sha(p)} {p.name}\n' for p in DF).encode()).hexdigest()
if '--pin' in sys.argv: print(FP); sys.exit()
must(FP==PIN,'the files in data/ are not the ones that were counted')
J=lambda n:json.loads((O/f'data/{n}.json').read_text())
REG=['anthropic_own_reports','search_national_security_safeguards_act','search_national_security_safeguards','search_thune_klobuchar','amazon_2026','microsoft_2026','openai_2026']
D={n:J(n) for n in REG}; SID={n:f'S{i}' for i,n in enumerate(REG,1)}
for n,d in D.items():
    must(d['count']==len(d['results']),n+': not all lines')
    for x in d['results']: must(x['filing_document_url']==f"https://lda.gov/filings/public/filing/{x['filing_uuid']}/print/",'an address in '+n)
NAME=re.compile(r'national security safeguards',re.I)
pages=lambda x:list(dict.fromkeys(a['description'] or '' for a in x['lobbying_activities'])); text=lambda x:'\n'.join(pages(x))
uniq=lambda n:list({x['filing_uuid']:x for x in D[n]['results']}.values())
# ---- Anthropic's own reports
OWN=[x for x in D['anthropic_own_reports']['results'] if x['filing_type_display'].endswith('Quarter - Report')]; HAS=[x for x in OWN if NAME.search(text(x))]
JUL,OCT=[next(x for x in OWN if x['filing_uuid'].startswith(u)) for u in ('812e5787','d0b9f104')]
must(HAS==[JUL,OCT] and OWN[-2:]==[JUL,OCT] and len(OWN)==11,'the name stands on the last two of eleven reports')
must([day(x['dt_posted']) for x in HAS]==['July 20, 2026','October 20, 2026'],'the filing days')
# ---- the government's record of bills
L=[l.split('\t') for l in (O/'data/bill_titles.tsv').read_text().rstrip('\n').split('\n')][1:]; KEY={r[0]:r for r in L}; must(len(KEY)==len(L),'a bill twice')
BI=[r for r in L if re.match(r'(H\.R\.|S\.)\d',r[0])]; RES=len(L)-len(BI); nb,nr=f'{len(BI):,}',f'{RES:,}'
titled=lambda w:[r[0] for r in L if w.lower() in r[3].lower()]
must(not any(NAME.search(r[3]) for r in L),'a bill has the name'); must(titled('Secure A.I. Development Act of 2026')==['S.5061'],'the control among the titles')
last=max(r[1] for r in L); must((nb,nr,last)==('17,660','3,286','2026-12-20'),f'the bills: {nb} {nr} {last}')
TX=[l.split('\t')[0] for l in (O/'data/bill_texts_read.tsv').read_text().rstrip('\n').split('\n')][1:]; must(len(TX)==1085 and 'BILLS-119s5953is.xml' in TX and KEY['S.5953'][3].startswith('Frontier Model Visibility Act'),'the texts'); nt=f'{len(TX):,}'
# ---- the two forms, line by line, from the longest description on each
START=re.compile(r'(?P<b>H\.R\.|S\.) ?(?P<n>\d+) - |(?P<a>S\.Amdt\.\d+) to |(?P<s>(?:Artificial Intelligence|AI) National Security Safeguards Act)|(?P<d>FY2027 National Defense Authorization Act)|FY2027 U\.S\.|BIS-|Executive Order |Matters related')
def lines(x):
    t=max(pages(x),key=len); M=list(START.finditer(t)); R=[]
    for m,e in zip(M,[*[m.start() for m in M[1:]],len(t)]):
        w=t[m.start():e].strip()
        if m['b']: num=m['b']+m['n']; name=t[m.end():e].split(';')[0].strip()
        elif m['a']: num=m['a']; name='amendment to '+t[m.end():e].split(';')[0].strip()
        elif m['s'] or m['d']: num='no number'; name=m['s'] or m['d']
        else: continue
        must(';' in w,'a line without a semicolon: '+w)
        R.append((len(R)+1,num,name,w,w.split(';',1)[1].strip(),KEY[num][1] if num in KEY else '',x['filing_document_url']))
        if m['b']: must(num in KEY,'a number that is not in the record: '+num)
    for p in pages(x):                                    # nothing with a number on the shorter pages that is not on the longest
        for m in re.finditer(r'(H\.R\.|(?<![\w.])S\.) ?(\d+)\b',p): must(m[1]+m[2] in {r[1] for r in R},'a number that was not read: '+m[0])
    return R
T={}; HD='place number name exact_words what_the_form_says brought_in address'
BO,BJ=lines(OCT),lines(JUL); T['bills_on_the_form']=(HD,BO); T['bills_on_the_july_form']=(HD,BJ)
num=lambda R:[r for r in R if re.match(r'(H\.R\.|S\.)\d',r[1])]; non=lambda R:[r[2] for r in R if r[1]=='no number']
nO,nJ=len(num(BO)),len(num(BJ)); LONG,SHORT='Artificial Intelligence National Security Safeguards Act','AI National Security Safeguards Act'
must((len(BO),nO,non(BO))==(20,18,[LONG]) and [r[1] for r in BO][-2:]==['S.Amdt.6561','no number'],f'the October form: {len(BO)} {nO} {non(BO)}')
must((len(BJ),nJ,non(BJ))==(14,12,['FY2027 National Defense Authorization Act',SHORT]),f'the July form: {len(BJ)} {nJ} {non(BJ)}')
ND=KEY['H.R.8800']; must('National Defense Authorization Act for Fiscal Year 2027' in ND[3] and ND[1]=='2026-05-13' and 'H.R.8800' in {r[1] for r in BO},'the defense bill')
# ---- the searches
def gov(n): a=J('govinfo_'+n); return a['asked']['query'],a['answer']['iTotalCount'],[re.sub('<[^>]+>','',r['line1']) for r in a['answer']['resultSet']],a['sha256_of_the_answer']
GZ=[gov(n) for n in ('long_name','short_name','core')]; GC=gov('control_S5061')
must([g[1] for g in GZ]==[0,0,0] and [g[0] for g in GZ]==[f'"{LONG}"',f'"{SHORT}"','"National Security Safeguards Act"'] and GC[1]==1 and GC[2]==['S. 5061 (IS) - Secure Artificial Intelligence Development Act of 2026'],'the search on govinfo')
SA=html.unescape(re.sub('<[^>]+>','',(O/'data/senate_amendment_6561.htm').read_text(errors='replace'))); must(not NAME.search(SA) and 'Mr. SCHIFF (for himself and Mr. Banks) submitted' in ' '.join(SA.split()),'the amendment')
reg={n:(D[n]['count'],len(uniq(n)),sorted({x['client'] for x in uniq(n)}),[x for x in uniq(n) if x['registrant']!='ANTHROPIC']) for n in REG[1:4]}
for n in REG[1:3]: must(reg[n][:2]==(6,2) and not reg[n][3] and {x['filing_uuid'] for x in uniq(n)}=={JUL['filing_uuid'],OCT['filing_uuid']},n)
must(reg[REG[3]][:3]==(3,2,['OPENAI OPCO, LLC','SECURE AI PROJECT INC.']),'the control in the register')
adr=lambda n:D[n]['cut_from']['address']; BULK='https://www.govinfo.gov/bulkdata/BILLSTATUS/119'; WSS='https://www.govinfo.gov/wssearch/search'
ctl='Thune, Klobuchar and artificial intelligence: 3 lines, 2 reports, OpenAI and Secure AI Project'
T['searches']=('id what_was_searched words_or_way papers up_to found_outside_anthropics_two_reports what_was_found control_that_was_found address',[
('A1','lobbying register, reports of 2026, description of the work','"National Security Safeguards Act"','every report of 2026, the register gives no total','2026-12-24',0,'6 lines, 2 reports, both Anthropic\'s own',ctl,adr(REG[1])),
('A2','lobbying register, reports of 2026, description of the work','"National Security Safeguards"','every report of 2026, the register gives no total','2026-12-24',0,'6 lines, 2 reports, both Anthropic\'s own',ctl,adr(REG[2])),
('B1','the government\'s record of House and Senate bills of the 119th Congress','every title',len(BI),last,0,'nothing','S.5061, Secure A.I. Development Act of 2026',BULK),
('B2','the government\'s record of resolutions of the 119th Congress','every title',RES,'2026-12-04',0,'nothing','S.5061, among the bills in the same table',BULK),
('B3','texts of bills and resolutions published December 3 to 23, 2026','whole text',len(TX),'2026-12-23',0,'nothing','S.5953, Frontier Model Visibility Act','https://www.govinfo.gov/bulkdata/BILLS/119/2'),
('C1','govinfo.gov, the government\'s own search over bills, the Congressional Record and committee reports',' and '.join(g[0] for g in GZ)+', one after the other','the search gives no total','2026-12-24',sum(g[1] for g in GZ),'nothing','S. 5061, by its exact title',WSS),
('D1','Senate Amendment 6561, which stands beside the name on the form','whole text',1,'2026-07-13',0,'nothing, it is on another subject','its own heading','https://www.govinfo.gov/content/pkg/CREC-2026-07-13/html/CREC-2026-07-13-pt1-PgS3749-2.htm'),
('D2','the draft bill of Anthropic that Politico reported on','whole text, 37 pages',1,'2026-09-29',0,'nothing, it has two other titles','its two titles','not linked here')])
# ---- how others write it
AM,MS,OA=D['amazon_2026']['results'],D['microsoft_2026']['results'],D['openai_2026']['results']; q=lambda x:{'first':'Q1','second':'Q2','third':'Q3','fourth':'Q4'}[x['filing_period'].split('_')[0]]+' '+str(x['filing_year'])
OQ=[(x,'Amazon',p,'draft bill - no numbers') for x in AM for p in ('the ENFORCE Act (draft bill - no numbers)','the National Defense Authorization Act (draft bill - no numbers)','the Intelligence Authorization Act (IAA) for Fiscal Year 2027 (draft bill - no numbers)','the Credit Card Competition Act (draft bill - no numbers)') if p in text(x)]
OQ+=[(x,'Microsoft',p,p.split('(')[1][:-1]) for x in MS for p in ('American Data Privacy and Protection Act (no bill number)','Deceptive Experiences To Online Users Reduction Act (no bill number)','National Defense Authorization Act (No Bill Number)','Intelligence Authorization Act (No Bill Number)') if p in text(x)]
o3=OA[-1]; TK='the Thune-Klobuchar Artificial Intelligence Research, Innovation, and Accountability Act discussion draft'; SF='Secure Frontier AI Act'
OQ+=[(o3,'OpenAI',TK,'discussion draft'),(o3,'OpenAI',SF,'nothing')]+[(JUL,'Anthropic','FY2027 National Defense Authorization Act','nothing'),(JUL,'Anthropic',SHORT,'nothing'),(OCT,'Anthropic',LONG,'nothing')]
for x,w,p,a in OQ: must(p in text(x),f'{w}: not in the report: {p}')
for c,Z in (('no numbers',AM),('no bill number',MS)): must(sum(len(re.findall(re.escape(c),text(x),re.I)) for x in Z)==sum(c in p.lower() for x,w,p,a in OQ if x in Z),'a note that was not read: '+c)
must((len(AM),len(MS),sum(w=='Amazon' for _,w,*_ in OQ),sum(w=='Microsoft' for _,w,*_ in OQ))==(3,3,6,8),'the notes of Amazon and Microsoft'); must(all(x['registrant']==x['client'] for x in AM+MS+OA),'own reports')
must(not titled(SF) and not titled('American Data Privacy and Protection Act'),'a bill of that name'); a3=AM[-1]; must('the Intelligence Authorization Act (IAA) for Fiscal Year 2027 (S. 4615)' in text(a3) and q(o3)==q(a3)==q(MS[-1])=='Q3 2026','Amazon in the third quarter')
T['how_others_write_it']=('company report filed exact_words what_the_form_adds address',[(w,q(x),x['dt_posted'][:10],p,a,x['filing_document_url']) for x,w,p,a in OQ])
# ---- quotations and sources
POL=('S14','Politico, "Anthropic quietly pitches its own AI safety bill to lawmakers", copy on Yahoo News','https://www.yahoo.com/news/politics/articles/anthropic-quietly-pitches-own-ai-214514987.html','62d35caed03e11c0c02ced5fae4fb3a9f3311717589cf566e04b8e57d831d4d8')
DRA=('S15','The draft bill of Anthropic, "Last edited 9/29/26", 37 pages','not linked here, see S14','9bc98f8db7e848fdd2d0cd3d6ca117f7dfc7937b62ba333943eda8bb688305a2')
VIS=('S16','Anthropic, statement of February 12, 2026','https://www.anthropic.com/news/donate-public-first-action','a80f1e661d8b8340539f3f680a25350e18ca0c1e9146a02fb3305deecf26755f')
WK='description of the work'; prov='; provisions related to Artificial Intelligence'
QL=[('anthropic_own_reports',JUL,'Anthropic',SHORT+prov),('anthropic_own_reports',OCT,'Anthropic',LONG+prov),('anthropic_own_reports',JUL,'Anthropic','FY2027 National Defense Authorization Act'),('anthropic_own_reports',OCT,'Anthropic','H.R.8800 - National Defense Authorization Act for Fiscal Year 2027'),('anthropic_own_reports',OCT,'Anthropic','S.Amdt.6561 to S.4784'),
('amazon_2026',a3,'Amazon','the ENFORCE Act (draft bill - no numbers)'),('amazon_2026',AM[0],'Amazon','the Intelligence Authorization Act (IAA) for Fiscal Year 2027 (draft bill - no numbers)'),('amazon_2026',a3,'Amazon','the Intelligence Authorization Act (IAA) for Fiscal Year 2027 (S. 4615)'),
('microsoft_2026',MS[-1],'Microsoft','American Data Privacy and Protection Act (no bill number)'),('openai_2026',o3,'OpenAI',TK),('openai_2026',o3,'OpenAI',SF),('search_thune_klobuchar',uniq('search_thune_klobuchar')[-1],'Secure AI Project','(draft) Senators Thune-Klobuchar AI Safety bill')]
W=[]
for n,x,w,t in QL: must(t in text(x) and x['filing_uuid'] in {y['filing_uuid'] for y in D[n]['results']},'not in its report: '+t); W.append((f'Q{len(W)+1}',SID[n],x['dt_posted'][:10],w,WK,t,x['filing_document_url'],D[n]['cut_from']['sha256']))
SAH='COLLABORATION ON ADVERSARIAL THREATS AND AI SECURITY RISKS'; must(SAH in ' '.join(SA.split()),'heading of the amendment')
for s,dy,w,p,t in ((('S13','','https://www.govinfo.gov/content/pkg/CREC-2026-07-13/html/CREC-2026-07-13-pt1-PgS3749-2.htm',sha(O/'data/senate_amendment_6561.htm')),'2026-07-13','Congressional Record, page S3749','heading of Senate Amendment 6561',SAH),
(POL,'2026-10-16','Politico','headline',"Anthropic quietly pitches its own AI safety bill to lawmakers"),(POL,'2026-10-16','a spokesperson of Anthropic','in the story',"This bill represents the proposals outlined in Anthropic's Advanced AI Framework"),
(DRA,'2026-09-29','the draft','short title, first name','Artificial Intelligence Evaluation, Governance, and Incident Safety (AEGIS) Act'),(DRA,'2026-09-29','the draft','short title, second name','Advanced Artificial Intelligence Accountability Act of 2026'),
(VIS,'2026-02-12','Anthropic','first of the policy priorities it lists','AI model transparency safeguards that give the public more visibility into—and thus, greater confidence that—frontier AI companies are responsibly managing risks')): W.append((f'Q{len(W)+1}',s[0],dy,w,p,t,s[2],s[3]))
T['quotations']=('id source_id day who where words address sha256_of_the_saved_original',W)
WH={'anthropic_own_reports':"All of Anthropic's own lobbying papers",'search_national_security_safeguards_act':'Search in the reports of 2026: "National Security Safeguards Act"','search_national_security_safeguards':'Search in the reports of 2026: "National Security Safeguards"','search_thune_klobuchar':'Control search in the reports of 2026: Thune, Klobuchar, artificial intelligence','amazon_2026':"Amazon's own reports of 2026",'microsoft_2026':"Microsoft's own reports of 2026",'openai_2026':"OpenAI's own reports of 2026"}
SR=[(SID[n],WH[n]+', lda.gov',adr(n),D[n]['cut_from']['read_utc'][:10],D[n]['cut_from']['sha256'],f'data/{n}.json','cut to the fields used here, the sum is that of the whole answer') for n in REG]
SR+=[(f'S{i}','Search on govinfo.gov: '+gov(n)[0],WSS,'2026-12-24',gov(n)[3],f'data/govinfo_{n}.json','whole answer') for i,n in enumerate(('long_name','short_name','core','control_S5061'),8)]
SR+=[('S12',"The government's record of each bill and resolution, BILLSTATUS, 119th Congress",BULK,'2026-12-08 and 2026-12-24',sha(O/'data/bill_titles.tsv'),'data/bill_titles.tsv','titles and days taken out of the records, the sum is that of the table'),
('S13','Congressional Record of July 13, 2026, pages S3749 and S3750, Senate Amendment 6561','https://www.govinfo.gov/content/pkg/CREC-2026-07-13/html/CREC-2026-07-13-pt1-PgS3749-2.htm','2026-12-24',sha(O/'data/senate_amendment_6561.htm'),'data/senate_amendment_6561.htm','whole page, saved from govinfo.gov')]
SR+=[(s[0],s[1],s[2],r,s[3],'',k) for s,r,k in ((POL,'2026-12-24','only the quoted words'),(DRA,'2026-12-24','only the two titles'),(VIS,'2026-11-12','only the quoted words'))]
SR+=[('S17','Texts of bills and resolutions published December 3 to 23, 2026','https://www.govinfo.gov/bulkdata/BILLS/119/2','2026-12-24',sha(O/'data/bill_texts_read.tsv'),'data/bill_texts_read.tsv','list of the files with the sum of each, the texts are on govinfo.gov'),
('S18',"The printed form of Anthropic's report of October 20, 2026",OCT['filing_document_url'],'2026-12-24','aed1ed64fc012677ec815509b63b0a13734405e5130c70a7ea72815ba1ff1cbe','','the print is not in this folder, its words are in S1')]
T['../sources']=('source_id what address day_read sha256 file_in_data what_was_kept',SR)
# ---- the pages
jl,oc=JUL['filing_document_url'],OCT['filing_document_url']; lk=lambda x:x['filing_document_url']
PIC='PICTURE_LINE_HERE'
README=f'''# Anthropic's last two lobbying reports name an "{LONG}" without a number, and we found no bill of that name in the 119th Congress and no other lobbying report of 2026 with it

{PIC}

A company that lobbies Congress files a report every three months and names the bills it worked on. Anthropic filed one on [{day(JUL['dt_posted'])}]({jl}), for April to June, and one on [{day(OCT['dt_posted'])}]({oc}), for July to September. The October report has {nO} bills with their numbers, one amendment with its number, and this one name with no number. The July report has the name in a shorter form, "{SHORT}".

| What was searched | How many papers | Up to | Found | The control that was found |
|---|---|---|---|---|
| **Lobbying reports of 2026**, the words "National Security Safeguards" in the description of the work, [lda.gov]({adr(REG[2])}) | every report of 2026 (the register gives no total) | December 24, 2026 | {len(uniq(REG[2]))} reports, both Anthropic's own. **Others: {len(reg[REG[2]][3])}** | the draft of Senators Thune and Klobuchar, on the reports of OpenAI and Secure AI Project |
| **Bills of the 119th Congress**, every title in the government's record, [govinfo.gov]({BULK}) | {nb} bills | bills brought in up to {day(last)} | **0** | S.5061, Secure A.I. Development Act of 2026 |
| **Resolutions of the 119th Congress**, every title, same record | {nr} | December 4, 2026 | **0** | same table |
| **New texts of bills and resolutions**, whole text, [govinfo.gov](https://www.govinfo.gov/bulkdata/BILLS/119/2) | {nt} texts | published December 3 to 23, 2026 | **0** | S.5953, Frontier Model Visibility Act |
| **Bills, Congressional Record, committee reports**, the government's own search on [govinfo.gov](https://www.govinfo.gov), {N[len(GZ)]} wordings | the search gives no total | December 24, 2026 | **0** | S.5061, found by its title |

It may be a draft that nobody has brought in yet. Lobbying on drafts is ordinary and legal. The form does not say whose bill it is, what is in it, or whether Anthropic is for it or against it.

- **The tables:** [the October report, bill by bill](tables/bills_on_the_form.tsv), [the July report](tables/bills_on_the_july_form.tsv), [the searches](tables/searches.tsv), [how others write it](tables/how_others_write_it.tsv), [every quotation](tables/quotations.tsv).
- **The papers:** the register's answers, the titles of all the bills and the searches are in [data](data).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What speaks against it, and what this page does not show:** [LIMITS.md](LIMITS.md).

## How companies write a bill that has no number

| Company | The exact words, report for July to September 2026 | What the form adds |
|---|---|---|
| **Amazon** | [the ENFORCE Act (draft bill - no numbers)]({lk(a3)}) | that it is a draft without a number |
| **Microsoft** | [American Data Privacy and Protection Act (no bill number)]({lk(MS[-1])}) | that it has no number |
| **OpenAI** | [{TK}]({lk(o3)}) | that it is a draft, and two senators |
| **OpenAI** | [{SF}]({lk(o3)}) | nothing |
| **Anthropic** | [{LONG}{prov}]({oc}) | nothing about a number or a draft |

OpenAI has one such bare name, too. We found no bill called "{SF}" among the titles either.

Amazon puts the number in when there is one. In April its report said "{W[6][5]}". In October it said "{W[7][5]}".

## The name on the two reports

- **[{day(JUL['dt_posted'])}]({jl}):** "{SHORT}{prov}". It stands beside {N[nJ]} bills with numbers. The yearly defense bill is there without its number, too.
- **[{day(OCT['dt_posted'])}]({oc}):** "{LONG}{prov}". It comes right after "{W[4][5]}", an amendment to the defense bill. That amendment is in the [Congressional Record of July 13, 2026](data/senate_amendment_6561.htm), offered by Senators Schiff and Banks. Its heading is "{SAH}", and the name is not in it.

Anthropic has filed its own reports for {N[len(OWN)]} quarters. The name is on the last two and on none before. No outside firm that lobbies for Anthropic has it on a report of 2026.

## Anthropic's own draft bill has other titles

On October 16, 2026 [Politico]({POL[2]}) reported: "{W[13][5]}". A spokesperson of Anthropic said: "{W[14][5]}". The draft was last edited on September 29, 2026. It gives two possible titles, "{W[15][5]}" and "{W[16][5]}". The name on the lobbying reports stands nowhere in its 37 pages.

## What Anthropic says about visibility

On [February 12, 2026]({VIS[2]}) Anthropic listed the policy priorities of Public First Action, a group it supports. The first one: "{W[17][5]}". That sentence is about AI companies and their models, not about lobbying forms. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

## What is not new here

Both reports have been public since the day they were filed. We found no page that names this bill, in web searches on December 24, 2026. X could not be searched that night.

## Check it

```sh
python3 -IB build/count.py --check
```

It reads the data again, looks for the name in every title and every report, and holds the tables and both pages against the count. The last line is `PASS`.

## Who read it

The papers were read and counted by Claude, an AI model made by Anthropic, the company this page is about. So please open the two reports yourself.
'''
LIMITS=f'''# What speaks against a big reading, and what this page does not show

- **It may be a draft that nobody has brought in yet.** Lobbying on drafts is ordinary and legal. Amazon, Microsoft and OpenAI name bills without numbers on their reports, too.
- **It may be a short name for a bill that has a number under another title.** Anthropic's own July report shows that this happens. It has "{W[2][5]}" without a number, and the House bill, H.R.8800, had been brought in on {day(ND[1])}. In October the report has "{W[3][5]}".
- **The form does not say more than the name.** It does not say whether Anthropic is for the bill or against it, whose bill it is, or what is in it. All it adds is "provisions related to Artificial Intelligence", and it says the same about most of the other bills.
- **We did not look up whether a rule asks a company to write "draft" or "no bill number".** Amazon and Microsoft do it. OpenAI did it for one draft and not for "{SF}".
- **The two reports do not have quite the same name.** July has "AI", October has "Artificial Intelligence". We take them for one bill. The form does not say so.
- **The register's search finds words.** A report with another spelling, a typing error or only a description of the same bill would be missed.
- **For most bills we read the titles and not the whole text.** The record has every title that a bill was given, also the titles of its parts. We read the whole text only of the {nt} texts published from December 3 to 23, 2026. For the older ones we relied on the government's own search, which also covers texts.
- **The record is from two days.** Most of it was saved on December 8, 2026 and goes to December 4. The records of the newest bills were saved on December 24. A title that an older bill got in between would be missed, unless its text was published again. The newest bills sometimes have a long description and no short title yet.
- **An amendment can carry a bill's text without its name.** We read the text of one amendment, Senate Amendment 6561, and not those of all the others.
- **A draft on somebody's desk is in no public search.** Not finding a name does not show that nobody can get the text. Offices in Congress may have it, and so may others.
- **X could not be searched, and we have not searched everywhere.** The search page of congress.gov did not open for us. Someone may have written about this bill.
- **The draft that Politico reported on is not in this folder.** We quote only its two titles. Both stand in square brackets there, so they were not final.
'''
qs='\n'.join(w[5] for w in W)+'\n'+'\n'.join([f'National Security Safeguards','AI','Artificial Intelligence','draft','no bill number'])
for n,t in (('README.md',README),('LIMITS.md',LIMITS)):
    for x in re.findall(r'"([^"\n]+)"',t): must(x in qs,f'{n}: a passage that is in no table: {x[:70]}')
OUTF={**{(f'tables/{n}.tsv' if '/' not in n else n[3:]+'.tsv'):'\t'.join(h.split())+'\n'+''.join('\t'.join(map(str,r))+'\n' for r in R) for n,(h,R) in T.items()},'README.md':README,'LIMITS.md':LIMITS}
for f,t in OUTF.items():
    if f.endswith('.tsv'): must(all(l.count('\t')==t.split('\n')[0].count('\t') for l in t.rstrip('\n').split('\n')),f+': cells')
if '--write' in sys.argv:
    if BAD: print(*BAD,sep='\n'); sys.exit(1)
    for f,t in OUTF.items(): (O/f).write_text(t)
    print('written',len(OUTF),'files'); sys.exit()
def differ(f,a,b):
    A,B=a.split('\n'),b.split('\n')
    for i in range(max(len(A),len(B))):
        x,y=(A+['(nothing)']*len(B))[i],(B+['(nothing)']*len(A))[i]
        if f=='README.md' and i==2 and re.fullmatch(r'!\[[^\]\n]{20,}\]\(CARD\.png\)',x): continue        # the card's line takes the place of the placeholder
        if x!=y:
            k=next((j for j in range(min(len(x),len(y))) if x[j]!=y[j]),0); BAD.append(f'{f} line {i+1}: "{x[max(0,k-20):k+50]}" and not "{y[max(0,k-20):k+50]}"')
for f,t in OUTF.items():
    g=(O/f).read_text() if (O/f).exists() else ''
    if f=='README.md': g=re.split(r'\n## Draw the cards? again\n',g)[0].rstrip('\n')+'\n'                  # the finished page has one more section at its end
    if g!=t: differ(f,g,t)
for t in (README,LIMITS):
    for m in re.findall(r'\]\(((?!https:)[^)]+)\)',t): must((O/m).exists(),'a link to nothing: '+m)
if (O/'SHA256SUMS').exists():                      # the finished folder has MANIFEST.sha256 in its place
    S=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); H={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    must(set(S)==H,'SHA256SUMS and the files: '+', '.join(sorted(set(S)^H)))
    for f in S.keys()&H: must(sha(O/f)==S[f],'SHA256SUMS: '+f)
for p in [*(O/f for f in OUTF),*DF]: must(p.exists() and not re.search('/(home|mnt|tmp)/',p.read_text(errors='replace')),'a path of a computer in '+p.name)
print('\n'.join('WRONG '+b[:300] for b in BAD) if BAD else f"{len(uniq(REG[1]))} reports with the name, others 0; {nb} bills, {nr} resolutions, {nt} texts, 0 with it; {nO} bills with a number in October, {nJ} in July; {len(OQ)} lines of four companies; {len(W)} quotations; {len(SR)} sources")
print('FAIL' if BAD else 'PASS'); sys.exit(bool(BAD))
