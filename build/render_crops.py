#!/usr/bin/env python3
"""render_crops.py: the two page pictures of card 1 and the boxes of the marked words. python3 -I build/render_crops.py SCRATCH

(a) The complaint's first page (sources/suit_3.pdf, page 1) at 300 dpi with pdftoppm; the boxes of its header words from the PDF's
    own text layer (pdftotext -bbox; no OCR). Writes page_images/complaint_p1-1.png and page_images/complaint_p1_words.tsv.
(b) Ballard Partners' Form LD-1 for Anthropic (sources/prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html) drawn by headless Chrome
    (800 css px wide, device scale 4), as saved; then a second copy whose words "1. Effective Date of Registration" and "3/9/2026"
    carry a pure green background, read only to find where those words stand. Writes page_images/ballard_ld1_rendered.png and
    page_images/ballard_ld1_marks.tsv (one box a marked run)."""
import html, os, re, subprocess, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'page_images')
PDF = os.path.join(ROOT, 'sources/suit_3.pdf'); LD1 = os.path.join(ROOT, 'sources/prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html')
LABEL = '<td colspan="2" style="text-align:center">1. Effective Date of Registration</td>'
DATE = '<td><div style="border-bottom:solid 1px">3/9/2026</div></td>'

def shot(path, out, scr):
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--user-data-dir=' + os.path.join(scr, 'chrome'),
                    '--hide-scrollbars', '--force-device-scale-factor=4', '--window-size=800,700', '--screenshot=' + out, 'file://' + path],
                   check=True, capture_output=True, timeout=120)

def main():
    scr = sys.argv[1]; os.makedirs(scr, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '300', '-png', PDF, os.path.join(OUT, 'complaint_p1')], check=True)
    x = subprocess.run(['pdftotext', '-f', '1', '-l', '1', '-bbox', PDF, '-'], check=True, capture_output=True, text=True).stdout
    words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', x)
    with open(os.path.join(OUT, 'complaint_p1_words.tsv'), 'w', encoding='utf-8') as f:
        f.write('n\tword\tx0\ty0\tx1\ty1\n')
        for i, (a, b, c, d, w) in enumerate(words): f.write(f'{i}\t{html.unescape(w)}\t{a}\t{b}\t{c}\t{d}\n')
    shot(LD1, os.path.join(OUT, 'ballard_ld1_rendered.png'), scr)
    s = open(LD1, encoding='utf-8').read()
    for w in (LABEL, DATE):
        if s.count(w) != 1: print('REFUSED: not once in the filing:', w); return 2
    s = s.replace(LABEL, LABEL.replace('>1. Effective', '><span style="background:#00ff00">1. Effective').replace('Registration</td>', 'Registration</span></td>'))
    s = s.replace(DATE, DATE.replace('>3/9/2026<', '><span style="background:#00ff00">3/9/2026</span><'))
    mp = os.path.join(scr, 'ballard_marked_copy.html'); open(mp, 'w', encoding='utf-8').write(s)
    mo = os.path.join(scr, 'ballard_marked_copy.png'); shot(mp, mo, scr)
    A = np.array(Image.open(mo).convert('RGB')).astype(int)
    G = (A[..., 1] > 200) & (A[..., 0] < 60) & (A[..., 2] < 60)
    ys = np.where(G.any(axis=1))[0]
    if not len(ys): print('REFUSED: no marked words found'); return 2
    # runs along x in the marked band: one box a run (the label, the date)
    band = G[ys.min():ys.max() + 1]; xs = np.where(band.any(axis=0))[0]; runs = []
    for v in xs:
        if runs and v <= runs[-1][1] + 12: runs[-1][1] = v
        else: runs.append([v, v])
    with open(os.path.join(OUT, 'ballard_ld1_marks.tsv'), 'w') as f:
        f.write('x0\ty0\tx1\ty1\n')
        for a, b in runs:
            yy = np.where(G[:, a:b + 1].any(axis=1))[0]; f.write(f'{a}\t{yy.min()}\t{b + 1}\t{yy.max() + 1}\n')
    print(len(words), 'complaint words;', len(runs), 'marked runs on the LD-1;', Image.open(os.path.join(OUT, 'ballard_ld1_rendered.png')).size); return 0

if __name__ == '__main__': sys.exit(main())
