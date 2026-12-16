"""Check a joint choice by listing actual compatible partitions and withdrawals."""
from itertools import combinations, product
from pathlib import Path
import json
import sys
import unittest

from test_witnesses import direct, subsets, check_cli

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import witnesses as w


def compatible(model, fine, broad):
    return all((fine[i]!=fine[j] or model[i]==model[j]) and
               (model[i]!=model[j] or broad[i]==broad[j])
               for i,j in combinations(range(len(model)),2))


def partitions(n):
    """Each unlabeled partition appears once, in first-appearance order."""
    if not n:
        yield ()
        return
    for prefix in partitions(n-1):
        for name in range(max(prefix,default=-1)+2):
            yield prefix+(name,)


def compare(data, line, fine, broad, k):
    n = len(data)
    vals = [x[2] for x in data] if line else data
    all_ids = frozenset(range(1,n+1))
    selections = list(subsets(all_ids))
    mods = range(1,max(vals,default=0)+2)
    # For a destination beyond either extreme all costs shift equally.
    observations = {all_ids}
    if line:
        for z in range(min(r[1] for r in data)-1,max(r[1] for r in data)+2):
            costs = [c+abs(a-z) for c,a,_ in data]
            for b in range(max(costs)+1):
                observations.add(frozenset(i for i,c in enumerate(costs,1) if c<=b))
    records = {frozenset(t):[direct(vals,t,m) for m in mods] for t in selections}
    models = [p for p in partitions(n) if compatible(p,fine,broad)]
    assert models
    live = {}
    for names in models:
        for gone in subsets(set(names),k):
            lost = {i for i,name in enumerate(names,1) if name in gone}
            for view in observations:
                after = view-lost
                live[after] = min(live.get(after,n+1),len(gone))
    feasible = [t for t in selections if all(records[a]==records[a.intersection(t)] for a in live)]
    for option in selections:
        proper = next((t for t in feasible if set(t).issubset(option)),None)
        args = dict(loss=k,line=line,sources=fine,may_share=broad)
        result = w.solve(data,allow=option,**args)
        fixed = w.solve(data,check=option,**args)
        if proper is not None:
            assert tuple(result["rows"]) == proper,(result,proper)
            assert fixed["status"] == "sufficient"
            continue
        assert result["status"] == fixed["status"] == "insufficient"
        bad = result["counterexample"]
        model = bad["possible_sources"]
        assert len(model)==n and compatible(model,fine,broad)
        drops = set(bad["withdraw"])
        assert len(drops)==min(cost for a,cost in live.items() if records[a]!=records[a.intersection(option)])
        left = {i for i,name in enumerate(model,1) if name not in drops}
        if line:
            left &= {i for i,(c,z,_) in enumerate(data,1)
                     if c+abs(z-bad["destination"])<=bad["budget"]}
        assert bad["full"] == direct(vals,left,bad["modulus"])[0]
        assert bad["selection"] == direct(vals,left.intersection(option),bad["modulus"])[0]
        assert bad["full"]!=bad["selection"]


class Uncertain(unittest.TestCase):
    def test_which_four(self):
        cards = [0,0,1,1,3]
        parent = [1,1,2,3,4]
        self.assertEqual(w.solve(cards,1)["rows"],[1,2,3,4])
        self.assertEqual(w.solve(cards,1,sources=parent)["rows"],[1,3,4,5])
        self.assertEqual(w.solve(cards,1,may_share=parent)["rows"],[1,2,3,4,5])
        for trial,m in [([1,2,3,4],3),([1,3,4,5],2)]:
            out = w.solve(cards,1,check=trial,may_share=parent)
            e = out["counterexample"]
            self.assertEqual(e["modulus"],m)
            self.assertEqual(w.solve(cards,1,check=trial,sources=e["possible_sources"])["status"],
                             "insufficient")
        self.assertEqual(w.solve([0,0],1,sources=[9,9],may_share=[7,7])["rows"],[1])
        self.assertEqual(w.solve([0,0],1,may_share=[7,7])["rows"],[1,2])

    def test_known_price_four(self):
        for n in range(2,8):
            data = [0,0]+[1]*n
            all_selections = []
            for tail in product([2,3],repeat=n-1):
                if 3 not in tail:
                    continue
                labels = [0,1,2,*tail]
                self.assertEqual(len(w.solve(data,1,sources=labels)["rows"]),4)
                all_selections.append(set(w.solve(data,1,sources=labels)["rows"]))
            # May-share allows one supplier or more. The two-supplier
            # subfamily already forces every row, as shown in Four.lean.
            self.assertEqual(len(all_selections),2**(n-1)-1)
            self.assertEqual(len(w.solve(data,1,may_share=[0,1]+[2]*n)["rows"]),n+2)

    def test_all_groupings(self):
        for data,line in [([0,0,1,1,3],False),([5,5,2,5,8],False),([2,2,2,2,2],False),
                          ([[0,-1,1],[1,0,2],[1,0,3],[1,0,4],[2,1,2]],True),
                          ([[1,3,4],[1,3,2],[1,3,4],[3,1,6],[3,1,2]],True),
                          ([[0,1,2],[1,0,1],[1,0,3],[0,-1,3],[0,-1,5]],True)]:
            for k in (0,1,2,5):
                for fine,broad in [([0,1,2,3,4],[1,1,2,3,4]),([1,2,3,4,5],[0,0,0,0,0]),
                                   ([1,1,2,3,4],[0,0,0,0,1]),([1,2,1,3,4],[1,2,1,2,1])]:
                    compare(data,line,fine,broad,k)

    def test_cli_and_shelf(self):
        args = ('--values','0','0','1','1','3','--loss','1')
        pair = ('--may-share','1','1','2','3','4')
        local = json.loads(check_cli(*args,*pair,'--json').stdout)
        self.assertEqual(local['rows'],[1,2,3,4,5])
        self.assertTrue(check_cli(*args,'--expect',local['values_sha256']).returncode)
        self.assertFalse(check_cli(*args,*pair,'--expect',local['values_sha256']).returncode)
        public = json.loads(check_cli(*args,*pair,'--check','1','3','4','5','--record').stdout)
        self.assertEqual(public["entry"]["report"]["linkage"],"all permitted partitions")
        for field in ("possible_sources","values_sha256","counterexample","withdraw","eligible"):
            self.assertNotIn(json.dumps(field)+":",json.dumps(public))
        other = json.loads(check_cli(*args,*pair,'--check','1','2','3','4','--record').stdout)
        self.assertEqual(other,public) # different lost source and modulus stay local
        for opts in (["--may-share","1","2"],["--may-share","1","2","2","1","-1"],
                     [*pair,"--sources","1","2","1","2","3"], [*pair,"--limit","7"]):
            r=check_cli(*args,*opts,"--json")
            self.assertTrue(r.returncode)
            self.assertFalse(r.stdout)
        self.assertRaises(ValueError,w.solve,[0],1,may_share=[False])
        self.assertEqual(w.solve([],1,may_share=[])["rows"],[])


if __name__ == "__main__":
    unittest.main()
