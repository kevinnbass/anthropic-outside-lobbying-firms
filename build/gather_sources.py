#!/usr/bin/env python3
"""gather_sources.py: fills sources/ from the saved record of the claims check.

  python3 -I build/gather_sources.py RECORD_DIR

RECORD_DIR is the claims-check folder that holds pages/ and sources.tsv and ROWS.tsv. Filings and government pages are copied
WHOLE (byte for byte; each copy's sha256 must equal the sha256 the record wrote when the page was read). News pages and company
statements are NOT copied: for each, one excerpt file EXCERPT__<outlet>__<date>.md holds the outlet, headline, date, address, time
read, the sha256 of the whole saved copy and only the passages the ruled facts use, each found again letter for letter in the saved
copy (typographic quotation marks set straight in the excerpt). Writes sources/sources.tsv (file, address, time read, sha256; no local path)."""
import csv, hashlib, html, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'sources')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

PRINTS = ['bed8a620-9864-40dc-b2f7-ad2983a33d9b', 'bcba8bc2-f110-44eb-b076-b49bedea9a7c', '5fff5235-f4d1-4296-bca8-1d1c78567a8d',
          '9030b970-d3ec-45ce-b494-ab27bdc93532', 'e905059b-0f1e-42e1-bf49-527cb5faf5bb', '7f7435b4-526f-4004-99d2-83d9becd5186',
          '94ed28d3-d272-40ba-994d-34045d92c6da', 'abc974e3-a2b3-41a8-aa82-08e2fae4756c', 'ca8b4015-a7ac-47e8-a198-9c6ffd429694',
          '8db3955e-600c-4e0a-8944-91a7878ae110', '62079cf1-23ea-4988-918e-c690b0f61217', '58cfb902-9293-428c-b060-4a1c2bca8c72',
          '6b16ff34-6081-41c3-9d5b-21a81aacc489']
WHOLE = ([f'pages/prints/{u}.html' for u in PRINTS] +
         ['pages/lda_api_filings_client_anthropic_2025.json', 'pages/lda_api_filings_client_anthropic_2026.json',
          'pages/lda_api_filings_client_anthropic_2026_p2.json', 'pages/suit_3.pdf'])
DIRS = ['pages/continental_2024', 'pages/continental_2025', 'pages/continental_2026']
LAKE = 'work/lake_susan_wiles_by_registrant.txt'      # a saved query result (read-only lake copy of the Senate filings)

# excerpt file: (saved page, outlet, date, [(ROWS id, passage or None for the row's own words)])
EXCERPTS = {
 'EXCERPT__AP_via_PBS__2024-11-07.md': ('pages/appt_2.html', 'The Associated Press (as published by PBS News)', '2024-11-07', [('A02', None)]),
 'EXCERPT__NPR__2024-11-07.md': ('pages/appt_1.html', 'NPR', '2024-11-07', [('A01', 'Donald Trump has chosen Susie Wiles to serve as his chief of staff')]),
 'EXCERPT__Wall_Street_Journal_via_To_Vima__2026-12-10.md': ('pages/news_1.html', 'The Wall Street Journal (as reprinted by tovima.com)', '2026-12-10',
     [('A03', None), ('A04', None), ('A05', None), ('A06', None), ('A08', 'who is a partner at Continental'), ('A14', None),
      ('A15', 'In an interview, Susie Wiles said her daughters didn\u2019t lobby her'),
      ('the designation', 'The White House eventually allowed federal agencies to re-engage with Anthropic, after a judge halted the blacklisting.')]),
 'EXCERPT__Political_Wire_quoting_the_Financial_Times__2026-10-08.md': ('pages/news_2.html', 'Political Wire (quoting the Financial Times)', '2026-10-08', [('A09', None)]),
 'EXCERPT__Anthropic__2026-02-26.md': ('pages/copied/anth_statement_dow.html', 'Anthropic (company statement)', '2026-02-26', [('D17', None)]),
 'EXCERPT__Anthropic__2026-03-05.md': ('pages/copied/anth_where_stand_dow.html', 'Anthropic (company statement)', '2026-03-05', [('D18', None)]),
}

def straight(t):
    for a, b in (('\u2018', "'"), ('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return t

def norm(path):
    """The saved page as searchable text: scripts and styles out, tags out, entities read, runs of space made one."""
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'(?is)<script.*?</script>|<style.*?</style>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return re.sub(r'\s+', ' ', t.replace('\u200b', '').replace('\xa0', ' '))

def main():
    rec = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    read = {r['saved_file']: r for r in csv.DictReader(open(os.path.join(rec, 'sources.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)}
    rows = {r['row_id']: r for r in csv.DictReader(open(os.path.join(rec, 'ROWS.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)}
    out = []
    files = list(WHOLE)
    for d in DIRS: files += [f'{d}/{f}' for f in sorted(os.listdir(os.path.join(rec, d)))]
    for f in files:
        src = os.path.join(rec, f); r = read[f]
        if sha(src) != r['sha256']: print('REFUSED: the saved copy differs from its recorded sha256:', f); return 2
        dst = os.path.join(OUT, f[len('pages/'):]); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
        out.append((f[len('pages/'):], r['address'], r['read_utc'], r['sha256'], 'whole saved copy'))
    lr = read[LAKE]; dst = os.path.join(OUT, 'lake_extract__susan_wiles_by_registrant.txt'); shutil.copy2(os.path.join(rec, LAKE), dst)
    if sha(dst) != lr['sha256']: print('REFUSED: lake extract sha256'); return 2
    out.append(('lake_extract__susan_wiles_by_registrant.txt', lr['address'], lr['read_utc'], lr['sha256'],
                'whole saved query result: lobbyist Susan Wiles on Senate lobbying filings, by registrant'))
    for name, (page, outlet, date, items) in EXCERPTS.items():
        p = os.path.join(rec, page); r = read[page]
        if sha(p) != r['sha256']: print('REFUSED: the saved copy differs from its recorded sha256:', page); return 2
        text = norm(p); m = re.search(r'<title[^>]*>(.*?)</title>', open(p, encoding='utf-8', errors='replace').read(), re.S)
        head = straight(re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip())
        lines = [f'# Excerpt: {outlet}, {date}', '', f'- Outlet: {outlet}', f'- Headline (the saved page\'s title): {head}', f'- Date: {date}',
                 f'- Address: {r["address"]}', f'- Read (UTC): {r["read_utc"]}', f'- sha256 of the whole saved copy: {r["sha256"]}', '',
                 'Only the passages used are kept here; the whole article is not republished. Each passage was found again, letter for letter,',
                 'in the whole saved copy (tags removed, runs of space made one); typographic quotation marks are set straight here.', '', '## Passages', '']
        for rid, words in items:
            w = words or rows[rid]['exact_words_or_figure']
            if text.count(w) < 1: print('REFUSED: passage not found in', page, ':', w); return 2
            lines += [f'> {straight(w)}', '']
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write('\n'.join(lines))
        out.append((name, r['address'], r['read_utc'], r['sha256'], 'excerpt only; sha256 is of the whole saved copy, which is not republished'))
    with open(os.path.join(OUT, 'sources.tsv'), 'w', encoding='utf-8') as f:
        f.write('file\taddress\tread_utc\tsha256\tnote\n')
        for row in out: f.write('\t'.join(row) + '\n')
    print(len(out), 'sources'); return 0

if __name__ == '__main__': sys.exit(main())
