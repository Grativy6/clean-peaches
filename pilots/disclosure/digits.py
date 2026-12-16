"""Make a finite disclosure board for an intact or damaged list of sums."""
import argparse
from collections import Counter
import json

if __package__:
    from .slices import designs, prime, table
else:
    from slices import designs, prime, table


def score(row):
    return sum({1: 1, 3: -1, 5: -1}.get(x % 10, 0) for x in row) % 3


def histogram(row, q):
    c = Counter(x % q for x in row)
    return [c[i] for i in range(q)]


def board(n=6, loss=None):
    if type(n) is not int or not 3 <= n <= 12:
        raise ValueError("Choose 3 to 12 visits")
    if loss is not None and (type(loss) is not int or not 0 <= loss <= 2**n):
        raise ValueError("Loss must be a count of stored entries")
    states = []
    for label, weights in designs(n):
        original = sorted(table(weights))
        if loss is None:
            observed = [x for x in original if prime(x)]
            kind = "primes"
        else:
            start = (len(original) - loss) // 2
            observed = original[:start] + original[start + loss:]
            kind = "remaining"
        answers = {
            "design": label,
            "saved": str(score(original)),
            "recomputed": str(score(observed)),
            "split": json.dumps([histogram(original, q) for q in (2, 5)]),
            "ten": json.dumps(histogram(original, 10)),
            "seventeen": json.dumps(histogram(original, 17)),
            "square7": str(sum(x*x for x in original) % 7),
        }
        states.append({"id": label, "reading": f"{n} visits {kind} {observed}", "answers": answers})
    return {"questions": list(states[0]["answers"]), "states": states}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visits", type=int, choices=range(3, 13))
    parser.add_argument("--loss", type=int, help="Remove this many entries from the middle of the full list")
    args = parser.parse_args()
    try:
        print(json.dumps(board(args.visits, args.loss), indent=2))
    except ValueError as error:
        parser.error(str(error))
