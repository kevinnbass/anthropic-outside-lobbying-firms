# The rules behind the card

- 7: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2025 Q1". Exactly 7.
- 42: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2026 Q3". Exactly 42.
- 3: sum of registrants, 1 row in tables/by_quarter.tsv, where quarter is "2025 Q1". Exactly 3.
- 10: sum of registrants, 1 row in tables/by_quarter.tsv, where quarter is "2026 Q3". Exactly 10.
- 11: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2025 Q2". Exactly 11.
- 11: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2025 Q3". Exactly 11.
- 22: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2025 Q4". Exactly 22.
- 37: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2026 Q1". Exactly 37.
- 40: sum of lobbyists, 1 row in tables/by_quarter.tsv, where quarter is "2026 Q2". Exactly 40.
- The columns stand on one scale that begins at zero. No column is drawn higher than its number.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
