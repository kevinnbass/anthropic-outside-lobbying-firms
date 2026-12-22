# Anthropic hired Marco Rubio's former chief of staff to lobby, and Rubio is a defendant in its lawsuit

![Two lobbying firms of Anthropic, who works there, and the lawsuit that names Marco Rubio](CARD.png)

Alberto Martinez, as filed "Former Chief of Staff to Marco Rubio", is on all six reports that Continental Strategy has filed for Anthropic. Susie Wiles's daughter is a partner at the same firm. On March 9, 2026 Anthropic sued the Department of War. Page 2 of the complaint names "MARCO RUBIO, in his official capacity as Secretary of State", one of 17 officials sued in their official capacity. On the same date Anthropic's registration with Ballard Partners takes effect, the firm where Susie Wiles was a registered lobbyist from 2017 to 2022.

| | Continental Strategy | Ballard Partners |
| --- | --- | --- |
| Registered for Anthropic | effective April 24, 2025, filed May 7, 2025 | effective March 9, 2026, filed April 10, 2026 |
| Issue, as filed on the registration | "AI development and national security" | "Advocacy regarding DOW procurement." |
| Reports so far | 6, 2025 Q2 to 2026 Q3 | 3, 2026 Q1 to Q3 |
| Reported income from Anthropic | $740,000 | $890,000 |
| On every report | Alberto Martinez, "Former Chief of Staff to Marco Rubio" | Micah Ketchel, "Senior Advisor, State Dept. 2025; Special Assistant to the President & Senior Advisor to the NSA, White House 2025;Chief of Staff, US Rep. Mike Waltz 2019-2025; [...]" |
| Who else | Susie Wiles's daughter is a partner. She is on none of the filings | Susie Wiles lobbied there, 2017 to 2022 |

Together $1,630,000 through September 30, 2026.

## The offices on Continental Strategy's reports

| Quarter | Offices listed |
| --- | --- |
| 2025 Q2 | Executive Office of the President, House, Senate, Treasury |
| 2025 Q3 | the same, Commerce, Office of Management and Budget |
| 2025 Q4 | Executive Office of the President, House, Senate |
| 2026 Q1 | Executive Office of the President, House, Senate |
| 2026 Q2 | Commerce, **Defense**, House, **National Security Council**, Senate, Treasury |
| 2026 Q3 | Commerce, Executive Office of the President, **State**, Treasury |

Marco Rubio is Secretary of State and national security adviser.

- **The tables behind the card:** [all eleven filings with lobbyists, covered positions, offices and income](tables/reports.tsv), [the dates](tables/dates.tsv), [the people](tables/people.tsv).
- **The sources:** the Senate's lobbying filings and the complaint in Anthropic PBC v. U.S. Department of War, all in the [sources](../sources) folder of this repository, and five pages listed in [sources.tsv](sources.tsv).
- **What it does not show:** that anybody met Marco Rubio or Susie Wiles, or that the hiring helped Anthropic. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It rebuilds the table of filings from the copies in `../sources`, adds up the income, looks for Martinez on all six reports, and reads the date and the two names on pages 1 and 2 of the complaint (with `pdftotext`).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
