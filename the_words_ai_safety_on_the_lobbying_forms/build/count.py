"""Counts the words again from the reports in data/ and holds the tables and pages against the count.
python3 -IB build/count.py --check    compares, changes nothing, last line PASS or FAIL
python3 -IB build/count.py --write    writes tables, sources.tsv, README.md and LIMITS.md anew from data/"""
import hashlib,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; BAD=[]
def bad(t): BAD.append(t)
def must(c,t):
    if not c: bad(t)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MO='January February March April May June July August September October November December'.split()
def day(s): return f'{MO[int(s[5:7])-1]} {int(s[8:10])}, {s[:4]}'
N='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split()
CO='Google Amazon OpenAI Anthropic Microsoft Meta Nvidia'.split()
OWNER={'Google':'GOOGLE CLIENT SERVICES LLC','Amazon':'AMAZON.COM SERVICES LLC','OpenAI':'OPENAI OPCO, LLC','Anthropic':'ANTHROPIC','Microsoft':'MICROSOFT CORPORATION','Meta':'META PLATFORMS, INC. AND VARIOUS SUBSIDIARIES','Nvidia':'NVIDIA CORPORATION'}
FN=['registrant_anthropic_p1']+[f'client_anthropic_p{i}' for i in (1,2,3,4)]+[f'{c.lower()}_{y}' for c in CO if c!='Anthropic' for y in (2023,2024,2025,2026)]
D={f:json.loads((O/f'data/{f}.json').read_text()) for f in FN}; SID={f:f'S{i}' for i,f in enumerate(FN,1)}
LET=('S30','Anthropic, letter on California Senate Bill 1047 to Buffy Wicks, chair of the Appropriations Committee of the California Assembly, July 23, 2024','https://s3.documentcloud.org/documents/25003075/sia-sb-1047-anthropic.pdf','2026-12-10','51e63bc94b0112be991e95bb06fc68dad2abdfb25c78174aa4cd0e651fcccdae')
DEC=('S31','Decrypt, "Anthropic, OpenAI Dial Back Safety Language as AI Race Accelerates", February 26, 2026','https://decrypt.co/359179/anthropic-openai-dial-back-safety-language-ai-race','2026-12-24','981f7a8114e27c3f6487d5461cdb93df71186d590f5d35174fdaaf7c5866a56c')
TRA=('S32','Office of Representative Lori Trahan, statement of September 16, 2026','https://trahan.house.gov/news/documentsingle.aspx?DocumentID=3847','2026-12-08','7b5c5bf7f9d3229817a2a58c73d590f7f975d0e014df8b1338092890904f15f9')
THR=('S33','Thorn Run Partners, page on Hayden (Adrian) Jewett','https://thornrun.com/teams/hayden-jewett/','2026-12-24','38b40bd5a0e8eea97173ab805ab2495f6891f1e8f2fd279cc93a7f3ae27a8b01')
JEW=('S38','The register, report on gifts by Adrian Jewett, first half of 2024','https://lda.gov/filings/public/contribution/337ffc12-37bf-472a-83c7-507bbbfa9306/print/','2026-12-24','8795966aa44b1da147c7f4d237545c9aa31b207eab1b51bf3f0d156dad90bce6')
PRINTS=(('S34','The printed form of Anthropic\'s registration, March 19, 2024','https://lda.gov/filings/public/filing/28913e45-e929-40d7-882d-4bad45445577/print/','2026-12-24','45467b2cb51a818c85ae6d179386df568bf9ed204556434c762cf953279e4143'),
('S35','The printed form of Anthropic\'s report for the fourth quarter of 2024','https://lda.gov/filings/public/filing/1c17fdd1-10f1-465f-8368-06fa84557e1d/print/','2026-12-24','8d9b9ad060a20570c19d2946866e4e8c32a49de6d3a42b44ad19181c61c43012'),
('S36','The printed form of Anthropic\'s report for the fourth quarter of 2025','https://lda.gov/filings/public/filing/f1f12efe-e53f-4396-886b-2fb674e4e22e/print/','2026-12-24','c8dc1023f4cbf3fa2de7563e2fc5c3afe1ca3431cb2d9e3e953031eeb9994cbd'),
('S37','The printed form of Anthropic\'s report for the third quarter of 2026','https://lda.gov/filings/public/filing/d0b9f104-2212-4fcc-8304-5c978c366768/print/','2026-12-24','aed1ed64fc012677ec815509b63b0a13734405e5130c70a7ea72815ba1ff1cbe'))
# ---- the reports: one a quarter, an amendment takes the place of the first version
qn=lambda x:f"{x['filing_year']} Q{['first_quarter','second_quarter','third_quarter','fourth_quarter'].index(x['filing_period'])+1}"
isq=lambda x:re.match(r'(1st|2nd|3rd|4th) Quarter - (Report|Amendment)$',x['filing_type_display'])
full=lambda q:['First','Second','Third','Fourth'][int(q[-1])-1]+' quarter of '+q[:4]
AIS=re.compile(r'\b(?:AI|artificial intelligence) safety\b',re.I); NS=re.compile(r'national[- ]security',re.I); EC=re.compile(r'export control',re.I)
def pages(x): return list(dict.fromkeys(a['description'] or '' for a in x['lobbying_activities']))
def text(x): return '\n'.join(pages(x))
words=lambda t:len(t.split())
PHRASE={'Google':['Generative AI safety and privacy issues'],'Amazon':['Issues related to artificial intelligence safety and research and development'],'OpenAI':['Federal AI safety and oversight frameworks'],'Anthropic':['Artificial Intelligence Safety and Governance'],'Microsoft':['Authorization and Funding for the US AI Safety Institute','Funding for the US AI Safety Institute'],'Meta':[],'Nvidia':[]}
def phrase(c,x):
    t=text(x); p=next((p for p in PHRASE[c] if p in t),''); left=t.replace(p,'') if p else t
    must(not AIS.search(left),f'{c} {qn(x)}: the words stand outside the phrase'); must(bool(p)==bool(AIS.search(t)),f'{c} {qn(x)}: phrase'); return p
