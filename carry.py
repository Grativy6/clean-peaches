"""Carry a fixed question through unfinished histories on an integer line."""
import argparse
import json
from itertools import chain
from pathlib import Path
import re
import sys

from changes import number
from gaps import distinct, name, wire
from math_shelf import fingerprint
from reveal import record, reject_number, rows

PROFILE = "clean-peaches.line/1"


def digest(data):
    return fingerprint((wire(data) + "\n").encode("utf8"))


def point(text):
    if not isinstance(text, str) or not re.fullmatch(r"-?[0-9]+", text):
        raise ValueError("Use integer coordinates on one declared line")
    return int(text)


def offered(lo, hi):
    """Could row lo reach the endpoint of hi for at most its paid cost?"""
    return lo[0] + abs(lo[1] - hi[1]) <= hi[0]


def covers(candidates, x):
    seen = None
    for y in candidates:
        if offered(y, x):
            if y[2] == x[2] or (seen is not None and seen != y[2]):
                return True
            seen = y[2]
    return False


def trim(entries):
    """Eligibility is tested before dropping a row. Equal prices can have several minima."""
    # Descending price means that the unprocessed rows include every cheaper row.
    pending = sorted(set(entries))
    kept = []
    while pending:
        x = pending.pop()
        if not covers(chain(pending, kept), x):
            kept.append(x)
    return sorted(kept)


def step(entries, stops):
    if not stops:
        raise ValueError("A visit needs at least one permitted stop")
    # At one destination, duplicate labels are interchangeable at their lowest price.
    # Two distinct cheapest labels preserve all one-exception tests there.
    def local(z):
        prices = {}
        for paid, end, label in entries:
            cost = paid + abs(end-z)
            if label not in prices or cost < prices[label]:
                prices[label] = cost
        return sorted((c,z,a) for a,c in prices.items())[:2]
    return trim(x for z in sorted(set(stops)) for x in local(z))


def selection(board, source, target, end, spent, by=(), case=None):
    if not target or not end or not spent:
        raise ValueError("An initial board needs a question, --end and --spent")
    if len(by) != len(set(by)):
        raise ValueError("Each observed field is needed only once")
    views = {}
    chosen = None
    for key, fields, label, _ in rows(board, target, target, [*by, end, spent]):
        pat = fields[:-2]
        views.setdefault(pat, []).append((number(fields[-1]), point(fields[-2]), name(label)))
        if key == case:
            chosen = pat
    if case is None and len(views) == 1:
        chosen = next(iter(views))
    if chosen is None:
        raise ValueError("Use --case to select one observed pattern on this board")
    scope = {"target": target, "end": end, "spent": spent, "by": list(by),
             "board_sha256": source, "pattern_sha256": digest(chosen)}
    return scope, views[chosen]


def start(board, source, target, end, spent, by=(), case=None):
    scope, entries = selection(board, source, target, end, spent, by, case)
    return pack(scope, 0, digest(scope), trim(entries))


def pack(scope, visits, trace, entries, *, profile=PROFILE):
    core = {"profile": profile, "scope": scope, "visits": visits,
            "trace": trace, "rows": [list(r) for r in entries]}
    return {**core, "digest": digest(core)}


