"""Choose original reports when a report can need several suppliers or have fallback routes."""
import argparse
from dataclasses import dataclass
from itertools import chain
import json
from pathlib import Path
import sys

from carry import digest
from gaps import distinct, wire
from residues import summarize
from reveal import record, reject_number
import witnesses as w


def label(x):
    if not isinstance(x,str) or not x or x != x.strip() or not x.isprintable():
        raise ValueError("Use nonempty printable names without surrounding spaces")
    return x


def route_key(route):
    return (len(route), sorted(route))


def smallest(routes, work):
    """Keep the inclusion-minimal routes of the given family."""
    out = []
    for p in sorted(set(routes), key=route_key):
        work.charge(1+len(out))
        if not any(q <= p for q in out):
            out.append(p)
    return tuple(out)


def parse(data, work):
    if not isinstance(data,dict) or data.keys() != {"values","stories"}:
        raise ValueError("Expected exactly values and stories")
    values = data["values"]
    if not isinstance(values,list) or any(type(x) is not int or x<0 for x in values):
        raise ValueError("Use a list of nonnegative integers")
    if not isinstance(data["stories"],dict) or not data["stories"]:
        raise ValueError("Supply at least one story")
    stories = {}
    for name, rows in data["stories"].items():
        label(name)
        if not isinstance(rows,list) or len(rows)!=len(values):
            raise ValueError("Each story needs one route list per original row")
        work.charge(1+len(rows))
        programs = []
        for plans in rows:
            if not isinstance(plans,list):
                raise ValueError("Use a list of alternative routes at each row")
            paths = []
            for route in plans:
                if not isinstance(route,list):
                    raise ValueError("Each route lists all required suppliers together")
                work.charge(1+len(route))
                required = frozenset(label(x) for x in route)
                if len(required) != len(route):
                    raise ValueError("A supplier occurs twice in one route")
                paths.append(required)
            programs.append(smallest(paths,work))
        stories[name] = tuple(programs)
    return values,stories


def owners(plans, mask, work):
    """A route may belong to several distinct dissenting reports."""
    out = {}
    for i in w.positions(mask):
        work.charge(1+len(plans[i-1]))
        for p in plans[i-1]:
            out[p] = out.get(p,0) | (1<<(i-1))
    return out


@dataclass(frozen=True)
class Need:
    story: str
    dissent: int
    gone: frozenset
    rows: int


def live(plans, gone):
    return sum(1<<i for i,paths in enumerate(plans) if any(p.isdisjoint(gone) for p in paths))


def universal(name, mask, paths, work):
    """Remove every relevant supplier outside a minimal route p. Only
    reports with that exact route can still contradict the claim."""
    names = frozenset().union(*paths)
    for p in smallest(paths,work):
        work.charge(len(names)+1)
        yield Need(name, mask, names-p, paths[p])


def blocker(routes, avoid, k, work):
    """Find at most k names meeting all selected routes, leaving avoid intact."""
    # Names in the surviving route are unavailable for a cut. After this
    # subtraction a previously longer requirement can become the smallest.
    sets = smallest((q-avoid for q in routes),work)
    if sets and not sets[0]:
        return None
    stack = [frozenset()]
    seen = set(stack)
    while stack:
        lost = stack.pop()
        work.charge(1+len(sets))
        active = [q for q in sets if q.isdisjoint(lost)]
        left = k-len(lost)
        if len(active) <= left:
            # One more name per uncovered requirement always works.
            return lost.union(min(q) for q in active)
        if not left:
            continue
        # Any disjoint subfamily needs a different withdrawal per route.
        # This is a lower bound even if the greedy family is not largest.
        used = set()
        count = 0
        for q in active:
            if used.isdisjoint(q):
                used.update(q)
                count += 1
                if count > left:
                    break
        if count > left:
            continue
        # Every successful extension has to hit this particular live route.
        work.charge(len(active[0]))
        for x in sorted(active[0],reverse=True):
            nxt = lost | {x}
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return None