seen={}; ADR={}
for f in FN:
    d=D[f]
    if not f.startswith('client_'): must(d['count']==len(d['results']),f+': not all reports')
    for x in d['results']:
        v=json.dumps(x,sort_keys=True); must(seen.setdefault(x['filing_uuid'],v)==v,'two files differ on '+x['filing_uuid']); ADR[x['filing_uuid']]=f
        must(x['filing_document_url']==f"https://lda.gov/filings/public/filing/{x['filing_uuid']}/print/",'address of '+x['filing_uuid'])
must(hashlib.sha256(json.dumps({f:D[f] for f in sorted(FN)},sort_keys=True).encode()).hexdigest()=='9b308cc8d48387f9f7f03bfc74d4a722282fa4696f47e1d743ee2dd15ea4b0e6','the reports in data/ are not the ones that were counted')
OWN={}; am=[]
for c in CO:
    Z=[x for f in FN if f.startswith('registrant_' if c=='Anthropic' else c.lower()+'_') for x in D[f]['results']]; k={}
    for x in Z: must(x['registrant']==x['client']==OWNER[c],c+': whose report')
    for x in sorted(filter(isq,Z),key=lambda x:x['dt_posted']):
        q=qn(x)
        if q in k: must(bool(AIS.search(text(k[q])))==bool(AIS.search(text(x))),f'{c} {q}: the first version and the amendment differ in the words')
        if 'Amendment' in x['filing_type_display']: am.append((c,q))
        k[q]=x
    OWN[c]=dict(sorted(k.items()))
yn=lambda b:'yes' if b else 'no'
T={}
T['own_reports']=('company quarter filed has_the_words exact_words national_security export_controls address',[(c,q,x['dt_posted'][:10],yn(phrase(c,x)),phrase(c,x),yn(NS.search(text(x))),yn(EC.search(text(x))),x['filing_document_url']) for c in CO for q,x in OWN[c].items()])
HAS={c:[q for q,x in OWN[c].items() if phrase(c,x)] for c in CO}; Q26=['2026 Q1','2026 Q2','2026 Q3']; QS=[f'{y} Q{i}' for y in range(2023,2027) for i in (1,2,3,4)][:15]
must({c:len(OWN[c]) for c in CO}==dict(Google=15,Amazon=15,OpenAI=12,Anthropic=11,Microsoft=15,Meta=15,Nvidia=7),'the number of reports')
for c in CO: must(list(OWN[c])==QS[-len(OWN[c]):],c+': a quarter is missing')
must(HAS['Google']==QS[1:] and HAS['Amazon']==QS[5:] and HAS['OpenAI']==['2026 Q3'] and HAS['Anthropic']==QS[4:8]+QS[9:12] and HAS['Microsoft']==QS[3:10] and not HAS['Meta'] and not HAS['Nvidia'],'which quarters have the words')
# ---- Anthropic's own form
AN=OWN['Anthropic']
PASS={'safety':['Artificial Intelligence Safety and Governance','provisions related to Kids Online Safety Package','provisions related to Artificial Intelligence and Kids Online Safety Package','S.1748 - Kids Online Safety Act'],
'national_security':['Artificial Intelligence Reliability, Infrastructure and National Security','Artificial Intelligence Reliability, Infrastructure, and National Security','Artificial Intelligence, Reliability, Cybersecurity, Infrastructure and National Security','Artificial Intelligence, Reliability, Cybersecurity, Infrastructure, and National Security','Matters related to Artificial Intelligence and National Security','provisions related to Artificial Intelligence national security and DOW acceptable use policy','provisions related to Artificial Intelligence, national security, export controls, Defense Production Act reauthorization','Artificial Intelligence National Security Safeguards Act','AI National Security Safeguards Act'],
'export_controls':['Artificial Intelligence Diffusion Rule and Export Controls','Artificial Intelligence, Export Controls','Matters related to Export Controls and Distillation','matters related to export controls and model distillation','matters related to export controls and distillation','provisions related to export controls and distillation','provisions related to Artificial Intelligence, national security, export controls, Defense Production Act reauthorization','matters related to export controls','provisions related to export controls'],
'safeguards':['Artificial Intelligence National Security Safeguards Act','AI National Security Safeguards Act','Matters related to Artificial Intelligence Safeguards and Security'],
'reliability':['H.R.9497 - AI Advancement and Reliability Act','Artificial Intelligence Reliability, Infrastructure and National Security','Artificial Intelligence Reliability, Infrastructure, and National Security','Artificial Intelligence, Reliability, Cybersecurity, Infrastructure and National Security','Artificial Intelligence, Reliability, Cybersecurity, Infrastructure, and National Security']}
def passages(x,k):
    t=text(x); r=[]
    for p in sorted(PASS[k],key=len,reverse=True):
        if p in t: r.append(p); t=t.replace(p,'~')
    must(not re.search(k.replace('_','.').rstrip('s'),t,re.I),f'{qn(x)}: {k} stands outside the passages'); return r
