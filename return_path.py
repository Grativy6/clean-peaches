"""Check what a recipient's request could tell the sender. Offline finite boards only."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys

from gaps import distinct, wire
from math_shelf import fingerprint
from reveal import answer_only_bit, record, reject_number, rows


def preview(data, target, sensitive, requests, *, visits=1, everyone=False, case=None):
    """The sender knows the target. Each question is chosen from the reading alone."""
    if type(visits) is not int or not 1 <= visits <= 1024:
        raise ValueError("Choose between 1 and 1024 visits")
    if not 1 <= len(requests) <= 2:
        raise ValueError("Choose one request field, or two for a fair local choice")
    # Validate exact labels and IDs through the same interface as the forward preview.
    entries = list(rows(data, target, sensitive, requests))
    offers, groups, prior = {}, defaultdict(set), defaultdict(set)
    states = []
    for key, (f, *choices), g, h in entries:
        opts = tuple(sorted(set(choices)))
        if offers.setdefault(f, opts) != opts:
            raise ValueError("The same retained reading selects different request laws")
        groups[f].add(g)
        prior[g].add(h)
        states.append((key, f, g, h))
    calls = [(key, f, g, h) for key, f, g, h in states if everyone or len(groups[f]) > 1]
    arrived, observed, both = defaultdict(set), defaultdict(set), defaultdict(set)
    cuts = defaultdict(dict)
    for _, f, g, h in calls:
        arrived[g].add(h)
        for q in offers[f]:
            observed[g, q].add(h)
            cuts[q][f] = groups[f]
        if len(offers[f]) == 2:
            both[g, offers[f]].add(h)
    if case is not None and not any(k == case for k, *_ in states):
        raise ValueError("Unknown case")
    result = {
        "target": target, "sensitive": sensitive, "requests": list(requests),
        "visits": visits, "policy": "all" if everyone else "unresolved only",
        "states": len(entries), "callers": len(calls), "already_known": 0,
        "by_arrival": 0, "by_request_possible": 0, "by_request_certain": 0,
        "one_bit_possible": (all(answer_only_bit(g.values()) for g in cuts.values()) if calls else None),
        "scope": "fixed declared board and source, sender knows the target, request symbols only",
        "authorization": "not evaluated", "proof_replayed": False,
    }
    if case is not None:
        result["case"] = {"calls": False}
    worst_fresh = worst_kept = None
    for key, f, g, _ in calls:
        n_before, n_called = len(prior[g]), len(arrived[g])
        opts = offers[f]
        sizes = [len(observed[g, q]) for q in opts]
        # For two fair alternatives, there are two constant transcripts.
        # Every mixed transcript admits the same set of possible sources.
        singles = sum(size == 1 for size in sizes)
        kept = Fraction(singles, len(opts))
        fresh = kept
        if len(opts) == 2:
            total = 2**visits
            unique = len(both[g, opts]) == 1
            fresh = Fraction(singles + (total-2)*unique, total)
        if n_before == 1:
            result["already_known"] += 1
        elif n_called == 1:
            result["by_arrival"] += 1
        else:
            worst_fresh = max(fresh, worst_fresh or 0)
            worst_kept = max(kept, worst_kept or 0)
            result["by_request_possible"] += fresh > 0
            result["by_request_certain"] += fresh == 1
        if key == case:
            result["case"] = {"calls": True, "prior_values": n_before, "arrival_values": n_called,
                              "identifiable_after_fresh": str(fresh), "identifiable_after_reuse": str(kept)}
    result["worst_fresh"] = None if worst_fresh is None else str(worst_fresh)
    result["worst_reuse"] = None if worst_kept is None else str(worst_kept)
    return result


def describe(r):
    if not r["callers"]:
        return "No calls under this policy. The request comparison is inapplicable."
    bits = ("A one-bit reply code exists for every request." if r["one_bit_possible"] else
            "At least one request admits no common one-bit reply code.")
    rest = "No unresolved cases remain after arrival."
    if r["worst_fresh"] is not None:
        rest = (f"Among the rest, the request can settle {r['by_request_possible']} more cases. "
                f"The largest chance at a fixed case after {r['visits']} visit(s) is "
                f"{r['worst_fresh']} with fresh choices and {r['worst_reuse']} with one choice reused.")
    return (f"{r['callers']} of {r['states']} states call. The sender already knows the other answer "
            f"for {r['already_known']} of them. Arrival alone settles {r['by_arrival']} more. "
            + rest + " " + bits)


def chapter(r, board_hash):
    if "case" in r:
        raise ValueError("Only aggregate reports can go on the shelf")
    return {"chapter": "What does the question reveal?", "revision": 1, "entries": [{
        "key": "return.preview", "source": "return_path.py", "board_sha256": board_hash,
        "question": f"Could asking for {r['target']} also reveal {r['sensitive']} to the sender?",
        "given": f"Caller policy = {r['policy']}. The sender knows the answer and sees the request.",
        "answer": describe(r), "report": r,
        "evidence": "Group by known answer and arrival, then retain only alternatives supporting every request.",
        "limit": "Conditional on the board and request law. No outside knowledge, timing, permission "
                 "or particular reply implementation was checked.", "tags": ["request", "disclosure", "retry"]
    }]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("board", help="Finite board path or - for standard input")
    p.add_argument("target", help="Answer the sender already knows and the caller needs")
    p.add_argument("--sensitive", required=True, help="Further fact the caller might reveal")
    p.add_argument("--ask", action="append", required=True, help="Request field. Supply twice for a fair choice")
    p.add_argument("--visits", type=int, default=1, help="Repeated visits of this same case (1 to 1024)")
    p.add_argument("--all", action="store_true", help="Every reading calls, including resolved readings")
    p.add_argument("--case", help="Local detail about one state ID")
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--json", action="store_true")
    modes.add_argument("--chapter", action="store_true")
    modes.add_argument("--record", action="store_true")
    args = p.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.board == "-" else Path(args.board).read_bytes()
        board = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=distinct, parse_constant=reject_number)
        r = preview(board, args.target, args.sensitive, args.ask, visits=args.visits,
                    everyone=args.all, case=args.case)
        if args.record or args.chapter:
            index = chapter(r, fingerprint(raw))
            out = wire(record(index, "return.json") if args.record else index)
        elif args.json:
            out = wire(r)
        else:
            out = (f"Sender knows {args.target} · checking {args.sensitive}\n" + describe(r) +
                   "\nDeclared cases only. Permission was not evaluated.")
            if args.case is not None:
                out += "\nSelected case " + wire(r["case"])
        sys.stdout.buffer.write((out+"\n").encode("utf8"))
    except (OSError, ValueError, RecursionError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
