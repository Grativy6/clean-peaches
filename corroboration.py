"""Do two reports document a second matching check? Read only declared dependencies."""
import argparse
import json
import sys

from gaps import load, name


def fields(obj, required):
    if not isinstance(obj, dict) or set(obj) != set(required.split()):
        raise ValueError(f"Expected exactly these fields: {required}")


def names(items):
    if not isinstance(items, list):
        raise ValueError("Use a list of names")
    result = {name(x) for x in items}
    if len(result) != len(items):
        raise ValueError("Repeated name")
    return result


def trace(start, parents, roots):
    """Walk all answer-bearing branches. Rejoining a finished branch is safe."""
    seen, active, missing = set(), set(), set()
    cycle = False
    stack = [(start, False)]
    while stack:
        node, leaving = stack.pop()
        if leaving:
            active.remove(node)
        elif node in active:
            cycle = True
        elif node not in seen:
            seen.add(node)
            if node in roots:
                continue
            if node not in parents:
                missing.add(node)
                continue
            active.add(node)
            stack.append((node, True))
            stack.extend((p, False) for p in parents[node])
    return seen, not cycle and not missing


def evaluate(case):
    fields(case, "id A B roots parents")
    roots = names(case["roots"])
    if not isinstance(case["parents"], dict):
        raise ValueError("Expected a map of parents")
    parents = {name(k): names(v) for k, v in case["parents"].items()}
    if roots.intersection(parents) or roots.intersection({"A", "B"}):
        raise ValueError("Use separate names for reports, copies and declared roots")
    if any(not ps for ps in parents.values()):
        raise ValueError("List at least one parent or omit the key for a gap")
    a, closed_a = trace("A", parents, roots)
    b, closed_b = trace("B", parents, roots)
    # A shared dependency already witnesses overlap, even beyond a missing link.
    overlap = "shared" if a & b else "distinct" if closed_a and closed_b else "open"
    same = name(case["A"]) == name(case["B"])
    second = "no" if not same or overlap == "shared" else "yes" if overlap == "distinct" else "open"
    return {"match": "yes" if same else "no", "overlap": overlap,
            "route": ("match-" if same else "split-") + overlap, "second": second}


def board(data):
    """Project away the raw reports and source IDs. Case IDs and the question travel."""
    fields(data, "question cases")
    question = name(data["question"])
    if not isinstance(data["cases"], list) or not data["cases"]:
        raise ValueError("Provide at least one case")
    states, ids = [], set()
    for case in data["cases"]:
        answers = evaluate(case)
        key = name(case["id"])
        if key in ids:
            raise ValueError("Repeated case")
        ids.add(key)
        states.append({"id": key, "reading": question, "answers": answers})
    return {"questions": list(states[0]["answers"]), "states": states}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="JSON cases or - for stdin")
    parser.add_argument("--board", action="store_true", help="emit a finite board as JSON")
    args = parser.parse_args()
    try:
        result = board(load(args.file))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    if args.board:
        json.dump(result, sys.stdout, indent=2)
        print()
    else:
        print(result["states"][0]["reading"])
        for state in result["states"]:
            r = state["answers"]
            print(f"{state['id']}   agree={r['match']}   sources={r['overlap']}   second={r['second']}")


if __name__ == "__main__":
    main()