KS=list(PASS); PA={q:{k:passages(x,k) for k in KS} for q,x in AN.items()}
al=lambda x:sum(words(p) for p in pages(x)); lo=lambda x:max(words(p) for p in pages(x))
T['anthropics_own_form']=('quarter filed words_on_all_different_pages words_on_the_longest_page '+' '.join(KS)+' address',[(q,x['dt_posted'][:10],al(x),lo(x),*(' | '.join(PA[q][k]) for k in KS),x['filing_document_url']) for q,x in AN.items()])
has=lambda k:[q for q in AN if PA[q][k]]
must({x['client_general_description'] for x in D['registrant_anthropic_p1']['results']}=={'Anthropic is an AI safety and research company that builds frontier AI systems.'},'the description of the company')
must(has('national_security')==has('export_controls')==QS[8:],'national security and export controls'); must(has('reliability')==QS[6:] and has('safeguards')==['2026 Q2','2026 Q3'],'reliability and safeguards')
must(all('Kids Online Safety' in p for q in Q26 for p in PA[q]['safety']) and all(PA[q]['safety'] for q in Q26),'safety in 2026')
NIST=[q for q,x in AN.items() if any('National Institute of Standards and Technology' in p and AIS.search(p) for p in pages(x))]; must(NIST==['2024 Q1','2024 Q2','2025 Q2','2025 Q3','2025 Q4'],'the Institute')
a4,a3=AN['2025 Q4'],AN['2026 Q3']; must((lo(a4),lo(a3),al(a4),al(a3))==(75,307,75,577),'the length')
must(['DOW Procurement' in text(AN[q]) for q in Q26]==[True,True,False] and 'Artificial Intelligence Procurement' in text(a3),'procurement'); must('Matters related to Artificial Intelligence Oversight' in text(AN['2026 Q2']),'oversight')
# ---- the bills of the last report
B={}
for p in pages(a3):
    for m in re.finditer(r'(?<!\S)(H\.R\.|S\.)(\d+) - (.+?); (provisions related to .+?)(?= (?:H\.R\.|S\.)(?:\d|Amdt)| Artificial Intelligence National Security Safeguards Act| Matters related|$)',p):
        k=(m[1],int(m[2])); must(B.setdefault(k,(m[3],m[4]))==(m[3],m[4]),f'bill {k} is written in two ways')
    must({(m[1],int(m[2])) for m in re.finditer(r'(H\.R\.|(?<![\w.])S\.)\s?(\d+)\b',p)}<=set(B),'a bill number that was not read')
T['bills_2026_q3']=('bill name_on_the_form what_the_form_says address',[(f'{a}{b}',n,w,a3['filing_document_url']) for (a,b),(n,w) in sorted(B.items())])
names={'MATCH Act' if '(MATCH)' in n else n for n,_ in B.values()}; must(len(B)==18 and len(names)==15,f'{len(B)} bills, {len(names)} names')
must({n for n,_ in B.values()}>={'Chip Security Act','AI OVERWATCH Act','MATCH Act','FRONTIER Act'} and B[('H.R.',9925)][0]=='FRONTIER Act','the bills by name')
# ---- the nine firms
FI={'AQUIA':'Aquia Group','TOWER':'Tower 19','CONTI':'Continental Strategy','FIERC':'Fierce Government Relations','THORN':'Thorn Run Partners','KOUNT':'Kountoupes Denham Carr & Reid','AVENU':'Avenue Solutions','NAVIG':'Navigators Global','BALLA':'Ballard Partners'}
CL=[x for i in (1,2,3,4) for x in D[f'client_anthropic_p{i}']['results']]; must(len(CL)==D['client_anthropic_p1']['count']==80,'all 80 papers')
OUT=[x for x in CL if x['registrant']!='ANTHROPIC']; firm=lambda x:FI[x['registrant'][:5]]
who=lambda x:list(dict.fromkeys(f"{y['first_name']} {y['last_name']}".strip() for a in x['lobbying_activities'] for y in a['lobbyists']))
FQ={f:[x for x in OUT if firm(x)==f and isq(x)] for f in FI.values()}; safe=lambda x:bool(re.search('safety',text(x),re.I)); began={f:Z[0]['client_effective_date'] for f,Z in FQ.items()}
T['nine_firms']=('firm quarter work_began has_the_word_safety exact_words lobbyists address',[(f,qn(x),x['client_effective_date'],yn(safe(x)),' | '.join(pages(x)),'; '.join(who(x)),x['filing_document_url']) for f in FI.values() for x in FQ[f]])
for f,Z in FQ.items(): must(len({qn(x) for x in Z})==len(Z),f+': a quarter twice')
for f in FQ: must(len({x['client_effective_date'] for x in OUT if firm(x)==f})==1,f+': two first days')
must(sum(bool(AIS.search(p)) for p in pages(OWN['OpenAI']['2026 Q3']))==2,'the two descriptions of OpenAI')
THREE=['Thorn Run Partners','Kountoupes Denham Carr & Reid','Avenue Solutions']; SIX=[f for f in FI.values() if f not in THREE]
r3=[x for f in THREE for x in FQ[f]]; r6=[x for f in SIX for x in FQ[f]]; r26=[x for x in r6 if qn(x) in Q26]; s6=[(firm(x),qn(x)) for x in r6 if safe(x)]
must([len(FQ[f]) for f in THREE]==[4,4,3] and all(map(safe,r3)) and len(r6)==46 and len(r26)==18 and s6==[('Fierce Government Relations','2025 Q4'),('Fierce Government Relations','2026 Q1'),('Fierce Government Relations','2026 Q3'),('Navigators Global','2026 Q3')],'the count of the firms')
must([began[f] for f in THREE]==['2025-12-01','2025-12-17','2026-01-01'],'the first days'); ct=FQ['Continental Strategy']; must(len(ct)==6 and all(pages(x)==['AI development and national security'] for x in ct) and all(any(y['last_name']=='MARTINEZ' and y['covered_position']=='Former Chief of Staff to Marco Rubio' for a in x['lobbying_activities'] for y in a['lobbyists']) for x in ct),'Continental')
must(all('Issues relating to safety, development and use of artificial intelligence.' in text(x) and 'Artificial intelligence (AI) safety and wellbeing initiatives.' in text(x) for x in FQ['Avenue Solutions']) and all('Artificial intelligence (AI) safety initiatives.' in text(x) for x in FQ['Thorn Run Partners']) and ['economic impact' in text(x) for x in FQ['Kountoupes Denham Carr & Reid']]==[False,False,True,True],'the words of the three firms')
FP=[]
for f in THREE:
    d={}
    for x in [x for x in OUT if firm(x)==f]:
        for a in x['lobbying_activities']:
            for y in a['lobbyists']:
                e=d.setdefault(f"{y['first_name']} {y['last_name']}",{'q':[],'p':{}})
                if isq(x) and qn(x) not in e['q']: e['q'].append(qn(x))
                if y['covered_position']: e['p'].setdefault(y['covered_position'],x)
    for n,e in sorted(d.items(),key=lambda z:z[0].split()[-1]):
        for p,x in (e['p'] or {'':None}).items(): FP.append((f,n,'; '.join(e['q']) or 'registration only',p or 'nothing printed',f"{x['filing_type_display']} filed {x['dt_posted'][:10]}" if x else '',x['filing_document_url'] if x else ''))
