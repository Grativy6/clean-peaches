"""Choose a remainder question now or after a later visit. All arithmetic is local."""
import argparse
import json
from math import gcd
from pathlib import Path
import sys

from carry import checked_header, digest, pack, point, selection
from changes import number
from gaps import distinct, wire
from math_shelf import fingerprint
from reveal import record, reject_number

PROFILE = "clean-peaches.remainders/1"


def merge(x, y):
    """A pair is (base, period). Period zero records one exact number."""
    if x is None:
        return y
    if y is None:
        return x
    a, g = x
    b, h = y
    period = gcd(g, h, abs(a-b))
    return (a % period if period else a, period)


def summarize(values):
    result = None
    for x in values:
        if type(x) is not int or x < 0:
            raise ValueError("Expected nonnegative integer values")
        result = merge(result, (x, 0))
    return result


def read(entries, budget=None, destination=None):
    result = None
    for fee, stop, a, g in entries:
        cost = fee if destination is None else fee + abs(destination-stop)
        if budget is None or cost <= budget:
            result = merge(result, (a, g))
    return result


def compact(entries):
    """Emit one cumulative class at each endpoint and cost where the verdict changes."""
    groups = {}
    for fee, stop, base, period in entries:
        groups[fee,stop] = merge(groups.get((fee,stop)), (base,period))
    kept = []
    for (fee,stop), current in sorted(groups.items()):
        prior = read(kept,fee,stop)
        updated = merge(prior,current)
        if updated != prior:
            kept.append((fee,stop,*updated))
    return kept


def start(board, source, target, end, spent, by=(), case=None):
    scope, rows = selection(board, source, target, end, spent, by, case)
    entries = compact((cost, z, number(value), 0) for cost,z,value in rows)
    return pack(scope, 0, digest(scope), entries, profile=PROFILE)


def verify(packet):
    entries = checked_header(packet, PROFILE)
    for row in entries:
        if (not isinstance(row,list) or len(row)!=4 or any(type(x) is not int for x in row)
                or min(row[0], row[2], row[3]) < 0 or (row[3] and row[2] >= row[3])):
            raise ValueError("Expected price, endpoint, normalized base and period")
    if entries != [list(r) for r in compact(entries)]:
        raise ValueError("Expected ordered cumulative changes without redundant rows")
    return packet


def advance(packet, visits):
    for options in visits:
        stops = sorted(set(options))
        if not stops or any(type(z) is not int for z in stops):
            raise ValueError("Each visit needs integer positions")
        entries = compact((fee+abs(z-end), z, a, g)
                          for fee,end,a,g in packet["rows"] for z in stops)
        packet = pack(packet["scope"], packet["visits"]+1,
                      digest([packet["trace"], stops]), entries, profile=PROFILE)
    return packet


def transform(pair, affine=None, cycle=None):
    if affine is not None and cycle is not None:
        raise ValueError("Select one transformation")
    if affine is not None:
        if len(affine)!=2 or any(type(v) is not int or v < 0 for v in affine):
            raise ValueError("Use a nonnegative multiplier and offset")
        def apply(x):
            return affine[0]*x + affine[1]
    elif cycle is not None:
        if (len(cycle)!=4 or any(type(v) is not int or v < 0 for v in cycle)
                or len({abs(cycle[i]-cycle[i-1]) for i in range(4)}) != 1):
            raise ValueError("The four nonnegative values need equal absolute steps, including wraparound")
        def apply(x):
            return cycle[x%4]
    else:
        return pair
    if pair is None:
        return None
    a,g = pair
    # The two arithmetic representatives need not be actual sources.
    return summarize([apply(a),apply(a+g)])


def verdict(pair, modulus):
    if type(modulus) is not int or modulus <= 0:
        raise ValueError("Use positive integer moduli")
    if pair is None:
        return {"modulus":modulus, "status":"no_fit"}
    a, g = pair
    if g % modulus:
        return {"modulus":modulus, "status":"open"}
    return {"modulus":modulus, "status":"determined", "remainder":a % modulus}


def report(pair, moduli, affine=None, cycle=None, *, show=False):
    out = transform(pair,affine,cycle)
    if not moduli:
        raise ValueError("Select at least one modulus")
    r = {"results":[verdict(out,m) for m in moduli],
         "affine":affine, "cycle":cycle, "authorization":"not evaluated",
         "proof_replayed":False, "source_verified":False}
    if show:
        r["summary"] = None if out is None else {"base":out[0], "period":out[1]}
    return r


