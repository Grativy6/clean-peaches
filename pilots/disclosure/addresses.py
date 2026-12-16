"""Eight worked examples for the existing disclosure reader, using integer gcds."""
import argparse
import json
from math import comb, gcd, isqrt

# First possible position, target prime, test number.
CASES = ((1,2,2),(2,3,3),(4,5,5),(7,11,11),(13,17,17),(19,23,23),
         (1,7,77),(8,11,77))
SCHEMES = {
    "greedy": ((1,3,6,12,18,28), "AABCDE", (3,5,11,17,23)),
    "swap":   ((1,2,6,12,18,28), "AAABCD", (5,11,17,23)),
}


def largest(x):
    answer = 0
    for d in range(2, isqrt(x)+1):
        while x % d == 0:
            x //= d
            answer = d
    return max(answer, x) if x > 1 else answer


def measure(scheme, s, p, g):
    if not (1 <= s <= 23 and s < p and g > 0 and g % p == 0
            and all(p % i for i in range(2, isqrt(p)+1))):
        raise ValueError("Expected a valid start, target prime and positive test multiple")
    n = p+s-1
    if gcd(g, comb(n, s-1)) != 1:
        raise ValueError("The reading immediately before the start must be 1")
    columns, letters, _ = SCHEMES[scheme]
    index = next(j for j, column in enumerate(columns) if column >= s)
    i = columns[index]
    if i >= n:
        raise ValueError("No endpoint columns")
    return i, letters[index], gcd(g, comb(n, i))


def recover(scheme, tag, reading):
    """Use only the shared plan, the tag and the returned number."""
    columns, letters, exceptions = SCHEMES[scheme]
    exception = exceptions[ord(tag)-ord("A")]
    if reading == 1:
        return exception
    factor = largest(reading)
    if tag == "A" or factor > columns[letters.index(tag)]:
        return factor
    return exception


def board(scheme):
    states = []
    for j, (s,p,g) in enumerate(CASES, start=1):
        _, tag, reading = measure(scheme, s, p, g)
        if recover(scheme, tag, reading) != p:
            raise ValueError("Returned the wrong prime")
        states.append(dict(id=f"trial-{j}", reading=str(reading),
                           answers=dict(prime=str(p), tag=tag)))
    return dict(questions=["prime","tag"], states=states)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scheme", choices=SCHEMES)
    print(json.dumps(board(parser.parse_args().scheme), indent=2))