def checked_header(packet, profile):
    if (not isinstance(packet, dict) or packet.get("profile") != profile or
            set(packet) != {"profile", "scope", "visits", "trace", "rows", "digest"}):
        raise ValueError("Expected a complete continuation packet")
    scope = packet["scope"]
    if not isinstance(scope, dict) or set(scope) != {
            "target", "spent", "end", "by", "board_sha256", "pattern_sha256"}:
        raise ValueError("Incomplete scope")
    if not isinstance(scope["by"], list):
        raise ValueError("Expected a list of observed fields")
    for field in (scope["target"], scope["spent"], scope["end"], *scope["by"]):
        name(field)
    if len(scope["by"]) != len(set(scope["by"])):
        raise ValueError("Repeated observation field")
    for value in (scope["board_sha256"],scope["pattern_sha256"],packet["trace"]):
        if not isinstance(value, str) or not re.fullmatch("sha256:[0-9a-f]{64}", value):
            raise ValueError("Malformed fingerprint")
    if type(packet["visits"]) is not int or packet["visits"] < 0:
        raise ValueError("Invalid visit count")
    if packet["visits"] == 0 and packet["trace"] != digest(scope):
        raise ValueError("Invalid starting reference")
    entries = packet["rows"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing histories")
    if packet["digest"] != digest({k:v for k,v in packet.items() if k!="digest"}):
        raise ValueError("Packet digest mismatch")
    return entries


def verify(packet):
    entries = checked_header(packet, PROFILE)
    for x in entries:
        if (not isinstance(x, list) or len(x) != 3 or type(x[0]) is not int
                or x[0] < 0 or type(x[1]) is not int):
            raise ValueError("Expected paid cost, endpoint and answer in every row")
        name(x[2])
    if entries != [list(r) for r in trim(map(tuple,entries))]:
        raise ValueError("Rows are redundant or out of order")
    return packet


def advance(packet, visits):
    for options in visits:
        stops = sorted(set(options))
        if not stops or any(type(z) is not int for z in stops):
            raise ValueError("A visit needs integer stops")
        trace = digest([packet["trace"], stops])
        packet = pack(packet["scope"],packet["visits"]+1,trace,step(packet["rows"],stops))
    return packet


def report(packet, budget, show=False):
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("Use a nonnegative total budget")
    first, *rest = packet["rows"]
    diff = next((row for row in rest if row[2] != first[2]), None)
    if budget is not None and first[0] > budget:
        status = "no_fit"
    elif diff is not None and (budget is None or diff[0] <= budget):
        status = "open"
    else:
        status = "determined"
    r = {"target":packet["scope"]["target"], "visits_added":packet["visits"],
         "budget":budget, "status":status, "first_fit":first[0],
         "first_different":None if diff is None else diff[0], "retained_rows":len(packet["rows"]),
         "scope":"fixed question, integer positions, sum of absolute moves",
         "packet_sha256":packet["digest"], "proof_replayed":False,
         "authorization":"not evaluated", "source_verified":False}
    if show:
        r["rows"] = packet["rows"]
        if status == "determined":
            r["answer"] = first[2]
    return r


def describe(r):
    label = {"open":"several answers fit", "no_fit":"no history fits",
             "determined":"one answer fits"}[r["status"]]
    other = "none supplied" if r["first_different"] is None else r["first_different"]
    limit = "unlimited" if r["budget"] is None else r["budget"]
    return (f"Fixed question {wire(r['target'])} · {label} · total budget {limit}\n"
            f"Visits added {r['visits_added']} · retained rows {r['retained_rows']}\n"
            f"First fit {r['first_fit']} · first different answer {other}")


def chapter(r):
    if "rows" in r:
        raise ValueError("Export only the aggregate report")
    return {"chapter":"Which routes can we carry?", "revision":1, "entries":[{
        "key":"carry.line", "source":"carry.py", "report":r,
        "question":"Is the fixed earlier answer still determined?",
        "given":"Positions on an integer line. Charge every step to one total.",
        "answer":describe(r),
        "evidence":"Test the stored rows after the supplied visits at the stated allowance.",
        "limit":"The question, common future stops and travel law stay fixed. Counts of "
                "histories, identity links, source authenticity and authority are outside this test.",
        "tags":["travel","continuation","witness"]}]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",help="Finite board or saved packet, or - for standard input")
    p.add_argument("target",nargs="?",help="Fixed board question, omitted for a packet")
    p.add_argument("--end",help="Numeric endpoint field on the initial board")
    p.add_argument("--spent",help="Cumulative cost field on the initial board")
    p.add_argument("--by",action="append",default=[],help="Another observed field, repeatable")
    p.add_argument("--case",help="Locate one observation using its state ID")
    p.add_argument("--visit",action="append",default=[],help="Next position or comma-separated alternatives")
    p.add_argument("--budget",type=int,help="Total limit for this report only")
    p.add_argument("--expect",help="Compare the starting packet digest with a separately held value")
    p.add_argument("--show",action="store_true",help="Include retained triples and any determined answer locally")
    modes=p.add_mutually_exclusive_group()
    for flag in ("json","packet","chapter","record"):
        modes.add_argument("--"+flag,action="store_true")
    args=p.parse_args()
    try:
        raw=sys.stdin.buffer.read() if args.input=="-" else Path(args.input).read_bytes()
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=distinct,parse_constant=reject_number)
        if isinstance(data,dict) and "profile" in data:
            if any(x is not None for x in (args.target,args.end,args.spent,args.case)) or args.by:
                raise ValueError("A saved packet keeps its question and observation. Reopen the board to change them")
            state=verify(data)
        else:
            state=start(data,fingerprint(raw),args.target,args.end,args.spent,args.by,args.case)
        if args.expect is not None and state["digest"] != args.expect:
            raise ValueError("Expected a different starting packet")
        visits=[[point(z.strip()) for z in v.split(",")] for v in args.visit]
        state=advance(state,visits)
        if args.packet:
            if args.budget is not None or args.show:
                raise ValueError("Packets contain all retained answers and positions. Use --budget and --show on a report")
            out=wire(state)
        else:
            r=report(state,args.budget,args.show)
            if args.record or args.chapter:
                index=chapter(r)
                out=wire(record(index,"carry.json") if args.record else index)
            elif args.json:
                out=wire(r)
            else:
                out=describe(r)
                if args.show:
                    if "answer" in r:
                        out+="\nAnswer "+wire(r["answer"])
                    out+="\nPaid, position, answer\n"+wire(r["rows"])
                out+="\nSupplied rows only. Source and permission unchecked."
        sys.stdout.buffer.write((out+"\n").encode("utf8"))
    except (OSError,ValueError,RecursionError) as exc:
        p.error(str(exc))


if __name__=="__main__":
    main()
