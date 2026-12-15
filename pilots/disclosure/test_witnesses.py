"""Compare the witness reader with direct remainders after actual removals."""
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import witnesses as w


def subsets(rows, bound=None):
    for n in range(len(rows)+1 if bound is None else min(len(rows),bound)+1):
        yield from combinations(sorted(rows), n)


def direct(values, rows, m):
    remainders = {values[i-1] % m for i in rows}
    if len(remainders) == 1:
        return ("determined",remainders.pop())
    return ("open" if remainders else "no_fit",None)


def price(values, permitted, k):
    # Above max(values) ordinary remainders are the values themselves.
    full = set(range(1,len(values)+1))
    reads = range(1,max(values,default=0)+2)
    for chosen in subsets(permitted):
        if all(direct(values,set(chosen)-set(gone),m)==direct(values,full-set(gone),m)
               for gone in subsets(full,k) for m in reads):
            return list(chosen)
    return None


def check_cli(*args, data=None):
    return subprocess.run([sys.executable,"-B","-S",ROOT/"witnesses.py",*args],
                          input=data,capture_output=True)


class TestWitnesses(unittest.TestCase):
    def test_all_short(self):
        for n in range(6):
            for v in combinations_with_replacement(range(5),n):
                values = list(v)
                for k in range(3):
                    got = w.solve(values,k,moduli=range(1,7))
                    self.assertEqual(got["rows"],price(values,range(1,n+1),k))
                    for row in got["current"]:
                        m = row["modulus"]
                        self.assertTrue(set(row["rows"]).issubset(got["rows"]))
                        self.assertEqual(direct(values,row["rows"],m),
                                         direct(values,range(1,n+1),m))
                        self.assertEqual((row["status"],row.get("remainder")),
                                         direct(values,row["rows"],m))

    def test_restricted(self):
        for values in ([],[5,5],[0,1,0,1],[0,15,21,35,1],[68,54,62,54],[4,8,16]):
            all_rows = set(range(1,len(values)+1))
            for permitted in subsets(all_rows):
                for k in (0,1,2,6):
                    expected = price(values,permitted,k)
                    report = w.solve(values,k,allow=permitted)
                    tested = w.solve(values,k,check=permitted)
                    if expected is not None:
                        self.assertEqual(report["rows"],expected)
                        self.assertEqual(tested["status"],"sufficient")
                        self.assertEqual(tested["rows"],list(permitted))
                        continue
                    self.assertEqual(report["status"],"insufficient")
                    bad = report["counterexample"]
                    self.assertEqual(bad,tested["counterexample"])
                    gone = set(bad["withdraw"])
                    self.assertLessEqual(len(gone),k)
                    self.assertTrue(gone.issubset(permitted))
                    self.assertGreater(bad["modulus"],0)
                    self.assertEqual(bad["full"],direct(values,all_rows-gone,bad["modulus"])[0])
                    self.assertEqual(bad["selection"],direct(values,set(permitted)-gone,bad["modulus"])[0])
                    self.assertNotEqual(bad["selection"],bad["full"])
                    if gone:
                        self.assertIsNotNone(price(values,permitted,len(gone)-1))

    def test_copy_ids_and_limits(self):
        self.assertEqual(w.solve([6]*10,2)["rows"],[1,2,3])
        self.assertEqual(w.solve([6]*10,2,allow=[9,8,6,5])["rows"],[5,6,8])
        self.assertEqual(w.solve([0,15,21,35,1],0)["rows"],[1,5])
        self.assertEqual(w.solve([0,15,21,35,1],1)["rows"],[1,2,3,4,5])
        sample = [0,0,1,1,15,21,35]
        self.assertEqual(w.solve(sample,1)["rows"],[1,2,3,4])
        self.assertEqual(w.solve(sample,2)["rows"],list(range(1,8)))
        self.assertEqual(w.solve([0,15,21,35,1],0,allow=[1,2,3,4])["rows"],[1,2,3,4])
        self.assertEqual(w.solve([0,15,21,35,1],1,allow=[1,2,3,5])["counterexample"],
                         {"withdraw":[5],"modulus":3,"selection":"determined","full":"open"})
        self.assertRaisesRegex(ValueError,"No conclusion",w.solve,sample,limit=10)
        for opts in ({"check":[False]},{"check":[2,2]},{"allow":[-1]},{"allow":[0]},
                     {"allow":[3]},{"loss":-1},{"loss":True},{"moduli":[0]},
                     {"moduli":[False]},{"check":[],"allow":[]},{"limit":0}):
            self.assertRaises(ValueError,w.solve,[3,5],**opts)

    def test_sources(self):
        values = [0,0,15,21,35,1,1]
        shared = [1,2,3,4,5,6,6]
        self.assertEqual(w.solve(values,1)["rows"],[1,2,6,7])
        self.assertEqual(w.solve(values,1,sources=shared)["rows"],[1,2,3,4,5,6])
        self.assertEqual(w.solve(values,1,sources=shared,check=[1,2,6,7])["counterexample"],
                         {"withdraw":[6],"modulus":2,"selection":"determined","full":"open"})
        self.assertEqual(w.solve([0,0],1,sources=[9,9])["rows"],[1])
        self.assertEqual(w.solve([0,0],1)["rows"],[1,2])
        self.assertNotEqual(w.pin([[0,0,1],[2,3,4]],True,None), w.pin([0,0,1],False,[2,3,4]))
        for wrong in ([0], [1,2.0], [1,-1], [1,2,3], [0,False]):
            self.assertRaises(ValueError,w.solve,[2,3],sources=wrong)

    def test_travel(self):
        case = [[3,13,13],[30,40,40],[31,41,41],[42,52,52],[4,90,90]]
        self.assertEqual(w.solve(case,line=True)["rows"],[1,2,3,5])
        missing = w.solve(case,1,check=[1,2,3,5],line=True)
        self.assertEqual(missing["counterexample"],{"withdraw":[2],"modulus":7,
                         "selection":"determined","full":"open","budget":42,"destination":52})
        self.assertEqual(w.solve(case,1,line=True)["rows"],[1,2,3,4,5])
        for bad in ([-1,1,4], [0,1], [0,False,3], [0,-3,-1], [0,"3",2]):
            self.assertRaises(ValueError,w.solve,[bad],line=True)
        self.assertEqual(w.solve([],1,line=True)["rows"],[])

    def test_direct_line_and_shared_sources(self):
        # All the integer destinations in and just outside each fixture.
        # Farther outside, the same constant is added to all route prices.
        for case in ([[0,-2,4],[0,-2,2],[1,-1,1],[3,0,3],[3,0,0]],
                     [[0,1,1],[1,0,2],[1,0,3],[1,0,4],[1,0,6]],
                     [[2,-1,1],[1,0,2],[1,0,3],[0,1,3],[0,1,4]]):
            values = [v for _,_,v in case]
            rows = set(range(1,len(case)+1))
            def available(z,b):
                return frozenset(i for i,(c,x,_) in enumerate(case,1) if c+abs(x-z)<=b)
            tests = {available(z,b) for z in range(-3,3) for b in range(8)}
            verdicts = {frozenset(t):[direct(values,t,m) for m in range(1,8)] for t in subsets(rows)}
            for labels in ([1,2,3,4,5],[1,2,1,3,3],[1,1,1,1,1]):
                for k in range(3):
                    live = {a-{i for i in rows if labels[i-1] in gone}
                            for a in tests for gone in subsets(set(labels),k)}
                    good = [list(ids) for ids in subsets(rows)
                            if all(verdicts[a]==verdicts[a.intersection(ids)] for a in live)]
                    for permitted in subsets(rows):
                        expected = next((t for t in good if set(t).issubset(permitted)),None)
                        r = w.solve(case,k,allow=permitted,sources=labels,line=True)
                        if expected is not None:
                            self.assertEqual(r["rows"],expected)
                        else:
                            e = r["counterexample"]
                            cut = set(e["withdraw"])
                            self.assertLessEqual(len(cut),k)
                            live_ids = available(e["destination"],e["budget"])-{
                                i for i in rows if labels[i-1] in cut}
                            self.assertEqual(e["full"],direct(values,live_ids,e["modulus"])[0])
                            self.assertEqual(e["selection"],
                                             direct(values,live_ids.intersection(permitted),e["modulus"])[0])
                            self.assertNotEqual(e["full"],e["selection"])

    def test_reader_and_shelf(self):
        q = ["--stdin","--loss","1","--allow","1","2","3","5"]
        data = b'[0,15,21,35,1]'
        local = json.loads(check_cli(*q,"--json",data=data).stdout)
        actual = check_cli(*q,"--expect",local["values_sha256"],"--json",data=data)
        self.assertEqual(json.loads(actual.stdout),local)
        mismatch = check_cli(*q,"--expect",local["values_sha256"],data=b'[0,15,21,1,35]')
        self.assertNotEqual(mismatch.returncode,0)
        chapter = check_cli(*q,"--chapter",data=data)
        record = json.loads(check_cli(*q,"--record",data=data).stdout)
        self.assertEqual(record["entry"],json.loads(chapter.stdout)["entries"][0])
        self.assertEqual(record["entry"]["report"],{"input_count":5,"loss":1,"scope":"fixed","unit":"row",
            "mode":"search","status":"insufficient","authorization":"not evaluated",
            "proof_replayed":False,"source_verified":False})
        for data in (b'null', b'{}',b'[false]',b'[-2]',b'[NaN]',b'[1.0]',b'["4"]',b'["row",]'):
            self.assertTrue(check_cli("--stdin",data=data).returncode)
        for bad in (["--limit","1"],["--record","--mod","2"],["--loss","-2"],
                    ["--check","1","--allow","1"], ["--allow","3","3"]):
            r = check_cli("--values","1","2","3",*bad)
            self.assertTrue(r.returncode)
            self.assertFalse(r.stdout)


if __name__ == "__main__":
    unittest.main()