def describe(r):
    lines = []
    for item in r["results"]:
        status = item["status"]
        text = ("remainder " + str(item["remainder"]) if "remainder" in item else
                "one remainder" if status=="determined" else
                "no history fits" if status=="no_fit" else "open")
        lines.append(f"Modulo {item['modulus']} · {text}")
    if r.get("summary") is not None:
        lines.append("Calculated base and period " + wire(r["summary"]))
    return "\n".join(lines)


def chapter(r):
    if "summary" in r:
        raise ValueError("Only verdicts without the summary can go on the shelf")
    public = dict(r,results=[{"modulus":v["modulus"],"status":v["status"]} for v in r["results"]])
    entry = {"key":"remainders.check", "source":"residues.py", "report":public,
             "question":"Which requested moduli have one possible remainder?",
             "given":"Supplied natural values or the named integer-line packet. Query settings appear in the report.",
             "answer":describe(public), "limit":"No actual remainder or candidate list included. Counts, "
             "digests, field names and settings can still reveal information. No authority was checked.",
             "tags":["modulus","remainder","continuation"]}
    return {"chapter":"Choose the modulus later","revision":1,"entries":[entry]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",nargs="?",help="Board or saved packet path, or - for standard input")
    p.add_argument("target",nargs="?",help="Original field with nonnegative decimal values")
    p.add_argument("--values",nargs="+",type=int,help="Direct list for a one-time comparison")
    p.add_argument("--end",help="Signed integer position field")
    p.add_argument("--spent",help="Distance already paid")
    p.add_argument("--by",action="append",default=[],help="Extra observation field, repeatable")
    p.add_argument("--case",help="Select a reading by one state ID")
    p.add_argument("--visit",action="append",default=[],help="Next position or comma-separated alternatives")
    p.add_argument("--expect",help="Digest of the starting packet from an independent reference")
    p.add_argument("--budget",type=int,help="One total allowance, after all visits")
    p.add_argument("--mod",type=int,nargs="+",help="One or more positive moduli to check")
    rule=p.add_mutually_exclusive_group()
    rule.add_argument("--affine",type=int,nargs=2,metavar=("A","B"),help="Ask about A*x+B")
    rule.add_argument("--cycle",type=int,nargs=4,help="Four equal-step outputs beginning at input zero")
    p.add_argument("--show",action="store_true",help="Also print the local summary")
    formats=p.add_mutually_exclusive_group()
    for flag in ("json","packet","chapter","record"):
        formats.add_argument("--"+flag,action="store_true")
    a=p.parse_args()
    try:
        if a.budget is not None and a.budget < 0:
            raise ValueError("Use a nonnegative budget")
        selection_args=any(x is not None for x in (a.target,a.end,a.spent,a.case)) or a.by
        if a.values is not None:
            if (a.input is not None or selection_args or a.budget is not None or a.visit
                    or a.expect is not None or a.packet):
                raise ValueError("Use --values for a standalone query, without board or travel options")
            pair=summarize(a.values)
            basis={"values_sha256":digest(a.values)}
        else:
            if a.input is None:
                raise ValueError("Supply a board, a packet or --values")
            raw=sys.stdin.buffer.read() if a.input=="-" else Path(a.input).read_bytes()
            data=json.loads(raw.decode("utf-8-sig"), object_pairs_hook=distinct, parse_constant=reject_number)
            if isinstance(data,dict) and "profile" in data:
                if data["profile"]!=PROFILE:
                    raise ValueError("Reopen the original board. A fixed-answer packet cannot supply new remainder questions")
                if selection_args:
                    raise ValueError("The original numeric target and reading stay fixed in this packet")
                state=verify(data)
            else:
                state=start(data,fingerprint(raw),a.target,a.end,a.spent,a.by,a.case)
            if a.expect is not None and state["digest"]!=a.expect:
                raise ValueError("Expected a different starting packet")
            visits=[[point(z.strip()) for z in v.split(",")] for v in a.visit]
            state=advance(state,visits)
            if a.packet:
                if any(v is not None for v in (a.mod,a.affine,a.cycle,a.budget)) or a.show:
                    raise ValueError("Packets preserve all remainders. Use query options on a report")
                sys.stdout.buffer.write((wire(state)+"\n").encode("utf8"))
                return
            pair=read(state["rows"],a.budget)
            basis={"packet_sha256":state["digest"], "target":state["scope"]["target"],
                   "budget":a.budget,"visits_added":state["visits"]}
        result={**basis,**report(pair,a.mod,a.affine,a.cycle,show=a.show)}
        if a.chapter or a.record:
            index=chapter(result)
            out=wire(record(index,"residues.json") if a.record else index)
        else:
            out=wire(result) if a.json else describe(result)
        sys.stdout.buffer.write((out+"\n").encode("utf8"))
    except (OSError,ValueError,RecursionError) as exc:
        p.error(str(exc))


if __name__=="__main__":
    main()
