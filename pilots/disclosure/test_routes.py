"""Price original reports by literal withdrawal and remainder enumeration."""
from itertools import combinations, product
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
import routes

SIX = json.loads((HERE/"six-routes.json").read_bytes())


def parts(rows,k=None):
    for n in range(1+(len(rows) if k is None else min(len(rows),k))):
        yield from combinations(sorted(rows),n)


def live(rows,gone):
    return frozenset(i for i,alternatives in enumerate(rows,1)
                     if any(set(route).isdisjoint(gone) for route in alternatives))


def verdict(xs, rows, m):
    values = {xs[i-1] % m for i in rows}
    if not values:
        return "no_fit",None
    if len(values)==1:
        return "determined",values.pop()
    return "open",None


def universe(rows):
    return {x for choices in rows for route in choices for x in route}


def possible(data,k):
    v = data["values"]
    ids = set(range(1,len(v)+1))
    surviving = {live(plans,s) for plans in data["stories"].values()
                 for s in parts(universe(plans),k)}
    # No larger modulus can wrap two different readings.
    tests = range(1,max(v,default=0)+2)
    outcomes = {frozenset(mask):tuple(verdict(v,mask,m) for m in tests)
                for mask in parts(ids)}
    return [list(t) for t in parts(ids)
            if all(outcomes[s]==outcomes[s.intersection(t)] for s in surviving)]


def verify(data,k,allowed,result):
    """Check either the actual break or all the necessary sets and their price."""
    v = data["values"]
    def inspect(item):
        plans = data["stories"][item["story"]]
        gone = item["withdraw"]
        assert sorted(set(gone))==gone and universe(plans).issuperset(gone)
        assert k is None or len(gone)<=k
        assert item["modulus"]>0
        return live(plans,gone),plans
    if result["status"]=="insufficient":
        bad = result["counterexample"]
        before,plans = inspect(bad)
        after,m = before.intersection(allowed),bad["modulus"]
        assert sorted(after)==bad["surviving_selection"]
        assert verdict(v,before,m)[0]==bad["full"]
        assert verdict(v,after,m)[0]==bad["selection"]
        assert bad["selection"]!=bad["full"]
        for item in bad["witnesses"]:
            i = item["row"]
            assert i in before and item["remainder"]==v[i-1]%m
            assert set(item["route"]).isdisjoint(bad["withdraw"])
            assert any(set(route)==set(item["route"]) for route in plans[i-1])
        assert verdict(v,[r["row"] for r in bad["witnesses"]],m)==verdict(v,before,m)
        return
    required = []
    for item in result["required"]:
        before,_ = inspect(item)
        expected = {i for i in before if v[i-1] % item["modulus"]!=item["proposed_remainder"]}
        assert sorted(expected)==item["one_of"] and expected.intersection(result["rows"])
        required.append(expected)
    for mask in parts(allowed,len(result["rows"])-1):
        assert any(block.isdisjoint(mask) for block in required)


def command(*args,data=None):
    return subprocess.run([sys.executable,"-B","-S",ROOT/"routes.py",*args],
                          input=data,capture_output=True)


