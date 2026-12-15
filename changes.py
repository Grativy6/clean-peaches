"""Compare possible answers per observation, or find the first different answer."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from gaps import distinct, wire
from math_shelf import fingerprint
from reveal import record, reject_number, rows


def number(value):
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal():
        raise ValueError("Costs and limits must be nonnegative whole numbers in decimal text")
    return int(value)


def limits(items):
    result = {}
    for item in items:
        name, sep, amount = item.rpartition("=")
        if not sep or not name or name in result:
            raise ValueError("Use one --limit NAME=N per cost")
        result[name] = number(amount)
    return result


def reduce_group(entries):
    """Rows are (cost tuple, answer, witness). Keep at most two per tail of the tuple."""
    kept = defaultdict(list)
    for row in sorted(entries):
        cost, answer, _ = row
        group = kept[cost[1:]]
        if not group or (len(group) == 1 and answer != group[0][1]):
            group.append(row)
    return [row for group in kept.values() for row in group]


def within(costs, caps):
    return all(price <= cap for price, cap in zip(costs, caps, strict=True))


def window(entries, caps, show=False):
    """Only the first cost varies. Keep other limits fixed throughout this comparison."""
    if not caps:
        raise ValueError("A window needs a cost")
    candidates = sorted(row for row in reduce_group(entries) if within(row[0][1:], caps[1:]))
    # Several tiers can open on the same answer. Select the second *distinct* answer again.
    first = candidates[0] if candidates else None
    other = next((r for r in candidates[1:] if r[1] != first[1]), None)
    result = {"first_fit": first[0][0] if first else None,
              "first_different": other[0][0] if other else None}
    if show:
        result["witnesses"] = [{"costs": r[0], "answer": r[1], "state": r[2]}
                               for r in (first, other) if r is not None]
    return result


def index(board, target, by, bounds):
    population, found = defaultdict(set), {}
    samples = defaultdict(list)
    total = 0
    caps = tuple(bounds.values())
    for key, parts, value, _ in rows(board, target, target, [*by, *bounds]):
        view = parts[:1+len(by)]
        costs = tuple(number(i) for i in parts[1+len(by):])
        found[key] = view
        if costs:
            samples[view].append((costs, value, key))
        if within(costs, caps):
            population[view].add(value)
            total += 1
    counts = {"histories": total, "patterns": len(population),
              "determined": sum(len(s) == 1 for s in population.values())}
    return population, found, samples, counts


def status(values):
    return "no_fit" if not values else "determined" if len(values) == 1 else "open"


def classify(old, new):
    if not old:
        return "new_determined" if len(new) == 1 else "new_open"
    if not new:
        return "removed"
    if new == old:
        return "same_determined" if len(new) == 1 else "same_open"
    if len(old) == 1 and len(new) == 1:
        return "replaced"
    if len(old) == 1:
        return "reopened" if old < new else "replaced_by_alternatives"
    if len(new) == 1:
        return "settled" if new < old else "different_singleton"
    return "changed_open"


def analyze(board, target, by=(), *, against=None, bounds=None, case=None, show=False):
    bounds = {} if bounds is None else bounds
    if len(set(by)) != len(by) or any(type(v) is not int or v < 0 for v in bounds.values()):
        raise ValueError("Use distinct observation fields and nonnegative integer limits")
    current, keys, samples, counts = index(board, target, by, bounds)
    result = {"target": target, "by": list(by), "limits": list(bounds.items()), "current": counts,
              "scope": "supplied histories, exact labels", "authorization": "not evaluated",
              "link_verified": False, "proof_replayed": False}
    if against is not None:
        old, old_keys, _, result["baseline"] = index(against, target, by, {})
        common = old.keys() & current.keys()
        counts_by_change = Counter(classify(old.get(o), current.get(o)) for o in old.keys() | current.keys())
        result["comparison"] = {
            "common_patterns": len(common),
            "changed_answer_sets": sum(old[o] != current[o] for o in common),
            "old_exact_still_exact_same_value": counts_by_change["same_determined"],
            "new_patterns": len(current.keys()-old.keys()),
            "new_patterns_with_one_answer": counts_by_change["new_determined"],
            "removed_patterns": counts_by_change["removed"],
            "transitions": dict(counts_by_change)}
    if case is not None:
        options = {d[case] for d in ([keys] if against is None else [keys, old_keys]) if case in d}
        if len(options) != 1:
            raise ValueError("The case ID must locate one observation across the supplied boards")
        obs = options.pop()
        values = current.get(obs, set())
        detail = {"status": status(values), "distinct_answers": len(values)}
        if show:
            detail.update(observation=obs, answers=sorted(values))
        if bounds:
            detail.update(window(samples.get(obs, []), tuple(bounds.values()), show))
        if against is not None:
            before = old.get(obs, set())
            detail["baseline_status"] = status(before)
            if show:
                detail["baseline_answers"] = sorted(before)
        result["case"] = detail
    if show and against is not None and case is None:
        result["changes"] = [{"observation": o, "transition": classify(old.get(o), current.get(o)),
                              "before": sorted(old.get(o, ())), "now": sorted(current.get(o, ()))}
                             for o in sorted(old.keys() | current.keys()) if old.get(o) != current.get(o)]
    elif show and case is None:
        raise ValueError("Use --show with --case or --against")
    return result


def describe(r):
    n = r["current"]
    group = " with " + wire(r["by"]) if r["by"] else ""
    lines = [f"Question {wire(r['target'])} · grouped by the reading{group}",
             f"Matching histories {n['histories']} · observable patterns {n['patterns']} · "
             f"patterns with one answer {n['determined']}"]
    if r["limits"]:
        lines.append("Current limits " + wire(dict(r["limits"])))
    if "comparison" in r:
        m, a = r["comparison"], r["baseline"]
        lines += [f"Earlier histories {a['histories']} · earlier patterns {a['patterns']}",
                  f"Same unique answer retained for {m['old_exact_still_exact_same_value']} "
                  f"of {a['determined']} earlier exact results.",
                  f"New patterns {m['new_patterns']} · new patterns with one answer "
                  f"{m['new_patterns_with_one_answer']} · removed {m['removed_patterns']}",
                  f"Changed answer sets on shared patterns {m['changed_answer_sets']}"]
    if "case" in r:
        c = r["case"]
        state = {"no_fit":"no matching history", "determined":"one answer", "open":"open"}[c["status"]]
        lines.append(f"Selected pattern · {state} · distinct answers {c['distinct_answers']}")
        if "first_fit" in c:
            def shown(v):
                return "none in this board" if v is None else str(v)
            lines.append(f"Varying {r['limits'][0][0]} alone, first fit = {shown(c['first_fit'])}, "
                         f"first different answer = {shown(c['first_different'])}.")
        if "answers" in c:
            lines.append(wire(c))
    if "changes" in r:
        lines.append(wire(r["changes"]))
    return "\n".join(lines)


def chapter(report, sources):
    if "case" in report or "changes" in report:
        raise ValueError("Only aggregate counts can be exported to the shelf")
    entry = {"key": "changes.compare", "source": "changes.py", "board_digests": sources,
             "question": f"Which patterns determine {report['target']} on the supplied boards?",
             "given": "Group by the reading and " + wire(report["by"]) +
                      ". Limits on the current board " + wire(report["limits"]) + ".",
             "answer": describe(report), "counts": report,
             "limit": "Literal labels on the supplied histories. Units, coverage, shared meaning, "
                      "evidence for limits and authority to link visits are external premises.",
             "tags": ["comparison", "observation", "history"]}
    return {"chapter": "What changed between boards?", "revision": 1, "entries": [entry]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("board", help="Current finite board or - for standard input")
    p.add_argument("target", help="Answer to compare, for example now or then")
    p.add_argument("--by", action="append", default=[], help="Extra observed field, repeatable")
    p.add_argument("--against", type=Path, help="Baseline board, already limited")
    p.add_argument("--limit", action="append", default=[], help="NAME=N for a cost on the current board")
    p.add_argument("--case", help="Use a state ID to locate one pattern, even outside the limits")
    p.add_argument("--show", action="store_true", help="Include exact labels and selected witnesses locally")
    formats = p.add_mutually_exclusive_group()
    for flag in ("json", "chapter", "record"):
        formats.add_argument("--"+flag, action="store_true")
    args = p.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.board == "-" else Path(args.board).read_bytes()
        before = args.against.read_bytes() if args.against else None
        def parse(b):
            return json.loads(b.decode("utf-8-sig"), object_pairs_hook=distinct, parse_constant=reject_number)
        baseline = None if before is None else parse(before)
        if before is not None and not isinstance(baseline, dict):
            raise ValueError("Expected a baseline board")
        r = analyze(parse(raw), args.target, args.by, against=baseline, bounds=limits(args.limit),
                    case=args.case, show=args.show)
        if args.record or args.chapter:
            source = {"current": fingerprint(raw)}
            if before is not None:
                source["baseline"] = fingerprint(before)
            obj = chapter(r, source)
            out = wire(record(obj, "changes.json") if args.record else obj)
        else:
            out = wire(r) if args.json else describe(r) + "\nSupplied histories only. Link and authority unchecked."
        sys.stdout.buffer.write((out+"\n").encode("utf8"))
    except (OSError, ValueError, RecursionError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
