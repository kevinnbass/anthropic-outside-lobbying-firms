"""What the card says, counted from tables/reports.tsv, tables/people.tsv and tables/dates.tsv: the Senate's lobbying filings of two firms for Anthropic and the first pages of its complaint.
Reported income is the firm's own estimate for a quarter. An effective date is the date a firm enters on its registration."""
import json
from words import need, rows

TABLES = ("reports", "people", "dates")
FIRMS = ("Continental Strategy", "Ballard Partners")
RUBIO = "Alberto Martinez (Former Chief of Staff to Marco Rubio)"


def sums(tables):
    filings, people, dates = (rows(tables[n]) for n in TABLES)
    need(len({f["filing"] for f in filings}) == len(filings), "a filing twice")
    reports = {n: [f for f in filings if f["firm"].startswith(n) and f["form"] == "report"] for n in FIRMS}
    papers = {n: [f for f in filings if f["firm"].startswith(n) and f["form"] == "registration"] for n in FIRMS}
    need(sum(map(len, reports.values())) + sum(map(len, papers.values())) == len(filings) and all(len(p) == 1 for p in papers.values()), "another firm or form")
    income = {n: sum(int(f["reported_income"]) for f in r) for n, r in reports.items()}
    need(all(RUBIO in f["lobbyists_with_covered_position_as_filed"] for f in reports[FIRMS[0]]), "he is not on every report")
    need(not any("wiles" in f["lobbyists_with_covered_position_as_filed"].lower() for f in filings), "a Wiles is on a filing")
    ballard = papers[FIRMS[1]][0]
    need((ballard["effective_date"], ballard["posted"], ballard["issue_as_filed"]) == ("3/9/2026", "2026-04-10", "Advocacy regarding DOW procurement."), "another registration")
    need(max(f["period"] for r in reports.values() for f in r) == "2026 Q3", "a report after September 30, 2026")
    said = lambda who, words: any(p["person"].startswith(who) and words in p["words_on_the_page"] for p in people)
    need(said("Katie Wiles, daughter", "Katie Wiles Partner") and said("Alberto Martinez", "Managing Partner, D.C.") and said("Susie Wiles", "2017-11-16") and said("Susie Wiles", "2022-04-20"), "a person's line is missing")
    suit = [d["words_on_the_page"] for d in dates if d["date"] == "2026-03-09"]
    need("Filed 03/09/26" in suit and "MARCO RUBIO, in his official capacity as Secretary of State" in suit, "the complaint's lines are missing")
    return income, len(reports[FIRMS[0]]), len(reports[FIRMS[1]])


def card(tables, pictures):
    income, six, _ = sums(tables)
    info = json.loads(pictures["CUTS.json"])
    need(info["sued"]["marked_words"] in info["sued"]["words"] and info["rubio"]["marked_words"] in RUBIO, "other words on a cut")
    cut = lambda name, caption: dict(file=name + ".png", marks=info[name]["marks"], caption=caption, words=info[name]["marked_words"])
    dollars = lambda n: f"${income[n]:,}"
    return dict(title="Two of Anthropic’s lobbying firms", type=108,
                firms=[dict(name=FIRMS[0], said=[[["Susie Wiles’s daughter", 1], ["works there.", 0]], [["Marco Rubio’s", 1], [f"former chief of staff is a managing partner, on all {six} reports.", 0]]],
                            cut=cut("rubio", "Alberto Martinez, July to Sept. 2026 report"), income=income[FIRMS[0]], shown=dollars(FIRMS[0])),
                       dict(name=FIRMS[1], said=[[["Susie Wiles", 1], ["lobbied there, 2017 to 2022.", 0]], [["Registered effective March 9, 2026, the day Anthropic sued the", 0], ["Department of War.", 1]]],
                            cut=cut("procurement", "From its registration for Anthropic"), income=income[FIRMS[1]], shown=dollars(FIRMS[1]))],
                income="Reported income from Anthropic through Sept. 30, 2026",
                day=dict(title="March 9, 2026", cuts=[cut("filed", "Anthropic sues the Department of War"), cut("effective", "Ballard’s registration, filed Apr. 10, 2026")], wide=cut("sued", ""), under="Page 2 of the suit. One of 17 officials sued in their official capacity."),
                foot=["The daughter is on none of the firm’s filings.", "Wiles was White House chief of staff when both firms registered."])


def alt(c):
    out = [c["title"], "Two columns, one a firm. In each two sentences, a cut from a lobbying filing with a passage marked, a sum and a bar on one scale."]
    for f in c["firms"]:
        out.append(f"{f['name']}: " + " ".join(" ".join(t for t, _ in s) for s in f["said"]) + f" {f['cut']['caption']}: “{f['cut']['words']}”. {f['shown']}.")
    d = c["day"]
    out += [c["income"] + ".", f"{d['title']}: " + "; ".join(f"{x['caption']}, marked “{x['words']}”" for x in d["cuts"]) + f". Below, a cut from the complaint: “{d['wide']['words']}”. {d['under']}", *c["foot"]]
    return "\n".join(out) + "\n"


def rules(tables, pictures):
    income, six, three = sums(tables)
    info = json.loads(pictures["CUTS.json"])
    cuts = "".join(f"- `page/{v['file']}`: {v['document']}. Marked: \"{v['marked_words']}\". File in this repository: `{v['source']}`, sha256 {v['sha256']}.\n" for v in info.values())
    return f"""# The rules behind the card

- The filings are the {six} reports and the registration of Continental Strategy and the {three} reports and the registration of Ballard Partners for Anthropic (`tables/reports.tsv`), from the Senate's own data in the [sources](../sources) folder of this repository.
- The two sums are the reported income of those reports, ${income[FIRMS[0]]:,} and ${income[FIRMS[1]]:,}. The two bars stand on one scale that begins at zero.
- "On all {six} reports": Alberto Martinez is a listed lobbyist on every Continental report for Anthropic, with the covered position "Former Chief of Staff to Marco Rubio". "Managing partner" and "works there" are from the firm's own pages, read on December 21, 2026 (`tables/people.tsv`, `sources.tsv`).
- "Lobbied there, 2017 to 2022": Susie Wiles is a listed lobbyist on Ballard Partners filings posted from November 2017 to April 2022.
- "Registered effective March 9, 2026": the date that Ballard Partners entered on its registration. The form was filed on April 10, 2026. The filings give no reason for the date.
- "One of 17 officials": the names on pages 2 and 3 of the complaint that stand with "in his official capacity" or "in her official capacity". He is sued as Secretary of State, not as a person.
- "When both firms registered": April 24, 2025 and March 9, 2026 by the effective dates, May 7, 2025 and April 10, 2026 by the days of filing. Susie Wiles was chief of staff on all four.

## The cuts

{cuts}
The two forms were drawn from the saved pages by a browser without a network, the complaint from its PDF. Whole words, nothing set anew. The places of the cuts are in `page/CUTS.json`.

`build/count.py --check` rebuilds the table of filings from the repository's sources. `build/redraw.py` counts the tables again with the rules in `build/count_card.py`, draws the card and compares.
"""