class TestRoutes(unittest.TestCase):
    def test_six(self):
        for story,count in (("ring",4),("triangles",5),(None,5)):
            result=routes.solve(SIX,loss=1,story=story,show=True)
            self.assertEqual(len(result["rows"]),count)
            verify(SIX,1,range(1,8),result)
        self.assertEqual(routes.solve(SIX,loss=None)["rows"],list(range(1,8)))
        failure=routes.solve(SIX,loss=1,check=[1,2,4,6],show=True)
        self.assertEqual(failure["counterexample"]["withdraw"],["D"])
        self.assertEqual(failure["counterexample"]["modulus"],2)
        verify(SIX,1,[1,2,4,6],failure)

    def test_counts_and_alternatives(self):
        data={"values":[1,1],"stories":{"separate":[[["A"]],[["B"]]],
                                         "spare":[[["A"],["B"]],[["A","B"]]]}}
        for gone in parts(["A","B"]):
            self.assertEqual(len(live(data["stories"]["separate"],gone)),
                             len(live(data["stories"]["spare"],gone)))
        self.assertEqual(routes.solve(data,loss=None,story="spare")["rows"],[1])
        self.assertEqual(routes.solve(data,loss=None,story="separate")["rows"],[1,2])
        v={"values":[1,1,0],"stories":{"plan":[[],[[]],[["A"]]]}}
        self.assertEqual(routes.solve(v,loss=None)["rows"],[2,3])
        self.assertEqual(routes.solve({"values":[0],"stories":{"none":[[]]}},loss=2)["rows"],[])
        self.assertEqual(routes.solve({"values":[],"stories":{"empty":[]}},loss=None)["rows"],[])
        # Taking one route from each history would invent a third history.
        v={"values":[2,2],"stories":{"left":[[["A"]],[]],"right":[[],[["B"]]]}}
        self.assertEqual(routes.solve(v,loss=0)["rows"],[1,2])

    def test_crossed_210(self):
        p={"values":[0,1,1],"stories":{"pair":[[[]],[["2","3"],["5","7"]],
                                                   [["2","5"],["3","7"]]]}}
        self.assertEqual(routes.solve(p,loss=1)["rows"],[1,2])
        self.assertEqual(routes.solve(p,loss=2)["rows"],[1,2,3])
        for k in (2,None):
            for take in ([1,2],[1,3]):
                fail=routes.solve(p,loss=k,check=take,show=True)
                self.assertEqual(fail["status"],"insufficient")
                verify(p,k,take,fail)

    def test_small_route_families(self):
        a,b=["A"],["B"]
        choices=[[],[[]],[a],[b],[a,b],[a+b],[a,b,a+b],[a,[],a]]
        for rows in product(choices,repeat=3):
            data={"values":[0,2,3],"stories":{"test":list(rows)}}
            for k in (0,1,2,None):
                result=routes.solve(data,loss=k,show=True)
                self.assertEqual(result["rows"],possible(data,k)[0])
                verify(data,k,[1,2,3],result)

    def test_grants_and_stories(self):
        rng=random.Random(210)
        paths=[list(x)for x in parts("ABCD")]
        for _ in range(24):
            data={"values":[rng.randrange(12) for _ in range(5)],
                  "stories":{name:[rng.sample(paths,rng.randrange(4))for _ in range(5)]
                             for name in ("x","y")}}
            for k in (0,1,2,None):
                good=possible(data,k)
                for allowed in parts(range(1,6)):
                    first=next((row for row in good if set(row).issubset(allowed)),None)
                    r=routes.solve(data,loss=k,allow=allowed,show=True)
                    self.assertEqual(r.get("rows"),first)
                    verify(data,k,allowed,r)
                    fixed=routes.solve(data,loss=k,check=allowed,show=True)
                    self.assertEqual(fixed["status"]=="sufficient",list(allowed) in good)
                    if fixed["status"]=="insufficient":
                        verify(data,k,allowed,fixed)

    def test_presence_is_separate_from_agreement(self):
        shared={"values":[2,5],"stories":{"one":[[["2","3"]],[["2","5"]]]}}
        result=routes.solve(shared,loss=1,availability=True)
        self.assertEqual(result["rows"],[1,2])
        self.assertEqual(result["availability"]["full"],
                         {"status":"can_be_empty","story":"one","withdraw":["2"]})
        for paths in product([[],[[]],[["a"]],[["b","c"]],[["a","b"],["c"]]],repeat=3):
            data={"values":[1,2,3],"stories":{"shared":list(paths)}}
            for k in (0,1,2,None):
                for chosen in ([1,2],[1,2,3]):
                    report=routes.solve(data,loss=k,check=chosen,availability=True)
                    for side,trial in [("full",[1,2,3]),("tested",chosen)]:
                        status=report["availability"][side]
                        safe=all(live(paths,gone).intersection(trial)
                                 for gone in parts(universe(paths),k))
                        self.assertEqual(status["status"]=="always_present",safe)
                        if not safe:
                            self.assertFalse(live(paths,status["withdraw"]).intersection(trial))
                            self.assertTrue(k is None or len(status["withdraw"])<=k)
        args=["-","--loss","1","--availability","--record"]
        public=json.loads(command(*args,data=json.dumps(shared).encode()).stdout)
        self.assertEqual(public["entry"]["report"]["availability"],
                         {"full":"can_be_empty","tested":"can_be_empty"})
        self.assertNotIn('"withdraw":',json.dumps(public))

    def test_same_survivors_keep_history_only_for_fixed_routes(self):
        # Three single-route reports with six different supplier effects.
        fixed = [[["A","D","E"]],[["B","D","F"]],[["C","E","F"]]]
        data = {"values":[1,1,1],"stories":{"overlap":fixed}}
        work = routes.w.Work(100000)
        _,stories = routes.parse(data,work)
        paths = routes.owners(stories["overlap"],7,work)
        compiled = routes.compact_tests("overlap",7,paths,2,work)
        self.assertEqual({r.rows for r in compiled},{1,2,4})
        for k in range(4):
            adequate=possible(data,k)
            for t in parts([1,2,3]):
                actual=routes.solve(data,loss=k,check=t,show=True)
                self.assertEqual(actual["status"]=="sufficient",list(t) in adequate)
                if list(t) not in adequate:
                    verify(data,k,t,actual)
        # The very same reports can be live with different routes intact.
        fallback={"values":[1,1,1],"stories":{"overlap":[[["A"],["B"]],*fixed[1:]]}}
        _,stories = routes.parse(fallback,work)
        paths = routes.owners(stories["overlap"],7,work)
        self.assertIsNone(routes.compact_tests("overlap",7,paths,2,work))

    def test_row_210(self):
        from math import comb
        labels=(2,3,5,7,11,13,19,23,29,41,67,103,199)
        plans=[[[str(i) for i in range(1,106) if comb(210,i)%p]] for p in labels]
        data={"values":[1]*len(plans),"stories":{"row":plans}}
        for k,price in enumerate((1,2,3,6,10,12,13)):
            solution=routes.solve(data,loss=k,show=True)
            self.assertEqual(len(solution["rows"]),price)
            verify(data,k,range(1,14),solution)

    def test_late_split(self):
        # Two perfect matchings. For fewer than n withdrawals, one of
        # the two rows already guarantees a surviving route. At n each
        # matching can be shut off while the other remains available.
        for n in (2,3,16,64):
            names = list(map(str,range(2*n)))
            pairs = [names[i:i+2] for i in range(0,2*n,2)]
            rotated = [[names[i+1],names[(i+2)%(2*n)]] for i in range(0,2*n,2)]
            data={"values":[0,1,1],"stories":{"cycle":[[[]],pairs,rotated]}}
            self.assertEqual(routes.solve(data,loss=n-1)["rows"],[1,2])
            self.assertEqual(routes.solve(data,loss=n)["rows"],[1,2,3])
            self.assertEqual(routes.solve(data,loss=None)["rows"],[1,2,3])
            result=routes.solve(data,loss=n,check=[1,2],show=True)
            self.assertEqual(len(result["counterexample"]["withdraw"]),n)
            verify(data,n,[1,2],result)

    def test_bad_input_and_local_only(self):
        data=json.dumps(SIX).encode()
        for bad in [b'{}',b'{"values":[],"stories":{}}',b'{"values":[],"values":[],"stories":{"a":[]}}',
                    b'{"values":[1],"stories":{"x":[]}}',b'{"values":[true],"stories":{"x":[[]]}}',
                    b'{"values":[0],"stories":{"x":[["A"]]}}',b'{"values":[1],"stories":{"x":[[[0]]]}}',
                    b'{"values":[0],"stories":{"x":[[["A","A"]]]}}']:
            self.assertTrue(command("-","--loss","1",data=bad).returncode)
        for opts in [[],["--loss","-1"],["--all-losses","--loss","1"],["--loss","1","--limit","3"],
                     ["--all-losses","--expect","stale"],["--loss","1","--story","missing"],
                     ["--loss","0","--check","1","1"],["--all-losses","--allow","0"],
                     ["--all-losses","--record","--show"]]:
            r=command("-",*opts,data=data)
            self.assertTrue(r.returncode)
            self.assertFalse(r.stdout)
        args=["-","--loss","1","--check","1","2","4","6"]
        record=json.loads(command(*args,"--record",data=data).stdout)
        self.assertEqual(record["entry"]["report"]["status"],"insufficient")
        for term in ("ring","triangles","input_sha256","witnesses","withdraw","route","rows"):
            self.assertNotIn(json.dumps(term)+":",json.dumps(record))
        self.assertNotIn("triangles",json.dumps(record))
        self.assertNotIn("ring",json.dumps(record))
        flags=["-","--all-losses","--json"]
        result=json.loads(command(*flags,data=data).stdout)
        self.assertEqual(result,json.loads(command(*flags,"--expect",result["input_sha256"],data=data).stdout))


if __name__=="__main__":
    unittest.main()