T['former_posts']=('firm lobbyist quarterly_reports_for_anthropic former_government_posts_as_printed printed_on address',FP)
post={r[1]:r[3] for r in FP}
for n,w in (('STUART CHAPMAN','Representative Carolyn McCarthy; Chief of Staff, Representative Zack Space; Press Secretary, Senator Jay Rockefeller; Press Secretary, Representative Barbara Lee'),('LESLIE ZELENKO','Cong. Mark Pocan, D-WI; Staff Assistant-Cong. Tammy Baldwin, D-WI'),('MJ KENNY','Office of the Senate Democratic Whip'),('AMY TEJRAL','Legislative Director, Sen. Ben Nelson'),('DAVID PELUSO','Chief of Staff - Rep. Cathy McMorris Rodgers, R-WA')): must(w in post.get(n,''),'the posts of '+n)
# ---- quotations: id, report or letter, who, where, words
def rep(f,q): return next(x for x in FQ[f] if qn(x)==q)
reg=lambda f:next(x for x in OUT if firm(x)==f and x['filing_type_display']=='Registration'); KD='Kountoupes Denham Carr & Reid'; FG='Fierce Government Relations'; WK='description of the work'; an0=next(x for x in CL if x['registrant']=='ANTHROPIC')
must(sum(bool(re.search('safety',reg(f)['client_general_description'] or '',re.I)) for f in FQ)==6,'six firms describe Anthropic with safety'); must(len(FQ)==9,'nine firms')
QT=[(OWN['Google']['2023 Q2'],'Google',WK,PHRASE['Google'][0]),(OWN['Amazon']['2024 Q2'],'Amazon',WK,PHRASE['Amazon'][0]),(OWN['OpenAI']['2026 Q3'],'OpenAI',WK,'Federal AI safety and oversight frameworks, including the Thune-Klobuchar Artificial Intelligence Research, Innovation, and Accountability Act discussion draft'),
(AN['2025 Q4'],'Anthropic',WK,'Artificial Intelligence Safety and Governance'),(OWN['Microsoft']['2023 Q4'],'Microsoft',WK,'Funding for the US AI Safety Institute'),(AN['2025 Q1'],'Anthropic',WK,'Artificial Intelligence Diffusion Rule and Export Controls Artificial Intelligence Reliability, Infrastructure and National Security'),
(AN['2026 Q2'],'Anthropic',WK,'Matters related to Artificial Intelligence Procurement, DOW Procurement, Supply Chain Risk and Acceptable Use Policy Matters related to Artificial Intelligence Oversight'),(a3,'Anthropic',WK,'Matters related to Artificial Intelligence Procurement Matters related to Artificial Intelligence Safeguards and Security'),(a3,'Anthropic',WK,'S.1748 - Kids Online Safety Act'),(AN['2026 Q1'],'Anthropic',WK,'Kids Online Safety Package'),
(a3,'Anthropic','heading of the register','Consumer Issues/Safety/Products'),(a3,'Anthropic',WK,'H.R.9925 - FRONTIER Act; provisions related to Artificial Intelligence'),(rep(FG,'2026 Q1'),FG,WK,'Artificial Intelligence Safety and Governance; Department of War Artificial Intelligence Acceptable Use Policy'),(rep(FG,'2026 Q3'),FG,WK,'Thune/Klobuchar Draft AI Safety Legislation'),
(rep('Navigators Global','2026 Q3'),'Navigators Global',WK,'issues related to AI safety, national security, development, and acceptable use'),(rep('Thorn Run Partners','2026 Q3'),'Thorn Run Partners',WK,'Artificial intelligence (AI) safety initiatives.'),(rep(KD,'2026 Q3'),KD,WK,'Issues relating to safety, development, economic impact, and use of artificial intelligence.'),(rep('Avenue Solutions','2026 Q3'),'Avenue Solutions',WK,'Issues relating to safety, development and use of artificial intelligence.'),(rep('Avenue Solutions','2026 Q3'),'Avenue Solutions',WK,'Artificial intelligence (AI) safety and wellbeing initiatives.'),
(ct[-1],'Continental Strategy',WK,'AI development and national security'),(ct[-1],'Continental Strategy','former posts of Alberto Martinez','Former Chief of Staff to Marco Rubio'),(reg('Aquia Group'),'Aquia Group',WK,'Issues related to AI research and safety.'),(reg('Tower 19'),'Tower 19',WK,'Issues related to AI research and safety.'),
(an0,'Anthropic','what the registration says about the company','Anthropic is an AI safety and research company that builds frontier AI systems.'),(LET,'Anthropic','first sentence','Anthropic is an AI safety and research company based in San Francisco, California.'),
(OWN['OpenAI']['2026 Q3'],'OpenAI',WK,'foreign AI capabilities and national-security risks'),(OWN['Google']['2026 Q3'],'Google',WK,'Foreign Intelligence Surveillance Act and national security orders'),(OWN['Amazon']['2025 Q3'],'Amazon',WK,'the Farm, Food, and National Security Act of 2024'),(OWN['Meta']['2024 Q4'],'Meta',WK,'S. 4207, Spectrum and National Security Act of 2024'),
(reg(KD),KD,'former posts of David Peluso','Chief of Staff - Rep. Cathy McMorris Rodgers, R-WA'),(reg(FG),FG,'former posts of Patrick Clifton','Special Asst. to the President for Operations, Executive Office of the President, President Donald J. Trump (17-19)'),(reg('Tower 19'),'Tower 19','former posts of Jed Bhuta','TN-8- Legislative Assistant'),
(DEC,'Decrypt','headline','Anthropic, OpenAI Dial Back Safety Language as AI Race Accelerates'),(TRA,'the office of Lori Trahan','statement','bipartisan legislation that would set the first federal safety rules for the most powerful AI systems'),(THR,'Thorn Run Partners','page on Jewett','in the offices of Small Business Chairman Roger Williams (R-TX) and former Congressman John Culberson (R-TX)'),(JEW,'the register','payee line of the report','Adrian (Hayden) Jewett')]
W=[]
for i,(x,w,p,t) in enumerate(QT,1):
    if isinstance(x,tuple): W.append((f'Q{i}',x[0],{'S30':'2024-07-23','S31':'2026-02-26','S32':'2026-09-16','S33':'undated','S38':'2024-07-25'}[x[0]],w,p,t,x[2],x[4])); continue
    ok=t in text(x) if p==WK else any(t==a['general_issue_code_display'] for a in x['lobbying_activities']) if p.startswith('heading') else t==x['client_general_description'] if p.startswith('what') else any(t in (y['covered_position'] or '') and f"{y['first_name']} {y['last_name']}".title()==p[16:] for a in x['lobbying_activities'] for y in a['lobbyists'])
    must(ok,f'Q{i} is not in its report: {t[:60]}'); f=ADR[x['filing_uuid']]; W.append((f'Q{i}',SID[f],x['dt_posted'][:10],w,p,t,x['filing_document_url'],D[f]['cut_from']['sha256']))
