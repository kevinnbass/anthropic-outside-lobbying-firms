#!/usr/bin/env python3
"""rebuild.py: the one rebuild command. python3 -I build/rebuild.py
Runs build/tables.py (tables/ from sources/), build/cards.py (cards/ from tables/ and page_images/) and build/views.py.
The page pictures in page_images/ are made once by build/render_crops.py SCRATCH (headless Chrome and pdftoppm); the rebuild reads them."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for step in ('tables.py', 'cards.py', 'views.py'):
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, step)])
    if r.returncode: print('STOPPED at', step, 'exit', r.returncode); sys.exit(r.returncode)
print('rebuild done')