def compact_tests(name, mask, paths, loss, work):
    """Prefer a survivor scan for a small collection of fixed routes and
    many different supplier effects. Never merge states by count alone.
    With alternatives, equal live reports can still hide different routes.
    """
    if loss is None or loss < 2 or len(paths) >= (work.limit-work.used).bit_length():
        return None
    full = 0
    effects = {}
    for path,rows in paths.items():
        if full & rows:
            return None
        full |= rows
        for x in path:
            effects[x] = effects.get(x,0) | rows
    names = {effect:x for x,effect in sorted(effects.items(),reverse=True)}
    # Each fixed path is either present or absent. Bound the scan itself
    # and charge the reduction and final selection on their actual work.
    cost = (1 << len(paths)) * (1+len(names))
    if len(names) <= len(paths) or cost > work.limit-work.used:
        return None
    seen = {full:frozenset()}
    frontier = [full]
    for _ in range(loss):
        following = []
        for current in frontier:
            work.charge(1+len(names))
            for effect,x in names.items():
                after = current & ~effect
                if after and after not in seen:
                    seen[after] = seen[current] | {x}
                    following.append(after)
        frontier = following
        if not frontier:
            break
    # A nonempty subset already implies the larger requirement.
    needed = []
    for rows in sorted(seen,key=lambda x:(x.bit_count(),x)):
        work.charge(1+len(needed))
        if not any(need.rows & rows == need.rows for need in needed):
            needed.append(Need(name,mask,seen[rows],rows))
    return needed


def separate(name, mask, paths, selected, k, work):
    """A full route must survive while every selected dissenter is lost."""
    work.charge(1+len(paths))
    if all(rows & selected for rows in paths.values()):
        return None
    keep = [p for p,m in paths.items() if m & selected]
    if not keep:
        active = 0
        for rows in paths.values():
            active |= rows
        return Need(name,mask,frozenset(),active)
    if not k:
        return None
    chosen = smallest(keep,work)
    for p in smallest(paths,work):
        if paths[p] & selected:
            continue
        gone = blocker(chosen,p,k,work)
        if gone is not None:
            active = 0
            work.charge(len(paths))
            for q, rows in paths.items():
                if q.isdisjoint(gone):
                    active |= rows
            return Need(name,mask,gone,active)
    return None


def missing(tests, selected, loss, work):
    for name, mask, paths in tests:
        if loss is None:
            for need in universal(name,mask,paths,work):
                if not selected & need.rows:
                    yield need
        else:
            need = separate(name,mask,paths,selected,loss,work)
            if need is not None:
                yield need


def failure(values, plans, chosen, need, show):
    available = live(plans,need.gone)
    info = w.contrast(values,available,chosen & available)
    info.update(story=need.story,withdraw=sorted(need.gone))
    if show:
        info["witnesses"] = []
        for i in w.comparison(values,available,info["modulus"])["rows"]:
            route = next(p for p in plans[i-1] if p.isdisjoint(need.gone))
            info["witnesses"].append({"row":i,"route":sorted(route),
                                      "remainder":values[i-1] % info["modulus"]})
        info["surviving_selection"] = list(w.positions(chosen & available))
    return info


def constraint(need, values):
    """Emit a replayable local explanation. The complement of 'dissent'
    generates precisely the matching class, including the empty case."""
    matches = summarize(x for i,x in enumerate(values) if not need.dissent & (1<<i))
    if matches is None:
        modulus, remainder = 1, 1
    else:
        remainder, period = matches
        modulus = period or (max(values)+1)
    return {"story":need.story,"withdraw":sorted(need.gone),"modulus":modulus,
            "proposed_remainder":remainder,"one_of":list(w.positions(need.rows))}


def available(stories, rows, loss, work):
    """Does at least one report remain after every permitted loss?"""
    for name in sorted(stories):
        plans = stories[name]
        paths = owners(plans,rows,work)
        limit = len(paths) if loss is None else loss
        gone = blocker(paths,frozenset(),limit,work)
        if gone is not None:
            if live(plans,gone) & rows:
                raise RuntimeError("Could not reproduce the loss of all reports")
            return {"status":"can_be_empty","story":name,"withdraw":sorted(gone)}
    return {"status":"always_present"}


