"""Six visits, exactly seventeen lost entries. One wrong answer or one blank."""
import argparse
import json

if __package__:
    from .slices import designs, table
else:
    from slices import designs, table


def questions(x, damage):
    if type(x) is not int or not 0 <= x <= 65 or damage not in ("wrong", "blank"):
        raise ValueError("Use a grid address 0 to 65 and choose wrong or blank")
    head = [1, 16, 49, 64] if damage == "wrong" else []
    return head + [1, 64, 16, 16, 49, 49, 32, x]


def histories(x=2, damage="wrong"):
    query = questions(x, damage)
    for name, w in designs(6):
        row = sorted(table(w))
        for start in range(len(row)-17+1):
            remaining = set(row[:start] + row[start+17:])
            true = "".join("Y" if i in remaining else "N" for i in query)
            yield name, start, true, "intact"
            for pos, y in enumerate(true):
                reply = "?" if damage == "blank" else ("N" if y == "Y" else "Y")
                yield name, start, true[:pos]+reply+true[pos+1:], str(pos+1)


def board(x=2, damage="wrong"):
    header = f"Six visits, 17 consecutive losses, at most one {damage}, questions {questions(x, damage)}"
    states = []
    for name, start, slip, change in histories(x, damage):
        states.append({
            "id": f"{name}-{start}-{change}",
            "reading": f"{header}, replies {slip}",
            "answers": {"design": name, "start": str(start), "changed": change}
        })
    return {"questions": ["design", "start", "changed"], "states": states}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("last", type=int, choices=range(66), metavar="ADDRESS")
    p.add_argument("--damage", choices=("wrong", "blank"), default="wrong")
    args = p.parse_args()
    print(json.dumps(board(args.last, args.damage), separators=(",", ":")))
