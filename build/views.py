#!/usr/bin/env python3
"""views.py: each card at 1200, 430 and 390 px wide, made from this round's pictures; views/VIEWS.tsv with sha256. python3 -I build/views.py"""
import hashlib, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = ['card_1_dated_line', 'card_2_two_firms_by_quarter', 'card_3_continental_income_by_year']
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
os.makedirs(os.path.join(ROOT, 'views'), exist_ok=True); rows = []
for c in CARDS:
    src = f'cards/{c}.png'; im = Image.open(os.path.join(ROOT, src)).convert('RGB')
    for w in (1200, 430, 390):
        v = f'views/{c}_{w}.png'; im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(os.path.join(ROOT, v)); rows.append((src, v))
with open(os.path.join(ROOT, 'views/VIEWS.tsv'), 'w') as f:
    f.write('source\tsource_sha256\tview\tview_sha256\n')
    for s, v in rows: f.write(f'{s}\t{sha(os.path.join(ROOT, s))}\t{v}\t{sha(os.path.join(ROOT, v))}\n')
print(len(rows), 'views')
