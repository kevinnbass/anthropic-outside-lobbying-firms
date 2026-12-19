# Reproduce

One command, from this folder:

    python3 -I build/rebuild.py

It runs build/tables.py (the tables in tables/ from the saved pages in sources/), build/cards.py (the three cards in cards/, their .html twins,
elements.tsv, crops.tsv and layout.tsv from tables/ and page_images/) and build/views.py (views/ at 1200, 430 and 390 px). It needs Python 3
with Pillow and numpy, and pdftotext (poppler) to read the complaint's text. A sum that differs from the figure it is checked against, a quotation
not found in its source or a card taller than 1.25 times its width stops the build.

The two page pictures in page_images/ were made once by `python3 -I build/render_crops.py SCRATCH_FOLDER` (pdftoppm at 300 dpi for the
complaint's first page, with the words' boxes from the PDF's own text layer; headless Google Chrome for the Ballard Partners registration, with a
second marked copy read only to find where the marked words stand). No OCR.

build/gather_sources.py made sources/ from the whole saved pages of the check (it needs those pages, which are not all republished here: news
pages and company statements are kept only as excerpts). Every file in this folder is listed with its sha256 in MANIFEST.sha256:

    sha256sum -c MANIFEST.sha256

How each number is counted:
- Income by firm and quarter: from the Senate's filing pages for client Anthropic (sources/lda_api_filings_client_anthropic_*.json),
  registrations left out, the latest report per filer and quarter kept. Each quarter's figure is also on the report's own print page
  (sources/prints/<filing uuid>.html).
- Continental Strategy by year: from the Senate's filing pages for the firm (sources/continental_2024, _2025, _2026), registrations left out,
  the latest report per client and quarter kept, the kept reports' income added; clients are the distinct clients among the kept reports.
