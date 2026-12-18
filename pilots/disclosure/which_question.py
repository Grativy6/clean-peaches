"""Which question was asked? Offline pilot for two fixed eight-reading formats.

Use exact squared values. The label is a repeated bit with one shared
substitution budget across the bits and the eight numerical slots.
"""
from argparse import ArgumentParser
from fractions import Fraction
import json

ORDER = ("AB", "AC", "AD", "BC", "BD", "CD", "P", "Q")
CHECK = (1, -1, -1, -1, -1, 1, 1, 0)
DESIGNS = (
    ("porch", (1, 2, -4, 1), (2, -4, 1, -8, 2, -4, 0, 1)),
    ("dust", (1, 7, -3, -5), (7, -3, -5, -21, -35, 15, 0, 1)),
)
RIVAL = (22, 64, 17, 54, 7, 47, 71, 797)
SAME = (24, 64, 17, 54, 7, 47, 71, 783)
TIE = (24, 62, 17, 52, 7, 45, 69, 765)


def exact(x):
    if type(x) not in (int, str, Fraction):
        raise ValueError("Use integer or rational text for a squared value")
    return Fraction(x)


def euclidean(edges):
    """All principal minors of twice the Gram matrix with D at the origin."""
    ab, ac, ad, bc, bd, cd = edges
    a, d, f = 2*ad, 2*bd, 2*cd
    b, c, e = ad+bd-ab, ad+cd-ac, bd+cd-bc
    det = a*d*f + 2*b*c*e - a*e*e - d*c*c - f*b*b
    return min(a,d,f, a*d-b*b, a*f-c*c, d*f-e*e, det) >= 0


def _candidate(raw, label, bit):
    name, delta, second = DESIGNS[bit]
    r = sum(u*x for u,x in zip(CHECK,raw))
    s = sum(u*x for u,x in zip(second,raw))
    repaired = list(raw)
    slot = None
    if r or s:
        hits = [i for i,(u,v) in enumerate(zip(CHECK,second)) if u*s == v*r]
        if len(hits) != 1:
            return None
        slot = hits[0]
        repaired[slot] -= s if slot == 7 else CHECK[slot]*r
    flips = [i for i,b in enumerate(label) if b != str(bit)]
    if len(flips) + int(slot is not None) > 1:
        return None
    if min(repaired) < 0 or not euclidean(repaired[:6]):
        return None
    return {"question":name, "difference":list(delta),
            "squares":list(map(str,repaired)),
            "changed_reading":ORDER[slot] if slot is not None else None,
            "changed_bit":flips[0]+1 if flips else None}


def inspect_packet(readings, label="", cutoff=23):
    """Keep all compatible explanations. Report only what they force."""
    raw = tuple(map(exact, readings))
    if len(raw) != 8:
        raise ValueError("Expected eight squares in AB AC AD BC BD CD P Q order")
    if not isinstance(label,str) or len(label)>3 or set(label)-set('01'):
        raise ValueError("Use zero to three bits, with 0 for porch and 1 for dust")
    cutoff = exact(cutoff)
    candidates = [c for bit in (0,1) if (c := _candidate(raw,label,bit)) is not None]
    def common(key):
        vals = [key(c) for c in candidates]
        return vals[0] if vals and all(v == vals[0] for v in vals) else None
    agreed = common(lambda c: Fraction(c["squares"][0]) <= cutoff)
    return {
        "received":list(map(str,raw)), "label":label,
        "explanations":candidates,
        "geometry":common(lambda c: c["squares"][:6]),
        "original_squares":common(lambda c: c["squares"]),
        "question":common(lambda c:c["question"]),
        "ab_squared_at_most":str(cutoff),
        "conclusion":("outside_model" if not candidates else
                      "open" if agreed is None else "yes" if agreed else "no")
    }


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("squares", nargs="*", help="Exactly eight values, or omit for the example")
    cli.add_argument("--label",default="",help="Received bits, for example 01")
    cli.add_argument("--cutoff",default="23",help="Compare AB squared with this threshold")
    args = cli.parse_args()
    try:
        result = inspect_packet(args.squares or RIVAL,args.label,args.cutoff)
    except (ValueError, ZeroDivisionError) as exc:
        cli.error(str(exc))
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
