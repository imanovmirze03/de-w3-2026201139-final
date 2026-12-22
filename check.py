"""Recompute revenue directly from CSV, independently of SQL joins."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from load import DATA


def rows(name):
    with open(DATA[name], encoding="utf-8") as source:
        return list(csv.DictReader(source))


history = {p["person_id"]: [("0001-01-01",p["branch"])] for p in rows("people")}
for c in sorted(rows("changes"), key=lambda row:row["changed_at"]):
    history[c["person_id"]].append((c["changed_at"],c["new_branch"]))
prices = {i["item_id"]:Decimal(i["price"]) for i in rows("items")}
totals = defaultdict(lambda: [Decimal(0), Decimal(0)])
monthly = defaultdict(lambda: [0, Decimal(0)])
for e in rows("events"):
    past = history[e["person_id"]]
    amount = int(e["quantity"]) * prices[e["item_id"]]
    branch = next(b for start,b in reversed(past) if start <= e["event_date"])
    totals[branch][0] += amount
    totals[past[-1][1]][1] += amount
    group = monthly[e["branch"], e["event_date"][:7] + "-01"]
    group[0] += 1
    group[1] += amount


def table(name):
    for line in Path("results",name).read_text().splitlines()[2:]:
        yield [s.strip() for s in line.strip("|").split("|")]


for b,old,new,diff in table("05e_scd.md"):
    assert totals.pop(b) == [Decimal(old), Decimal(new)]
    assert Decimal(new)-Decimal(old) == Decimal(diff)
for b,m,n,total in table("05a_monthly.md"):
    assert monthly.pop((b,m)) == [int(n),Decimal(total)]
assert not monthly and not totals
print("CSV yoxlaması uğurludur. 33 aylıq qrup və 3 filial üzrə SCD gəlirləri uyğun gəlir.")
