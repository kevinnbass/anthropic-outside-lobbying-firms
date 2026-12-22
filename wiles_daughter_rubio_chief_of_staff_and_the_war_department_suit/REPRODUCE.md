# The rules behind the card

- The filings are the 6 reports and the registration of Continental Strategy and the 3 reports and the registration of Ballard Partners for Anthropic (`tables/reports.tsv`), from the Senate's own data in the [sources](../sources) folder of this repository.
- The two sums are the reported income of those reports, $740,000 and $890,000. The two bars stand on one scale that begins at zero.
- "On all 6 reports": Alberto Martinez is a listed lobbyist on every Continental report for Anthropic, with the covered position "Former Chief of Staff to Marco Rubio". "Managing partner" and "works there" are from the firm's own pages, read on December 21, 2026 (`tables/people.tsv`, `sources.tsv`).
- "Lobbied there, 2017 to 2022": Susie Wiles is a listed lobbyist on Ballard Partners filings posted from November 2017 to April 2022.
- "Registered effective March 9, 2026": the date that Ballard Partners entered on its registration. The form was filed on April 10, 2026. The filings give no reason for the date.
- "One of 17 officials": the names on pages 2 and 3 of the complaint that stand with "in his official capacity" or "in her official capacity". He is sued as Secretary of State, not as a person.
- "When both firms registered": April 24, 2025 and March 9, 2026 by the effective dates, May 7, 2025 and April 10, 2026 by the days of filing. Susie Wiles was chief of staff on all four.

## The cuts

- `page/rubio.png`: Continental Strategy, report for Anthropic, third quarter of 2026, filed Oct. 19, 2026, line 18, Alberto Martinez. Marked: "Former Chief of Staff to Marco Rubio". File in this repository: `sources/prints/abc974e3-a2b3-41a8-aa82-08e2fae4756c.html`, sha256 52abfd8639d04abbf9936b08dc4a5c96868ec72f00e31c23c4375c738688c3a0.
- `page/procurement.png`: Ballard Partners, registration for Anthropic, filed Apr. 10, 2026, line 12. Marked: "Advocacy regarding DOW procurement.". File in this repository: `sources/prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html`, sha256 8e0cac11a79f686bf7dc424811efc8d01cdc07c079a5546c8802708447ea7759.
- `page/effective.png`: Ballard Partners, registration for Anthropic, filed Apr. 10, 2026, line 1. Marked: "3/9/2026". File in this repository: `sources/prints/bed8a620-9864-40dc-b2f7-ad2983a33d9b.html`, sha256 8e0cac11a79f686bf7dc424811efc8d01cdc07c079a5546c8802708447ea7759.
- `page/sued.png`: Complaint, Anthropic PBC v. U.S. Department of War, N.D. Cal. No. 3:26-cv-01996, filed March 9, 2026, page 2, lines 23 and 24. Marked: "MARCO RUBIO, in his official capacity as Secretary of State". File in this repository: `sources/suit_3.pdf`, sha256 41c1382bb2e623adf80ca1ea7d0da9e6ff4778f71d1529dfe4d12bd64b4fce7e.
- `page/filed.png`: Complaint, Anthropic PBC v. U.S. Department of War, N.D. Cal. No. 3:26-cv-01996, page 1. Marked: "Filed 03/09/26". File in this repository: `sources/suit_3.pdf`, sha256 41c1382bb2e623adf80ca1ea7d0da9e6ff4778f71d1529dfe4d12bd64b4fce7e.

The two forms were drawn from the saved pages by a browser without a network, the complaint from its PDF. Whole words, nothing set anew. The places of the cuts are in `page/CUTS.json`.

`build/count.py --check` rebuilds the table of filings from the repository's sources. `build/redraw.py` counts the tables again with the rules in `build/count_card.py`, draws the card and compares.