T['quotations']=('id source_id day who where words address sha256_of_the_saved_original',W)
G={c:OWN[c]['2026 Q3']['filing_document_url'] for c in CO}
# ---- sources
SR=[]
for f in FN:
    c=D[f]['cut_from']; must(re.fullmatch('[0-9a-f]{64}',c['sha256']) and c['address'].startswith('https://lda.gov/api/v1/filings/?') and c['read_utc'][:10]=='2026-12-24','source '+f)
    a,y=f.rsplit('_',1); what={'registrant':"All of Anthropic's own reports",'client':f'All reports of every firm for Anthropic, part {y[1:]} of 4'}.get(a.split('_')[0],f"{ {k.lower():k for k in CO}.get(a)}'s own reports, {y}")
    SR.append((SID[f],what+', public register of lobbying reports, lda.gov',c['address'],'2026-12-24',c['sha256'],c['bytes'],f'data/{f}.json',sha(O/f'data/{f}.json'),'addresses and telephone numbers, money, government offices contacted, who filed'+('' if 'anthropic' in f else ', lobbyists')))
SR.append((*LET,144075,'','','the letter is not in this folder, only its first sentence'))
for z,b in ((DEC,532179),(TRA,32592),(THR,'')): SR.append((*z,b,'','','the page is not in this folder, only the words quoted'))
for z in PRINTS: SR.append((*z,'','','','the print is not in this folder, its words are in the answers of the register'))
SR.append((*JEW,2791,'','','the report is not in this folder, only the name'))
WANT='![A box for every quarter from 2024 to September 2026 for the lobbying reports of Google, Amazon, OpenAI and Anthropic, filled where the report has the words "AI safety" and open where it doesn\'t, over a line of Anthropic\'s report for October to December 2025](CARD.png)'
WANT2='![Two rows of boxes for Anthropic\'s own quarterly reports from 2024 to September 2026, one for "AI safety" and one for "National security", over a line of the report for October to December 2024 and a line of the report for July to September 2026](CARD_CLAIM.png)'
SRC='\t'.join('source_id what address day_read sha256_of_the_saved_original bytes_of_the_saved_original file_in_data sha256_of_the_file_in_data what_was_cut'.split())+'\n'+''.join('\t'.join(map(str,r))+'\n' for r in SR)
# ---- the pages
sq=lambda q:q[5:]+' '+q[:4]
def row(c):
    h=HAS[c]; o=OWN[c]; p=' / '.join(dict.fromkeys(phrase(c,o[q]) for q in h)) or 'not there'
    return f"| **{c}** | {p} | {sq(h[0]) if h else '-'} | {sq(h[-1]) if h else '-'} | {len(h)} of {len(o)} | {sum(q in h for q in Q26)} of 3 | [report]({G[c]}) |"
