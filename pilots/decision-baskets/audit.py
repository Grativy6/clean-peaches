"""Offline replay of the four fixed Decision Basket fixtures. No accounts or installs."""
import argparse
from collections import Counter
import hashlib
from itertools import permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "blue.tsv": "8193dce38c02a29620ab337e06673ee8fa9e0eae93cb259dc794c31a7457839f",
    "gold.tsv": "f451bf35939a2d00dd1dc24a7f6cf8965d0d0b95b4cb36527c43a5bc4cee68c7",
    "comparison.json": "1005953d1070dfb0ec7d98c38abffae5dba294d878805d4821d461e8f6c5f1e5",
    "choices.json": "d51705c7cb2ddbc88066b153c449cb122e5d4ea03335e334dcfc4103e9fef2d5",
}


def check(condition, why):
    if not condition:
        raise ValueError(why)


def read(name):
    raw = (HERE / name).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PINS[name], "Different fixture: " + name)
    return raw


def table(raw):
    header, *rows = [line.split("\t") for line in raw.decode("utf8").splitlines()]
    check(header == ["Line", "Invoice", "All lines", *"ABCDE"], "Column labels")
    check([x[0] for x in rows] == ["Plate", "Cut", "Finish", "Delivery"], "Item labels")
    check(all(len(x) == 8 and x[1] == x[2] for x in rows), "Broad quote")
    return [{i for i, price in enumerate(row[2:], 1) if price == row[1]} for row in rows]


def survives(items, order):
    """Try each labeled position once. Every item must keep at least one match."""
    check(sorted(order) == list(range(1, 7)), "Use each position once")
    live = set(order)
    for who in order:
        remaining = live - {who}
        if all(matches & remaining for matches in items):
            live = remaining
    return live == {1}


def orders(blue, gold):
    return [(order, survives(blue, order), survives(gold, order))
            for order in permutations(range(1, 7))]


def classify(rows, receipt):
    totals = [0] * 4
    positions = [[0] * 4 for _ in range(6)]
    check(len(rows) == len({r[0] for r in rows}) == 720, "Repeated or missing order")
    for order, a, b in rows:
        slot = int(a) + 2 * int(b)
        totals[slot] += 1
        positions[order.index(1)][slot] += 1
    check(receipt["counts_in_order"] == ["neither", "blue_only", "gold_only", "both"], "Axes")
    check(totals == receipt["totals"] and positions == receipt["positions"], "Different decisions")
    check(totals[1]+totals[3] == receipt["blue_passes"], "Blue count")
    check(totals[2]+totals[3] == receipt["gold_passes"], "Gold count")
    check(totals[1]+totals[2] == receipt["changes"], "Change count")
    for field, expect in (("blue_to_gold", (True, False)), ("gold_to_blue", (False, True))):
        item = receipt[field]
        check(not item["keeps"] and (tuple(item["order"]), *expect) in rows, "Wrong direction")
    return totals


def verify_choices(blue, receipt):
    # Quote 1 is broad. In the selection receipt rival 1 means A, i.e. quote 2.
    lists = [[i-1 for i in sorted(row) if i != 1] for row in blue]
    mask = lambda row: sum(1 << (i-1) for i in set(row))
    check([mask(row) for row in lists] == receipt["row_masks"], "Changed membership")
    words = list(product(*lists))
    counts = Counter(mask(w) for w in words)
    groups = {s: n for s, n in counts.items() if not any(v != s and v & s == v for v in counts)}
    check([dict(mask=s, occurrences=groups[s]) for s in sorted(groups)] == receipt["groups"],
          "Distinct lines or multiplicities")
    used = sum(groups.values())
    check([len(words), len(groups), used-len(groups), len(words)-used] ==
          [receipt[k] for k in ("total", "distinct", "repeat", "nonminimal")], "Accounting")
    for record in receipt["paths"]:
        pos = record["id"]
        check(0 <= pos < len(words) and list(words[pos]) == record["path"], "Wrong choice")
        check(mask(words[pos]) == record["mask"], "Wrong group")
    check(words[27] != words[29] and mask(words[27]) == mask(words[29]) == 20, "C or E")
    return words


def replay():
    blue, gold = [table(read(name)) for name in ("blue.tsv", "gold.tsv")]
    first, second = [json.loads(read(name)) for name in ("comparison.json", "choices.json")]
    check(first["visible_source_sha256"] == [PINS["blue.tsv"], PINS["gold.tsv"]], "Wrong sources")
    check(second["visible_source"] == {"cap": 1, "sha256": PINS["blue.tsv"]}, "Wrong sheet or cap")
    rows = orders(blue, gold)
    totals = classify(rows, first)
    words = verify_choices(blue, second)
    return rows, totals, words


def pairs(rows):
    return "order\tblue\tgold\n" + "".join(
        "".join(map(str, order)) + f"\t{int(a)}\t{int(b)}\n" for order, a, b in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", action="store_true", help="Emit one paired observation per order")
    args = parser.parse_args()
    rows, t, words = replay()
    check((HERE / "pairs.tsv").read_text(encoding="ascii") == pairs(rows), "Different paired observations")
    if args.pairs:
        print(pairs(rows), end="")
        return
    print("Blue", t[1]+t[3], "Gold", t[2]+t[3], "both", t[3], "neither", t[0])
    print("Only Blue", t[1], "only Gold", t[2], "changed", t[1]+t[2])
    for i in (27, 29):
        print("Choice", i, "".join("ABCDE"[x-1] for x in words[i]), "requires C or E")
    print("720 fictional orders checked. Actual conduct and the purchasing decision remain open.")


if __name__ == "__main__":
    main()
