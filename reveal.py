"""Preview what another answer would settle on a finite board. Local and read-only."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from gaps import distinct, name, wire
from math_shelf import PROFILE, fingerprint


def rows(data, target, sensitive, keep):
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        raise ValueError("Expected a board with questions")
    questions = {name(q) for q in data["questions"]}
    if len(questions) != len(data["questions"]):
        raise ValueError("Repeated question")
    if set((target, sensitive, *keep)) - questions:
        raise ValueError("Choose questions on this board")
    if not isinstance(data.get("states"), list) or not data["states"]:
        raise ValueError("Expected at least one state")
    seen = set()
    for state in data["states"]:
        if not isinstance(state, dict) or not isinstance(state.get("answers"), dict):
            raise ValueError("Expected a state with answers")
        key = name(state.get("id"))
        if key in seen:
            raise ValueError("Repeated state")
        seen.add(key)
        ans = state["answers"]

        def label(q):
            if not isinstance(ans.get(q), str) or not ans[q].strip():
                raise ValueError("A selected answer is missing or lacks an exact text label")
            return ans[q]

        f = (name(state.get("reading")), *(label(q) for q in keep))
        yield key, f, label(target), label(sensitive)


def answer_only_bit(groups):
    """Can one fixed bit per answer serve all readings on this board?"""
    neighbors = defaultdict(set)
    for group in groups:
        if len(group) > 2:
            return False
        if len(group) == 2:
            left, right = group
            neighbors[left].add(right)
            neighbors[right].add(left)
    # At each tie the bits must be opposite. Propagate along every component.
    colors = {}
    for root in neighbors:
        if root in colors:
            continue
        colors[root] = False
        todo = [root]
        while todo:
            here = todo.pop()
            for other in neighbors[here]:
                if other in colors:
                    if colors[other] == colors[here]:
                        return False
                else:
                    colors[other] = not colors[here]
                    todo.append(other)
    return True


def analyze(data, target, sensitive, keep=(), case=None):
    """Classify exact determination. Do not emit any source labels or state IDs."""
    keep = sorted(set(keep))
    before, alone, joint, targets = (defaultdict(set) for _ in range(4))
    sizes = Counter()
    base_sizes, unlinked = Counter(), defaultdict(set)
    entries = list(rows(data, target, sensitive, keep))
    for _, f, g, h in entries:
        before[f].add(h)
        alone[g].add(h)
        joint[f, g].add(h)
        targets[f].add(g)
        sizes[f] += 1
        if keep:
            base_sizes[f[0]] += 1
            unlinked[f[0], g].add(h)
    counts = Counter()
    selected = None
    for key, f, g, _ in entries:
        old, own, new = len(before[f]), len(alone[g]), len(joint[f, g])
        if old == 1:
            status = "already_known"
        elif new == 1:
            status = "newly_determined"
            if own > 1:
                counts["only_together"] += 1
        else:
            status = "still_open"
            if new < old:
                counts["narrowed_open"] += 1
        counts[status] += 1
        if keep:
            separate = len(unlinked[f[0], g])
            if new == 1 and separate > 1:
                counts["needs_link"] += 1
                counts["new_needs_link"] += status == "newly_determined"
        if case == key:
            selected = {"cases_at_reading": sizes[f], "possible_answers": len(targets[f]),
                        "before": old, "answer_alone": own, "together": new, "status": status}
            if keep:
                selected["separate_sources"] = separate
    if case is not None and selected is None:
        raise ValueError("Unknown case on this board")
    width = max(map(len, targets.values()))
    result = {"target": target, "sensitive": sensitive, "kept_with_reading": keep,
              "states": len(entries), "fixed_width_bits": (width-1).bit_length(),
              "answer_only_one_bit_suffices": answer_only_bit(targets.values()),
              "already_known": counts["already_known"], "newly_determined": counts["newly_determined"],
              "only_together": counts["only_together"], "still_open": counts["still_open"],
              "narrowed_open": counts["narrowed_open"], "scope": "declared states only",
              "authorization": "not evaluated", "proof_replayed": False}
    if keep:
        # For a matching base reading every current candidate can be paired with
        # the same earlier source. No quadratic cross product is needed.
        result["link_comparison"] = {
            "assumed": "kept answers and proposed answer concern one state",
            "alternative": "all ordered state pairs with the same base reading",
            "possible_pairs": sum(n*n for n in base_sizes.values()),
            "determinations_requiring_link": counts["needs_link"],
            "new_determinations_requiring_link": counts["new_needs_link"],
            "link_verified": False}
    if selected is not None:
        result["case"] = selected
    return result


def describe(r):
    width = r["fixed_width_bits"]
    sender = ""
    if width == 1:
        sender = (" The encoder can choose this bit from the answer alone."
                  if r["answer_only_one_bit_suffices"] else
                  " One bit fails if the encoder sees only the answer.")
    link = ""
    if "link_comparison" in r:
        c = r["link_comparison"]
        link = (f" Kept answers {wire(r['kept_with_reading'])} assume a common state. "
                f"{c['new_determinations_requiring_link']} of the new determinations need that link. "
                f"{c['determinations_requiring_link']} in total would be open if only the original "
                "reading matched. The link was not checked.")
    return (f"Of {r['states']} states, {r['already_known']} already determine the other answer. "
            f"Sharing the requested answer settles it in {r['newly_determined']} more. "
            f"In {r['only_together']} of those it takes both the earlier reading and the answer. "
            f"It stays open in {r['still_open']} states, including {r['narrowed_open']} narrowed cases. "
            f"Minimum extra bits when the encoder knows the reading = {width}.{sender}{link}")


def chapter(report, board_hash):
    if "case" in report:
        raise ValueError("Only aggregate reports can be exported as shelf entries")
    return {"chapter": "What else does an answer give away?", "revision": 1, "entries": [{
        "key": "disclosure.preview",
        "question": f"What does sharing {report['target']} settle about {report['sensitive']}?",
        "given": "The observer has the reading and these answers " + wire(report["kept_with_reading"]),
        "answer": describe(report), "report": report, "board_sha256": board_hash,
        "source": "reveal.py",
        "evidence": "Compare distinct values before and after the answer. Test a common one-bit "
                    "code by assigning opposite bits at every tie.",
        "limit": "Exact inference within the supplied states. Other knowledge or an extra field "
                 "can disclose more. No permission check or probability estimate.",
        "tags": ["disclosure", "reading", "finite"]
    }]}


def record(index, filename="disclosure.json"):
    return {"profile": PROFILE, "index": filename,
            "index_sha256": fingerprint((wire(index)+"\n").encode("utf8")),
            "chapter": {k: v for k, v in index.items() if k != "entries"},
            "entry": index["entries"][0]}


def reject_number(_):
    raise ValueError("Nonfinite number in the supplied board")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("board", help="Finite Lean PEACHES board or - for standard input")
    p.add_argument("target", help="Question the recipient could learn")
    p.add_argument("--sensitive", required=True, help="Other question to check for disclosure")
    p.add_argument("--keep", action="append", default=[], help="Answer already kept with the reading")
    p.add_argument("--case", help="Also show compatible counts for one state ID, local views only")
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--json", action="store_true", help="Local counts and scope")
    modes.add_argument("--record", action="store_true", help="Aggregate shelf record with board digest")
    modes.add_argument("--chapter", action="store_true", help="Aggregate chapter for the Rust reader")
    args = p.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.board == "-" else Path(args.board).read_bytes()
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=distinct, parse_constant=reject_number)
        r = analyze(data, args.target, args.sensitive, args.keep, args.case)
        if args.record or args.chapter:
            index = chapter(r, fingerprint(raw))
            out = wire(record(index) if args.record else index)
        elif args.json:
            out = wire(r)
        else:
            out = (f"Sharing {r['target']} · checking {r['sensitive']}\n" + describe(r) +
                   "\nDeclared cases only. Permission was not evaluated.")
            if "case" in r:
                c = r["case"]
                out += (f"\nHere {c['cases_at_reading']} states fit the reading, with "
                        f"{c['possible_answers']} possible requested answers.\n"
                        f"Other answers possible with the reading alone = {c['before']}, "
                        f"with the answer alone = {c['answer_alone']}, together = {c['together']}.")
                if "separate_sources" in c:
                    out += f" Without a shared state = {c['separate_sources']}."
        sys.stdout.buffer.write((out + "\n").encode("utf8"))
    except (OSError, ValueError, RecursionError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
