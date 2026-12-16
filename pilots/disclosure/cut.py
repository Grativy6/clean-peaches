"""Small disclosure board. Keep the answers and ask what sharing the loss count reveals."""
import argparse
import json

if __package__:
    from .slices import designs, table
else:
    from slices import designs, table


def board(n=6, original=False):
    if type(n) is not int or not 4 <= n <= 8:
        raise ValueError("Choose 4 to 8 visits")
    m = 2**(n-2)
    q = [1, m, 3*m+1, 4*m if original else 2*m+1]
    states = []
    for name, weights in designs(n):
        entries = sorted(table(weights))
        for length in range(m, m+3):
            for start in range(len(entries)-length+1):
                end = start + length
                survivors = set(entries[:start] + entries[end:])
                word = "".join("Y" if x in survivors else "N" for x in q)
                states.append({
                    "id": f"{name}-{length}-{start}",
                    "reading": f"{n} visits, ordered questions {q}, replies {word}",
                    "answers": {"design": name, "length": str(length), "start": str(start)}
                })
    return {"questions": ["design", "length", "start"], "states": states}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("visits", type=int, choices=range(4, 9), nargs="?", default=6)
    p.add_argument("--original", action="store_true", help="Keep the outer question")
    args = p.parse_args()
    print(json.dumps(board(args.visits, args.original), indent=2))
