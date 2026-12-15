"""A local view of the missing facts in a declared set of sufficient routes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


PROFILE = "clean-peaches.gaps/1"


def distinct(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Repeated field {key!r}")
        obj[key] = value
    return obj


def load(path):
    raw = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=distinct)


def wire(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(data):
    return "sha256:" + hashlib.sha256(wire(data).encode("utf-8")).hexdigest()


def name(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("Expected a nonempty name on one line")
    return value


def facts(values):
    if not isinstance(values, list):
        raise ValueError("Expected a list of fact names")
    return frozenset(name(v) for v in values)


def ordered(rows):
    return sorted(set(rows), key=lambda row: (len(row), sorted(row)))


def reduce_routes(routes, present):
    # Later supersets contribute no additional way to finish the same question.
    minimal = []
    for row in ordered(route - present for route in routes):
        if not any(small <= row for small in minimal):
            minimal.append(row)
    return minimal


def needed(gaps):
    return frozenset().union(*gaps)


class Map:
    """The question, scope and alternatives define the meaning of the shared names."""

    def __init__(self, data):
        if not isinstance(data, dict) or set(data) - {"question", "scope", "routes", "known", "sources"}:
            raise ValueError("Expected question, scope, routes, known and optional sources")
        self.question = name(data.get("question"))
        self.scope = name(data.get("scope"))
        if not isinstance(data.get("routes"), list):
            raise ValueError("Expected a list of alternative sets of required facts")
        self.routes = ordered(facts(route) for route in data["routes"])
        self.all_facts = needed(self.routes)
        self.subject = fingerprint({"question": self.question, "scope": self.scope,
                                    "routes": [sorted(r) for r in self.routes]})
        self.gaps = reduce_routes(self.routes, facts(data.get("known")))
        offered = data.get("sources", {})
        if not isinstance(offered, dict):
            raise ValueError("Expected source names with lists of facts they could supply")
        self.sources = {name(s): facts(values) for s, values in offered.items()}

    def packet(self):
        base = {"profile": PROFILE, "subject_sha256": self.subject,
                "needed": sorted(needed(self.gaps))}
        return {**base, "digest": fingerprint(base)}

    def add(self, packet):
        if not isinstance(packet, dict) or set(packet) != {"profile", "subject_sha256", "needed", "digest"}:
            raise ValueError("Expected a gap packet")
        if packet["profile"] != PROFILE or packet["subject_sha256"] != self.subject:
            raise ValueError("The question, scope or alternatives differ")
        if packet["digest"] != fingerprint({k: v for k, v in packet.items() if k != "digest"}):
            raise ValueError("Gap packet digest mismatch")
        other = facts(packet["needed"])
        # A representative has the same future answers. Its contents are
        # never reported as facts that were actually observed by the sender.
        if sorted(other) != packet["needed"] or needed(reduce_routes(self.routes, self.all_facts - other)) != other:
            raise ValueError("Unreachable gap packet for these alternatives")
        common = needed(self.gaps) & other
        self.gaps = reduce_routes(self.routes, self.all_facts - common)

    def describe(self):
        state = ("no_routes" if not self.gaps else
                 "covered" if not self.gaps[0] else "open")
        relevant = needed(self.gaps)
        now, later, outside = [], [], []
        for source in sorted(self.sources):
            scope = self.sources[source]
            if state == "open" and any(g <= scope for g in self.gaps):
                now.append(source)
            elif scope & relevant:
                later.append(source)
            else:
                outside.append(source)
        return {"question": self.question, "scope": self.scope, "subject_sha256": self.subject,
                "state": state, "missing_alternatives": [sorted(g) for g in self.gaps],
                "could_complete": now, "could_contribute": later, "no_effect_here": outside,
                "basis": "declared positive facts and routes", "sources_consulted": False,
                "proof_replayed": False, "authorization": "not evaluated"}


def explanation(result):
    lines = []
    if result["state"] == "covered":
        lines.append("A declared route is complete.")
    elif result["state"] == "no_routes":
        lines.append("No sufficient route was supplied. The question stays open.")
    else:
        lines.append("Missing alternatives\n"+"\n".join("  • " + " + ".join(row)
            for row in result["missing_alternatives"]))
    for key, title in (("could_complete", "Could complete a route"),
                       ("could_contribute", "Could help with other evidence"),
                       ("no_effect_here", "Would leave this result unchanged")):
        if result[key]:
            lines.append(title + "\n  " + ", ".join(result[key]))
    return "\n\n".join(lines)


def human(result):
    return "\n\n".join([result["question"], result["scope"], explanation(result)])


def chapter(result):
    entry = {"key": "gaps.current", "question": result["question"],
             "given": result["scope"] + ". Fixed positive alternatives. Later facts can only add support.",
             "answer": explanation(result),
             "limit": ("The source descriptions are possible contributions. No source was read. "
                       "Changing the alternatives or withdrawing evidence requires reopening the inputs."),
             "source": "CleanPeaches/Translation/GapMerge.lean",
             "declaration": "CleanPeaches.Gaps.possible_change",
             "also": ["CleanPeaches.Gaps.respond", "CleanPeaches.Gaps.exact_needed",
                      "CleanPeaches.Gaps.combined", "CleanPeaches.Gaps.can_finish"],
             "tags": ["missing", "route", "evidence"], "orientation": result}
    return {"chapter": "What could this source change?", "revision": 1, "entries": [entry]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", help="Local JSON or - for stdin")
    parser.add_argument("--with-packet", action="append", default=[], metavar="FILE",
                        help="Combine another view of the same question")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="Full orientation as JSON")
    mode.add_argument("--packet", action="store_true", help="Only the needed names and digests")
    mode.add_argument("--chapter", action="store_true", help="Produce a Lean PEACHES index")
    mode.add_argument("--record", action="store_true", help="One result for math_shelf.py")
    args = parser.parse_args()
    try:
        question = Map(load(args.map))
        for path in args.with_packet:
            question.add(load(path))
        result = question.describe()
        if args.packet:
            out = wire(question.packet())
        elif args.json:
            out = wire(result)
        elif args.chapter:
            out = wire(chapter(result))
        elif args.record:
            data = chapter(result)
            index = (wire(data)+"\n").encode("utf-8")
            entry = data.pop("entries")[0]
            out = wire({"profile": "clean-peaches.lookup/1", "index": "gaps.json",
                        "index_sha256": "sha256:" + hashlib.sha256(index).hexdigest(),
                        "chapter": data, "entry": entry})
        else:
            out = human(result)
        sys.stdout.buffer.write((out+"\n").encode("utf-8"))
    except (ValueError, RecursionError, OSError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
