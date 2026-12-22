# Anthropic's reports named 7 lobbyists at the start of 2025 and 42 in the third quarter of 2026

![Two large numbers, 7 in the first quarter of 2025 and 42 in the third quarter of 2026, over seven columns, one a quarter: 7, 11, 11, 22, 37, 40 and 42](CARD.png)

On the reports for the first quarter of 2025, Anthropic and the firms it hired named 7 people as its lobbyists. On those for the third quarter of 2026 they named 42.

In the first quarter 3 registrants reported lobbying for it, the company among them. In the last it was 10.

| Quarter | Lobbyists named | Registrants |
| --- | --- | --- |
| 2025 Q1 | 7 | 3 |
| 2025 Q2 | 11 | 4 |
| 2025 Q3 | 11 | 4 |
| 2025 Q4 | 22 | 7 |
| 2026 Q1 | 37 | 10 |
| 2026 Q2 | 40 | 10 |
| 2026 Q3 | 42 | 10 |

- **The tables behind the card:**
  - [by_quarter.tsv](tables/by_quarter.tsv): the count by quarter
  - [people.tsv](tables/people.tsv): every name with the report it stands on
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Lobbying Disclosure Act reports of 2025 and 2026 with Anthropic as the client, each linked in tables/people.tsv: https://lda.gov/
- **What it does not show:** what they said to anybody, or that it worked. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