def solve(data, *, loss, story=None, allow=None, check=None, show=False,
          availability=False, limit=w.DEFAULT_LIMIT):
    """None means all withdrawals. With multiple stories the same original
    positions must work in each, with no exchange of routes between stories."""
    if loss is not None and (type(loss) is not int or loss<0):
        raise ValueError("Use a nonnegative loss allowance")
    if allow is not None and check is not None:
        raise ValueError("Use --check or --allow")
    work = w.Work(limit)
    values,stories = parse(data,work)
    if story is not None:
        if label(story) not in stories:
            raise ValueError("Unknown story")
        stories = {story:stories[story]}
    n = len(values)
    ids = check if check is not None else allow
    eligible = (1<<n)-1 if ids is None else w.mask_of(ids,n)
    dissent = w.constraints(values,work)
    tests = []
    compiled = []
    for name in sorted(stories):
        for mask in dissent:
            paths = owners(stories[name],mask,work)
            if not paths:
                continue
            batch = compact_tests(name,mask,paths,loss,work)
            if batch is None:
                tests.append((name,mask,paths))
            else:
                compiled.extend(batch)
    summary = {"input_sha256":digest(data),"input_count":n,"loss":loss,
               "stories":sorted(stories),"mode":"check" if check is not None else "search",
               "authorization":"not evaluated","source_verified":False,"proof_replayed":False}
    if availability:
        summary["availability"] = {"full":available(stories,(1<<n)-1,loss,work)}
    # Every stored condition is necessary. New conditions are missed by
    # the current candidate, so no unsuccessful round can repeat it.
    known = {}
    selected = eligible if check is not None else 0
    rounds = 0
    unit = w.Units(None,n,work)
    while True:
        rounds += 1
        work.charge(1)
        before = len(known)
        # Compiled tests are all met after the first optimization.
        pending = compiled if rounds==1 else ()
        for need in chain(pending,missing(tests,selected,loss,work)):
            if selected & need.rows:
                continue
            if not need.rows & eligible:
                # The whole eligible set fails, hence so does each subset.
                example = failure(values,stories[need.story],eligible,need,show)
                if availability:
                    summary["availability"]["tested"] = available(stories,eligible,loss,work)
                return dict(summary,status="insufficient",counterexample=example,
                            rounds=rounds,work=work.used)
            known.setdefault(need.rows,need)
        if len(known)==before:
            break
        if check is not None:
            raise RuntimeError("A failed check must give a concrete withdrawal")
        # Remove tests already implied by a smaller set of candidate IDs.
        minimal = []
        for m in sorted(known,key=lambda x:(x.bit_count(),x)):
            work.charge(1+len(minimal))
            if not any(r & m == r for r in minimal):
                minimal.append(m)
        selected = w.choose(eligible,[(m,1,unit) for m in minimal],work)
    if availability:
        # Equality includes empty vs nonempty for each particular loss.
        summary["availability"]["tested"] = dict(summary["availability"]["full"])
    summary.update(status="sufficient" if check is not None else "minimum",
                   rows=list(w.positions(selected)),rounds=rounds,work=work.used)
    if show and check is None:
        work.charge(n*len(known))
        summary["required"] = [constraint(need,values) for need in known.values()]
        summary["work"] = work.used
    return summary


def verdict_text(result):
    if result["status"]=="insufficient":
        bad = result["counterexample"]
        words = {"determined":"one answer","open":"several answers","no_fit":"no readings"}
        main = "This selection fails." if result["mode"]=="check" else "No eligible selection works."
        return (f"{main} Story {wire(bad['story'])}. Withdraw {wire(bad['withdraw'])}. "
                f"Modulo {bad['modulus']} the selection gives {words[bad['selection']]} "
                f"and the remaining original list gives {words[bad['full']]}.")
    histories = "1 declared history" if len(result["stories"])==1 else f"{len(result['stories'])} declared histories"
    k = result["loss"]
    bound = ("any number of losses" if k is None else "no losses" if k==0 else
             "up to 1 loss" if k==1 else f"up to {k} losses")
    return f"{result['status'].capitalize()} for {histories} with {bound} · rows {w.row_text(result['rows'])}"


