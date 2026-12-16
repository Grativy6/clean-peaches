"""Generate the three slice designs on a small grid for the disclosure reader."""
import argparse
import json
from math import isqrt


def prime(x):
    return x >= 2 and all(x % p for p in range(2, isqrt(x)+1))


def designs(n):
    if n < 3:
        raise ValueError("Three distinct designs require at least three slices")
    base = [2**i for i in range(n)]
    yield "A", [2, 3, *base[2:]]
    yield "B", [*base[:-2], base[-2]+1, base[-1]+1]
    yield "C", [*base[:-1], base[-1]+2]


def table(weights):
    sums = {0: ()}
    for weight in weights:
        extra = {x+weight: chosen+(weight,) for x,chosen in sums.items()}
        if sums.keys() & extra.keys():
            raise ValueError("Distinct subsets gave the same sum")
        sums.update(extra)
    return sums


def board(n, report="primes"):
    if report not in ("primes", "all"):
        raise ValueError("Choose primes or all")
    states = []
    for key, weights in designs(n):
        sums = table(weights)
        readings = sorted(v for v in sums if report == "all" or prime(v))
        ordered = all(x > sum(weights[:j]) for j,x in enumerate(weights))
        states.append({
            "id": key,
            "reading": f"{n} slices, total {sum(weights)}, {report} " + ",".join(map(str,readings)),
            "answers": {"design": key, "ordered": "yes" if ordered else "no",
                        "origin": "+".join(map(str,sums[17])) if 17 in sums else "absent"},
        })
    return {"questions": ["design", "ordered", "origin"], "states": states}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slices", type=int, choices=range(3, 11))
    parser.add_argument("--report", choices=("primes", "all"), default="primes")
    args = parser.parse_args()
    print(json.dumps(board(args.slices,args.report), indent=2))
