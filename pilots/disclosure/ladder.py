"""Compare all 6,912 pairs of cuts. Reconstruct a slip near the closest pair."""
from collections import Counter
from itertools import combinations, product
from functools import lru_cache
import argparse
import json

if __package__:
    from .slices import designs, table
else:
    from slices import designs, table


def original():
    return ([1, 64]*13 + [16, 49]*27 + [32, 33]*7 +
            list(range(18, 32, 2)) + list(range(35, 49, 2)))


def move(old, new):
    q = original()
    if type(old) is not int or old not in q:
        raise ValueError("Choose a question in the original schedule")
    if type(new) is not int or not 0 <= new <= 65:
        raise ValueError("Choose a destination from 0 through 65")
    q[q.index(old)] = new
    return q


@lru_cache(maxsize=1)
def files():
    result = []
    for label, w in designs(6):
        row = sorted(table(w))
        result.append([(label, s, frozenset(row[:s]+row[s+17:])) for s in range(48)])
    return result


@lru_cache(maxsize=1)
def pairs():
    base = Counter(original())
    all_pairs = []
    for x, y in combinations(files(), 2):
        for a, b in product(x, y):
            diff = a[2] ^ b[2]
            d = sum(base[i] for i in diff)
            all_pairs.append((d, diff, a, b))
    # Prefer the displayed A,C witness when several pairs have the same distance.
    all_pairs.sort(key=lambda row: (row[2][:2], row[3][:2]) != (("A", 18), ("C", 17)))
    return all_pairs


def closest(old, new):
    q = move(old, new)
    measurements = ((d - int(old in diff) + int(new in diff), a, b)
                    for d, diff, a, b in pairs())
    d, a, b = min(measurements, key=lambda z: z[0])
    return q, d, a, b


def replies(q, record):
    return "".join("Y" if x in record[2] else "N" for x in q)


def near_slip(q, a, b):
    left, right = replies(q, a), replies(q, b)
    flip = 13
    slip = list(left)
    for j in range(len(q)):
        if left[j] != right[j] and flip:
            slip[j] = right[j]
            flip -= 1
    return "".join(slip)


def board(old=18, new=18):
    q, _, a, b = closest(old, new)
    slip = near_slip(q, a, b)
    states = []
    for group in files():
        for record in group:
            raw = replies(q, record)
            cost = sum(x != y for x, y in zip(raw, slip))
            if cost <= 13:
                label, start, _ = record
                states.append({"id": f"{label}-{start}",
                               "reading": f"One 17-entry cut, at most 13 wrong. {q} {slip}",
                               "answers": {"design": label, "start": str(start), "cost": str(cost)}})
    return {"questions": ["design", "start", "cost"], "states": states}


def inspect(old, new):
    q, d, a, b = closest(old, new)
    return {"moved": old != new, "questions": len(q), "minimum_distance": d,
            "reliable": d >= 27, "end_count": q.count(1)+q.count(64),
            "max_errors": (d-1)//2, "pairs_checked": len(pairs()),
            "pair": [f"{r[0]}-{r[1]}" for r in (a, b)],
            "differing_addresses": sorted(a[2] ^ b[2]),
            "probe_designs": sorted({s["answers"]["design"] for s in board(old,new)["states"]})}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", nargs="?", type=int, default=18)
    p.add_argument("new", nargs="?", type=int, default=18)
    p.add_argument("--board", action="store_true", help="Print possible sources of one reply slip")
    args = p.parse_args()
    try:
        print(json.dumps((board if args.board else inspect)(args.old, args.new), indent=2))
    except ValueError as err:
        p.error(str(err))