def describe(result):
    text = verdict_text(result)
    if "availability" in result:
        for side, label in (("full","Originals"),("tested","Selection")):
            a = result["availability"][side]
            if a["status"] == "always_present":
                note = "at least one report survives every allowed loss."
            elif a["withdraw"]:
                note = f"no report survives in {wire(a['story'])} after losing {wire(a['withdraw'])}."
            else:
                note = f"no report is available in {wire(a['story'])} even before losses."
            text += f"\n{label} · {note}"
    return text


def chapter(result):
    public = {k:result[k] for k in ("mode","input_count","loss","status","authorization",
                                     "source_verified","proof_replayed")}
    public["story_count"] = len(result["stories"])
    if "rows" in result:
        public["selected_count"] = len(result["rows"])
    price = "any number" if public["loss"] is None else str(public["loss"])
    answer = {"minimum":"Minimum row count","sufficient":"Tested row count sufficient",
              "insufficient":"No sufficient selection within the tested rows"}[result["status"]]
    if "rows" in result:
        answer += " · " + str(len(result["rows"]))
    if "availability" in result:
        public["availability"] = {k:v["status"] for k,v in result["availability"].items()}
        if public["availability"]["tested"]=="always_present":
            answer += ". At least one report always survives in the tested rows."
        else:
            answer += ". The tested rows can all be unavailable."
    entry = {"key":"routes.check","question":"Can the same reports carry every remainder decision?",
             "source":"routes.py","tags":["routes","loss","witness"],
             "given":f"Reports {public['input_count']}. Declared histories {public['story_count']}. "
                     f"Withdrawals allowed per history, {price}.",
             "answer":answer,"report":public,
             "limit":"Counts may disclose information. Source identities, example withdrawals and "
                     "row choices stay local. Reopen the original cases to check a proposed selection."}
    return {"chapter":"Shared suppliers","revision":1,"entries":[entry]}


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("input",help="Originals and their possible routes as JSON, or - for standard input")
    bounds=p.add_mutually_exclusive_group(required=True)
    bounds.add_argument("--loss",type=int,help="Maximum number of withdrawn suppliers")
    bounds.add_argument("--all-losses",action="store_true",help="Check every set of withdrawals")
    p.add_argument("--story",help="Test this named history only. By default require every supplied history")
    group=p.add_mutually_exclusive_group()
    group.add_argument("--check",nargs="*",type=int,help="Test just these one-based IDs")
    group.add_argument("--allow",nargs="*",type=int,help="Only select from these one-based IDs")
    p.add_argument("--availability",action="store_true",help="Also test whether at least one report always survives")
    p.add_argument("--expect",help="Expected digest of the input document")
    p.add_argument("--limit",type=int,default=w.DEFAULT_LIMIT,help="Local search work limit")
    out=p.add_mutually_exclusive_group()
    for name in ("json","show","record","chapter"):
        out.add_argument("--"+name,action="store_true",help="Local JSON with evidence" if name=="show" else None)
    args=p.parse_args()
    try:
        raw=sys.stdin.buffer.read() if args.input=="-" else Path(args.input).read_bytes()
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=distinct,parse_constant=reject_number)
        if args.expect is not None and args.expect!=digest(data):
            raise ValueError("Expected a different input")
        result=solve(data,loss=args.loss,story=args.story,check=args.check,allow=args.allow,
                     show=args.show,availability=args.availability,limit=args.limit)
        if args.chapter or args.record:
            idx=chapter(result)
            text=wire(record(idx,"routes.json") if args.record else idx)
        else:
            text=wire(result) if args.json or args.show else describe(result)
        sys.stdout.buffer.write((text+"\n").encode("utf8"))
    except (ValueError,RecursionError,OSError) as exc:
        p.error(str(exc))


if __name__=="__main__":
    main()