def orow(q):
    x=AN[q]; return f"| {sq(q)} | {day(x['dt_posted'])} | {yn(phrase('Anthropic',x))} | {yn(PA[q]['national_security'])} | {yn(PA[q]['export_controls'])} | {al(x)} | [report]({x['filing_document_url']}) |"
def frow(f):
    Z=[x for x in FQ[f] if qn(x) in Q26]; w={'Thorn Run Partners':QT[15][3],KD:QT[16][3],'Avenue Solutions':QT[17][3]+' '+QT[18][3],FG:QT[3][3]+' (Q1); '+QT[13][3]+' (Q3)','Navigators Global':QT[14][3]+' (Q3)'}.get(f,'-')
    return f"| {f} | {day(began[f])} | {len(FQ[f])} | {sum(map(safe,Z))} of {len(Z)} | {w} |"
nl='\n'; cnt=lambda c,i:sum(r[i]=='yes' for r in T['own_reports'][1] if r[0]==c); L3=[r for r in FP if r[1] in ('STUART CHAPMAN','LESLIE ZELENKO','MJ KENNY','AMY TEJRAL')]; must(len(L3)==4,'the four'); must(cnt('Meta',5)==3 and cnt('Google',5)==15,'national security of the others')
README=f'''# Anthropic's own lobbying reports had the words "Artificial Intelligence Safety" on {N[len(HAS['Anthropic'])]} of eight for 2024 and 2025 and on none of three in 2026, while Google and Amazon have such words on every report of 2026 and OpenAI wrote them for the first time in the third quarter of 2026

{WANT}

A company that lobbies Washington files a report every three months and describes the work on it. We read the own reports of seven companies from 2023 to the third quarter of 2026, {sum(map(len,OWN.values()))} in all. Anthropic filed its first one on {day(AN['2024 Q1']['dt_posted'])} and the latest on {day(a3['dt_posted'])}. The last report of Anthropic with the words is the one for the fourth quarter of 2025, filed on {day(a4['dt_posted'])}.

**The rule:** a report counts if the words "AI safety" or "artificial intelligence safety" stand side by side in the description of the work on the company's own quarterly report, where the company is the registrant and the client. An amendment takes the place of the first version. The register's own headings, like "Consumer Issues/Safety/Products", and the "Kids Online Safety" bills do not count.

| Company | The exact words | First quarter with them | Last quarter with them | Reports with them | In 2026 | Third quarter of 2026 |
|---|---|---|---|---|---|---|
{nl.join(map(row,CO))}

Q1 to Q4 are the quarters of a year. Microsoft's words are the name of a government body. Nvidia's own reports begin in 2025, OpenAI's at the end of 2023.

- **The tables:** [every own report of the seven companies](tables/own_reports.tsv), [Anthropic's own form, passage by passage](tables/anthropics_own_form.tsv), [the nine outside firms](tables/nine_firms.tsv), [former government posts at three firms](tables/former_posts.tsv), [the 18 bills](tables/bills_2026_q3.tsv), [every quotation](tables/quotations.tsv).
- **The papers:** the answers of the public register, cut to the fields used here, in [data](data). Each report has its address on lda.gov. You can open the form itself there.
- **The sources:** [sources.tsv](sources.tsv), with addresses, SHA-256 and what was cut.
- **What it does not show:** [LIMITS.md](LIMITS.md). First of all: a form gives the subject and no reason.

## Google, Amazon and OpenAI

- **Google** has "{QT[0][3]}" on {len(HAS['Google'])} reports in a row, since [the second quarter of 2023]({QT[0][0]['filing_document_url']}), filed on {day(QT[0][0]['dt_posted'])}.
- **Amazon** spells it out: "{QT[1][3]}". It stands on {N[len(HAS['Amazon'])]} reports in a row, since [the second quarter of 2024]({QT[1][0]['filing_document_url']}).
- **OpenAI** has the words on [the report of {day(QT[2][0]['dt_posted'])}]({QT[2][0]['filing_document_url']}): "{QT[2][3]}". They are on none of the {N[len(OWN['OpenAI'])-1]} reports before.

## Anthropic's own form, quarter by quarter

{WANT2}

| Quarter | Filed | "Artificial Intelligence Safety" | "National Security" | "Export Controls" | Words on all different pages | The form |
|---|---|---|---|---|---|---|
{nl.join(map(orow,AN))}

The report of April 21, 2025 is about January to March 2025, and Joe Biden was president for the first 20 days of it.

- **2024, four reports:** the phrase "{QT[3][3]}" is on all four. "National Security" and "Export Controls" are on none. 2024 was Joe Biden's last full year as president. The fourth report was filed on {day(AN['2024 Q4']['dt_posted'])}.
- **2025, first quarter:** the other way round. "National Security" and "Export Controls" are there, the safety phrase is not.
- **2025, second to fourth quarter:** all three are there.
- **2026, three reports:** "National Security" and "Export Controls" are there, "AI safety" is not. The word "safety" stands only in the names of bills for children, "{QT[9][3]}" and "Kids Online Safety Act".

These are the dates. No paper here gives a reason.

## What the form has now

- **It is about four times as long.** The longest page had {lo(a4)} words in the fourth quarter of 2025 and has {lo(a3)} in the third quarter of 2026. All different pages together went from {al(a4)} words to {al(a3)}.
- **{len(B)} bills stand on it by number,** [listed here](tables/bills_2026_q3.tsv). The Chip Security Act, the AI OVERWATCH Act and the MATCH Act are among them, and so is the FRONTIER Act, H.R.9925. Three bills stand there twice, with a House number and a Senate number. The office of Representative Lori Trahan, who introduced it with Representative Jay Obernolte, calls the FRONTIER Act "{QT[33][3]}" ([September 16, 2026]({TRA[2]})).
- **"DOW Procurement"** is on the reports for the first and [the second quarter of 2026]({AN['2026 Q2']['filing_document_url']}). DOW is the Department of War. [Fierce Government Relations]({rep(FG,'2026 Q1')['filing_document_url']}), one of Anthropic's outside firms, writes it out: "Department of War Artificial Intelligence Acceptable Use Policy". The report for the third quarter has "Artificial Intelligence Procurement" and no DOW.
- **"Artificial Intelligence Safeguards and Security"** is new on [the report of {day(a3['dt_posted'])}]({a3['filing_document_url']}).

## The nine outside firms

Anthropic also pays outside firms, and each files its own reports. Here the single word "safety" is counted.

| Firm | Work began | Reports for Anthropic | "Safety" in 2026 | The words about safety in 2026 |
|---|---|---|---|---|
{nl.join(map(frow,THREE+SIX))}

Avenue Solutions has its two phrases on all three reports. Kountoupes Denham Carr & Reid added "economic impact" in the second quarter of 2026.

**Three firms began last winter:** Thorn Run Partners on {day(began[THREE[0]])}, Kountoupes Denham Carr & Reid on {day(began[THREE[1]])} and Avenue Solutions on {day(began[THREE[2]])}. The word is on all {len(r3)} reports that the three have filed for Anthropic. All three put people on the work who had worked for Democrats in Congress. This is what their forms print:

{nl.join(f'- **{r[1].title().replace("Mj","MJ")}**, {r[0]}: {r[3]} ([form]({r[5]}))' for r in L3)}

**The six other firms** have the word on {N[sum(map(safe,r26))]} of {len(r26)} reports in 2026. One of the six is Continental Strategy. Its form lists Alberto Martinez, "{QT[20][3]}". The work is "{QT[19][3]}" on all {N[len(ct)]} quarterly reports, the last one [filed on {day(ct[-1]['dt_posted'])}]({ct[-1]['filing_document_url']}).

## "an AI safety and research company"

That is what Anthropic wrote about itself on its [registration as a lobbying company]({PRINTS[0][2]}) of {day(an0['dt_posted'])}, line 6: "{QT[23][3]}" It wrote the same in a [letter to Buffy Wicks, July 23, 2024]({LET[2]}), about California Senate Bill 1047: "{QT[24][3]}" The line on the registration is about the company, not about the work, so it does not count here. The printed form of a quarterly report has no such line.

## What is not new

Decrypt wrote on [February 26, 2026]({DEC[2]}): "{QT[32][3]}". That story is about the companies' safety policies and not about lobbying forms. We found nobody who had counted the words on the forms, in three web searches on December 24, 2026. X could not be searched that night.

## Check it

```sh
python3 -IB build/count.py --check
```

It reads the reports in data again, counts the words and holds every table and both pages against the count. The last line is `PASS`.

## Who read it

The reports were read and counted by Claude, an AI model made by Anthropic, the company this page is about. So please open the forms yourself. Each has its address in the tables.
'''
LIMITS=f'''# What speaks against a big reading, and what this page does not show

- **A form gives the subject and no reason.** Nobody has to write down what was said in a meeting. The papers do not say why the words are no longer there, who wrote the description, or whether anybody at Anthropic talks less about safety with Congress.
- **The subject is not gone. Two words are.** Anthropic's report for the third quarter of 2026 has "Artificial Intelligence Safeguards and Security". The one for the second quarter has "Artificial Intelligence Oversight". "Reliability" is on every report since the third quarter of 2024, at first in the name of a bill. The FRONTIER Act stands on the latest report by its number, H.R.9925. The form gives no more than its name and "provisions related to Artificial Intelligence".
- **The register still has the two words in the description of the company.** The registration of {day(an0['dt_posted'])} says: "{QT[23][3]}" The register's data show that line with all of Anthropic's own reports, those of 2026 too, and {N[6]} of its nine outside firms describe Anthropic with such words on their registrations. The [printed form of the latest report]({PRINTS[3][2]}) does not have it: "safety" stands there three times, each time in "Kids Online Safety". This page counts the description of the work, not the description of the company.
- **The words were missing once before,** in the first quarter of 2025, and came back in the next report. They may come back again.
- **They stood in one list with a government body.** On {N[len(NIST)]} of the seven reports, the phrase is in the same list as the National Institute of Standards and Technology. It may have been about that institute's work.
- **Google's and Amazon's phrases may be stock lines,** carried from quarter to quarter. A line on a form does not measure how much a company does for safety, or how much it talks about it.
- **Microsoft had only the name of a government body,** the US AI Safety Institute, on {N[len(HAS['Microsoft'])]} reports. It stands in the table because the two words are side by side in it. Microsoft, Meta and Nvidia do not have the words in 2026 either.
- **Anthropic is not alone with national security.** OpenAI has "{QT[25][3]}" on its report for the third quarter of 2026. Google's "national security orders" are about surveillance. On Amazon's and Meta's reports the two words are in the names of bills. The table marks all of these with a yes.
- **Anthropic is not alone with export controls.** They are on all {cnt('Amazon',6)} of Amazon's reports, on all {N[cnt('Nvidia',6)]} of Nvidia's and on {N[cnt('Meta',6)]} of Meta's {len(OWN['Meta'])}.
- **A firm with people from the Republican side wrote the words, too.** Fierce Government Relations had "Artificial Intelligence Safety and Governance" for Anthropic until the first quarter of 2026, and "{QT[13][3]}" in the third. Its form lists Patrick Clifton: "{QT[30][3]}".
- **The word was there from the start.** Aquia Group and Tower 19 registered for Anthropic in March 2023, both with "{QT[21][3]}" Their quarterly reports do not have the word.
- **The three firms have people from the Republican side, too.** Kountoupes Denham Carr & Reid lists David Peluso: "{QT[29][3]}". Thorn Run Partners has two people on its reports of 2026. One is Stuart Chapman. The other is Adrian Jewett, "{QT[35][3]}" on a [report in the register]({JEW[2]}), and the firm's page on Hayden Jewett says Jewett worked "{QT[34][3]}" ([page]({THR[2]})). For some people on the three firms' forms, no former post is printed. And among the six others, Tower 19's form prints a former post in the office of a member of the House from Tennessee, "{QT[31][3]}", without a name or a party.
- **Kountoupes Denham Carr & Reid uses its sentence for another client, too,** Americans for Responsible Innovation. [The page on the same three lobbyists](../the_same_three_lobbyists) shows it. So the sentence may be the firm's and not Anthropic's.
- **The firms are counted by the single word "safety",** the companies by the two words side by side. The two counts cannot be compared.
- **The forms print names of former bosses and offices, and often no party.** That Carolyn McCarthy, Zack Space, Jay Rockefeller, Barbara Lee and Ben Nelson were Democrats is general knowledge and not on the form.
- **The {len(B)} bills are {len(names)} by name.** The National Defense Authorization Act, the MATCH Act and the Ratepayer Protection Act stand there with two numbers each. An amendment to the Defense Act and a named act without a number are not counted.
- **A longer form is not more work.** Anthropic wrote more bills and more pages into it. Different pages repeat some of the same lines.
- **Only the federal register was read,** and only the own reports of seven companies and the reports for Anthropic. Reports of the outside firms of the other six are not here.
- **{N[len(am)].capitalize()} amendments** took the place of a first version or stand alone in the register. Where both versions are there, they agree on the words.
- **We have not searched everywhere** for others who have written about this. X could not be searched.
'''
qs='\n'.join(w[5] for w in W).lower()
for n,t in (('README.md',README),('LIMITS.md',LIMITS)):
    for x in re.findall(r'"([^"\n]+)"',t): must(x.lower() in qs,f'{n}: a passage that is in no table: {x[:70]}')
