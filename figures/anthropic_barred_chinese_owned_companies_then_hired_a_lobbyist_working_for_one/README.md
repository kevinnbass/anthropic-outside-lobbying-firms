# Anthropic barred Chinese-owned companies, then hired a lobbyist working for one

![Bars for a lobbying firm's income by quarter, 2021 to 2026. LONGi, from China: $1,220,000. Anthropic: $190,000, from the end of 2025. The 179 days in which both were clients are shaded. A line marks Sept. 4, 2025, when Anthropic set its rule. Between the rows: for almost six months, the firm's founder was listed as a lobbyist for both. Below: it's legal, LONGi came first, and its account ended June 14, 2026.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

On September 4, 2025 Anthropic shut companies out of Claude, its AI, if more than half of them belongs to companies based in places like China. 104 days later it became a client of a Washington lobbying firm, Kountoupes Denham Carr & Reid. The firm's founder is named as one of the lobbyists on the job. The founder was already a lobbyist for the American arm of LONGi, a solar company from Xi'an, China. Both were clients for 179 days.

## What speaks against a big reading

1. **It's legal and usual.** Lobbying firms work for many clients at once. This one had [75 clients](tables/the_firms_clients_2026.tsv) in 2026, and the founder is named for 29 of them.
2. **The rule isn't about lobbyists.** It covers who may use Claude. Anthropic broke nothing by hiring this firm.
3. **That LONGi's American arm falls under the rule is our reading of its words.** Anthropic's page names no company.
4. **LONGi came first and is gone.** It had been a client since June 2021. Its account ended on June 14, 2026.
5. **For LONGi, the reports of the shared months name nobody who was lobbied.** The box "None" is ticked for Congress and the agencies on [the last eleven](tables/the_forms.tsv), going back to October 2023, two years before Anthropic came. The firm reported $660,000 in income on those eleven. Its first report for Anthropic, for the end of 2025, has the box ticked, too.
6. **Solar panels aren't AI.** No report for one client mentions the work for the other.
7. **It is one shared person.** The other lobbyists on Anthropic's reports aren't on LONGi's reports of the shared months. One of them was on LONGi's first report, in 2021. Anthropic has many: its own reports and those of nine firms named [45 people](tables/lobbyists_of_anthropic_2026.tsv) in 2026.
8. **Did Anthropic know of the other client? We don't know.** LONGi's registration had been public since June 2021.

## The rule

[Anthropic, September 4, 2025](https://www.anthropic.com/news/updating-restrictions-of-sales-to-unsupported-regions), the reason: "Companies subject to control from authoritarian regions like China face legal requirements that can compel them to share data, cooperate with intelligence services, or take other actions that create national security risks."

The rule: "This update prohibits companies or organizations whose ownership structures subject them to control from jurisdictions where our products are not permitted, like China, regardless of where they operate. This includes entities that are more than 50% owned, directly or indirectly, by companies headquartered in unsupported regions."

## LONGi and its American arm

LONGi "is a solar energy technology company registered in China and located in Xi'an City, Shaanxi Province, China" ([its privacy policy for the U.S.](https://www.longi.com/us/privacy/)). The [lobbying registration of June 25, 2021](https://lda.gov/filings/public/filing/3ef0cf1a-96d9-4405-860c-3e971a758ce4/print/) is for LONGi Solar Technology (US) Inc. in San Ramon, California. Line 14 asks for foreign owners and names LONGi Green Technology Co., Ltd in Xian with 100 percent, one person with 1.7 percent, and a second person whose share, if any, is given as unknown but less than 0.58 percent. The form doesn't say how these numbers fit together. Two other firms had lobbied for the American arm before. Both had stopped by April 2021.

## The money, quarter by quarter

| | Reports | Income the firm reported | From | To |
| --- | ---: | ---: | --- | --- |
| LONGi's American arm | 21 | $1,220,000 | June 21, 2021 | June 14, 2026 |
| Anthropic | 4 | $190,000 | December 17, 2025 | reports to September 2026 |

The founder is named on all 25 reports and on both registrations. Others stand beside the founder on 13 of the 21 reports for LONGi, the last one for July to September 2024. [Every filing with its income, subject, day and address](tables/every_filing_for_longi_and_anthropic.tsv).

## Two reports, seven minutes apart

| July 17, 2026 | [LONGi](https://lda.gov/filings/public/filing/a6492c89-5cbc-46b5-883f-1652ba8c59cf/print/) | [Anthropic](https://lda.gov/filings/public/filing/038ace8c-a981-4a85-91b2-a1bc556ab8dd/print/) |
| --- | --- | --- |
| Signed | 5:03:30 p.m. | 5:10:21 p.m. |
| Income for the quarter | $60,000 | $60,000 |
| Lobbyists | the firm's founder | the firm's founder and three others |
| Subject | Issues related to solar and battery storage technology and manufacturing. | Issues relating to safety, development, economic impact, and use of artificial intelligence. |
| Congress and agencies | None | U.S. Senate, U.S. House of Representatives |

Anthropic's report has a second part, on AI in the spending bills for 2027. Two of the others are named there, the founder isn't. [The lines of the forms](tables/the_forms.tsv).

## The firm

The firm's [website](https://kdcrpartners.com/) says: "The lobbyists you hire are the lobbyists who do the work." [All quotations with address](tables/the_words.tsv).

## How to check it

Python 3.11 or later and Pillow 12.1.1 (`pip install pillow==12.1.1`). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` finds every quotation in its paper and counts the filings again from the register's own answers. [Addresses, days and file hashes](sources.tsv).
