"""Two costs of recovering all four possible sixth primes in Pascal row 820."""
from collections import Counter
from itertools import combinations, product
from math import comb, gcd, isqrt, prod

CORE = frozenset((2, 5, 7, 41, 43))
CHOICES = (269, 271, 809, 811)
EXTRA = (3, 163, 409)
TARGET = prod(CHOICES)
# C(820,i) = C(820,820-i). Use the smaller index, omitting the endpoints.
C = {i: comb(820, i) for i in range(1, 411)}
THREE = ((15, 260, 410), (15, 260, 328), (20, 82, 344))
FOUR = ((15, 82, 260), (15, 260, 328), (15, 260, 410), (15, 41, 260))


def value(panel):
    return gcd(*(C[i] for i in panel))


def missed():
    """Exhaust the triples by splitting off the position that excludes 41."""
    away = {i: frozenset(p for p in CORE if x % p) for i, x in C.items()}
    anchors = {i for i, s in away.items() if 41 in s}
    assert anchors == set(range(41, 411, 41))
    assert all(away[i] == {41} for i in anchors)
    assert max(map(len, away.values())) == 2
    # Two remaining positions must each exclude two primes with no overlap.
    # No shorter panel, repeat or reflected duplicate can do that.
    pairs = []
    for i, j in combinations([i for i in C if len(away[i]) == 2], 2):
        if away[i].isdisjoint(away[j]):
            pairs.append((i, j))
    out = {}
    for i, j in pairs:
        for a in sorted(anchors):
            panel = tuple(sorted((a, i, j)))
            g = value(panel)
            if g != 1:
                assert gcd(g, prod(CORE)) == 1
                out[panel] = g
    return out


def report(example):
    total = 0
    print("Columns                Panel gcd                      Running gcd")
    for panel in example:
        g = value(panel)
        total = gcd(g, total)
        print(f"{str(panel):22} {g:<30} {total}")
    print(len(example), "panels,", len(set().union(*example)), "distinct columns")
    print()


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O to check the arithmetic.")
    assert all(p >= 2 and all(p % d for d in range(2, isqrt(p)+1)) for p in CHOICES)
    panels = missed()
    assert len(panels) == 120 and len(set(panels.values())) == 116
    assert gcd(*panels.values()) == TARGET == 47828961001
    # A larger common gcd also means an extra prime, since no choice repeats.
    assert all(gcd(g // TARGET, TARGET) == 1 for g in panels.values())
    assert all(sum(g % p == 0 for p in EXTRA) >= 2 for g in panels.values())
    # Any exact collection must exclude each extra prime somewhere.
    # It takes three different panels. Choose one in each role.
    roles = [[t for t, g in panels.items() if g % p] for p in EXTRA]
    assert [len(r) for r in roles] == [12, 24, 12]
    sizes = Counter()
    sixes = set()
    for triple in product(*roles):
        cols = set().union(*triple)
        assert len(cols) >= 5
        # With just five columns, further panels can only reuse these
        # coefficients. Their addition cannot lower the combined gcd.
        g = gcd(*(panels[t] for t in triple))
        assert g == value(cols)
        if g == TARGET:
            sizes[len(cols)] += 1
        if len(cols) == 5:
            # If six suffice, some single further panel introduces the
            # only remaining column. It supplies the entire final gcd.
            for panel, extra in panels.items():
                union = cols.union(panel)
                if len(union) == 6 and gcd(g, extra) == TARGET:
                    sixes.add(tuple(sorted(union)))
    assert sizes == {7: 12, 8: 48, 9: 120}
    assert sixes == {(15, 41, 82, 164, 260, 410), (15, 41, 82, 260, 328, 410)}
    for example, width in [(THREE, 7), (FOUR, 6)]:
        assert len(set().union(*example)) == width
        assert gcd(*(panels[t] for t in example)) == TARGET
    assert gcd(*(panels[t] for t in FOUR[:3])) == 19 * TARGET
    assert [value(t) for t in [(41, 36, 2), (41, 36, 2, 40), (41, 36, 2, 10)]] == [195, 3, 13]
    return sizes


if __name__ == "__main__":
    counts = verify()
    print("Three-panel solutions by distinct columns", dict(sorted(counts.items())))
    report(THREE)
    report(FOUR)
    print("All possible sixth primes", *CHOICES)
