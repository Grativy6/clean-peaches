"""Recover which names occur in supplied batches, including zero net changes.

Names are literal labels in one scope. The two lists record opposite kinds of
mark. Merging adds signed counts and unions the sets of names. Neither a count
nor a label certifies chronology, origin, independence or authorization.
"""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import sys

from gaps import distinct, name, wire


def digest(obj):
    return "sha256:" + hashlib.sha256(wire(obj).encode("utf8")).hexdigest()


def load(path):
    return json.loads(path.read_bytes().decode("utf-8-sig"), object_pairs_hook=distinct)


def names(seq):
    if not isinstance(seq, list):
        raise ValueError("Expected a list of names")
    return [name(x) for x in seq]


class Marks:
    """The reduced counts and exactly those names missing from the net."""

    def __init__(self, scope, net, hidden):
        self.scope = name(scope)
        if not isinstance(net, dict) or any(type(v) is not int or v == 0 for v in net.values()):
            raise ValueError("Net counts must be nonzero integers")
        self.net = {name(k):v for k,v in sorted(net.items())}
        labels = names(hidden)
        if len(set(labels)) != len(labels) or set(labels).intersection(net):
            raise ValueError("Hidden names must be distinct and absent from the net")
        self.hidden = sorted(labels)

    @classmethod
    def from_counts(cls, scope, counts, used):
        net = {k:v for k,v in counts.items() if v}
        return cls(scope,net,sorted(used - net.keys()))

    @classmethod
    def read(cls, obj):
        if not isinstance(obj, dict):
            raise ValueError("Expected a batch or a packet")
        if set(obj) == {"scope","added","removed"}:
            plus,minus = names(obj["added"]),names(obj["removed"])
            counts = Counter(plus)
            counts.subtract(minus)
            return cls.from_counts(obj["scope"],counts,set(plus) | set(minus))
        if set(obj) != {"profile","scope","net","hidden","digest"} or obj["profile"] != "clean-peaches.marks/1":
            raise ValueError("Expected scope, added and removed, or a complete marks packet")
        result = cls(obj["scope"],obj["net"],obj["hidden"])
        if obj != result.packet():
            raise ValueError("Packet digest or canonical order mismatch")
        return result

    @property
    def used(self):
        return sorted(set(self.net) | set(self.hidden))

    def packet(self):
        base = {"profile":"clean-peaches.marks/1", "scope":self.scope,
                "net":self.net.copy(), "hidden":self.hidden.copy()}
        return {**base, "digest":digest(base)}

    def combine(self, other):
        if other.scope != self.scope:
            raise ValueError("Scopes differ. Reopen the batch definitions before combining.")
        total = Counter(self.net)
        total.update(other.net)
        return Marks.from_counts(self.scope,total,set(self.used) | set(other.used))

    def report(self):
        return {"scope":self.scope,"net":self.net.copy(),"hidden":self.hidden.copy(),
                "used":self.used,"basis":"supplied marks only","order":"not retained",
                "independent_sources":"not evaluated","authorization":"not evaluated"}

    def chapter(self):
        shown = lambda obj: wire(obj)
        entry = {
            "key":"marks.used",
            "question":"Which names occurred in the supplied batches, including canceled pairs?",
            "given":"Scope " + shown(self.scope) + ". Each input contributes once per occurrence.",
            "answer":"Recorded names " + shown(self.used) + ". Net changes " + shown(self.net)
                     + ". Names missing from the net " + shown(self.hidden) + ".",
            "limit":"Absence from these inputs says nothing about other records. Order, multiplicity of "
                    "canceled pairs, source independence and permission cannot be inferred.",
            "source":"marks.py",
            "packet":self.packet(),
            "evidence":"Count additions and removals per name. Retain each name with net zero "
                       "if it appeared. This computes a report from supplied data.",
            "tags":["presence","names","cancellation","trace"],
        }
        return {"chapter":"Which names disappeared?", "revision":1, "entries":[entry]}

    def record(self):
        index = self.chapter()
        raw = (wire(index)+"\n").encode("utf8")
        return {"profile":"clean-peaches.lookup/1","index":"marks.json",
                "index_sha256":"sha256:"+hashlib.sha256(raw).hexdigest(),
                "chapter":{k:v for k,v in index.items() if k!="entries"},
                "entry":index["entries"][0]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",nargs="+",type=Path,help="Local batches or saved packets in one scope")
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--json",action="store_true",help="Report and limitations")
    modes.add_argument("--packet",action="store_true",help="Mergeable record of counts and hidden names")
    modes.add_argument("--chapter",action="store_true",help="Index for Lean PEACHES")
    modes.add_argument("--record",action="store_true",help="One lookup for math_shelf.py")
    args=p.parse_args()
    try:
        state=Marks.read(load(args.inputs[0]))
        for path in args.inputs[1:]:
            state=state.combine(Marks.read(load(path)))
        if args.json:
            out=wire(state.report())
        elif args.packet:
            out=wire(state.packet())
        elif args.chapter:
            out=wire(state.chapter())
        elif args.record:
            out=wire(state.record())
        else:
            out="\n".join(("Scope  "+wire(state.scope), "Recorded  "+wire(state.used),
                           "Net changes  "+wire(state.net), "Missing from the net  "+wire(state.hidden),
                           "Order is unavailable. Permission and independent origin were not checked."))
        sys.stdout.buffer.write((out+"\n").encode("utf8"))
    except (OSError,ValueError,RecursionError) as exc:
        p.error(str(exc))


if __name__=="__main__":
    main()