OUTF={**{f'tables/{n}.tsv':'\t'.join(h.split())+'\n'+''.join('\t'.join(map(str,r))+'\n' for r in R) for n,(h,R) in T.items()},'sources.tsv':SRC,'README.md':README,'LIMITS.md':LIMITS}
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
        if x!=y:
            k=next((j for j in range(min(len(x),len(y))) if x[j]!=y[j]),0); bad(f'{f} line {i+1}: "{x[max(0,k-20):k+50]}" and not "{y[max(0,k-20):k+50]}"')
for f,t in OUTF.items():
    g=(O/f).read_text() if (O/f).exists() else ''
    if f=='README.md':
        g=re.split(r'\n## Draw the cards? again\n',g)[0].rstrip('\n')+'\n'           # the finished page has one more section at its end
    if g!=t: differ(f,g,t)
for t in (README,LIMITS):
    for m in re.findall(r'\]\(((?!https:)[^)]+)\)',t): must(m in ('CARD.png','CARD_CLAIM.png','../the_same_three_lobbyists') or (O/m).exists(),'a link to nothing: '+m)
if (O/'SHA256SUMS').exists():                      # the finished folder has MANIFEST.sha256 in its place
    S=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); H={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    must(set(S)==H,'SHA256SUMS and the files: '+', '.join(sorted(set(S)^H)))
    for f in S.keys()&H: must(sha(O/f)==S[f],'SHA256SUMS: '+f)
for f in [*OUTF,*(f'data/{f}.json' for f in FN)]: must((O/f).exists() and not re.search('/(home|mnt|tmp)/',(O/f).read_text()),'a path of a computer in '+f)
print('\n'.join('WRONG '+b[:300] for b in BAD) if BAD else f"{sum(map(len,OWN.values()))} own reports of {len(CO)} companies; with the words: "+', '.join(f'{c} {len(HAS[c])} of {len(OWN[c])}' for c in CO)+f"; {len(r3)+len(r6)} reports of nine firms; {len(B)} bills; {len(W)} quotations; {len(SR)} sources")
print('FAIL' if BAD else 'PASS'); sys.exit(bool(BAD))
