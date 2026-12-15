"""Comparisons of whole-history boards and compact, query-specific witnesses."""
import json
import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from changes import analyze, classify, limits, reduce_group, status, window, within
from math_shelf import fingerprint

ROUTES = json.loads((HERE/"routes.json").read_bytes())


def sample(pairs):
    return {"questions": ["now", "first", "second"],
            "states": [{"id": str(i), "reading": "signs",
                        "answers": {"first": a, "second": b, "now": b}}
                       for i,(a,b) in enumerate(pairs)]}


class TestChanges(unittest.TestCase):
    def test_two_limits(self):
        def get(t, s):
            return analyze(ROUTES,"stop",bounds={"minutes":t,"transfers":s},case="express",show=True)["case"]
        self.assertEqual(get(3, 3)["status"], "no_fit")
        self.assertEqual(get(6, 2)["answers"], ["Hall"])
        self.assertEqual(get(6, 2)["first_different"], 21)
        self.assertEqual(get(6, 3)["first_different"], 6)
        self.assertEqual(get(21, 2)["status"], "open")
        self.assertIsNone(get(1000, 1)["first_different"])
        self.assertEqual([x["state"] for x in get(6,2)["witnesses"]], ["direct","scenic"])

    def test_compact_merge(self):
        # Eight independent rows. Duplicate answers, ties, absent history,
        # two cost coordinates and rows with the same price.
        space = [((i,j), a, str(4*i+2*j+a)) for i,j,a in product(range(2), repeat=3)]
        for flags in product(range(2),repeat=8):
            cases = [v for v,take in zip(space,flags) if take]
            kept = reduce_group(cases)
            self.assertLessEqual(len(kept), 4)
            for pivot in range(len(cases)+1):
                part = reduce_group(cases[:pivot])+reduce_group(cases[pivot:])
                self.assertEqual(reduce_group(part),kept)
            for caps in product(range(3),repeat=2):
                exact = lambda sample: {v for costs,v,_ in sample if within(costs,caps)}
                report = window(cases,caps)
                lo, hi = report["first_fit"], report["first_different"]
                picked = "no_fit" if lo is None or caps[0]<lo else (
                    "determined" if hi is None or caps[0]<hi else "open")
                self.assertEqual(picked,status(exact(cases)))
                self.assertEqual(picked,status(exact(kept)))
                if picked=="determined":
                    self.assertEqual(exact(kept),exact(cases))
        # Two retained rows intentionally lose a third answer and its multiplicity.
        entries=[((0,),"a","x"),((0,),"b","y"),((0,),"c","z")]
        self.assertEqual(len(reduce_group(entries)),2)
        self.assertEqual(window(entries,(0,))["first_different"],0)

    def test_turnover(self):
        old=sample([("a","1"),("b","2"),("b","2")])
        new=sample([("a","1"),("b","2"),("b","2"),("b","3"),("c","3")])
        result=analyze(new,"now",["first"],against=old,show=True)
        self.assertEqual(result["baseline"]["determined"],2)
        self.assertEqual(result["current"]["determined"],2)
        self.assertEqual(result["comparison"]["old_exact_still_exact_same_value"],1)
        self.assertEqual(result["comparison"]["transitions"],{
            "new_determined":1,"reopened":1,"same_determined":1})
        self.assertEqual(analyze(new,"now",["first"],against=old,case="4")["case"]["baseline_status"],"no_fit")
        self.assertEqual(analyze(old,"now",["first"],against=new)["comparison"]["removed_patterns"],1)
        self.assertEqual(analyze(new,"now",["first","second"])["current"]["patterns"],4)

    def test_old_answers(self):
        for left, right, expected in [
            ({"A"},{"B"},"replaced"),({"A"},{"B","C"},"replaced_by_alternatives"),
            ({"A","B"},{"B"},"settled"),({"A","C"},{"B"},"different_singleton"),
            ({"A","B"},{"B","C"},"changed_open"), (set(),{"A","B"},"new_open")]:
            self.assertEqual(classify(left,right),expected)

    def test_invalid(self):
        for specs in [["x"],["x=-1"],["x=1","x=2"],["x=2.2"],["x="],["=2"]]:
            with self.assertRaises(ValueError):
                limits(specs)
        for kwargs in [{"by":["second"]},{"case":"missing"},{"bounds":{"minutes":False}},
                       {"bounds":{"stop":1}},{"by":["minutes"]*2},{"against":{}},{"show":True}]:
            with self.assertRaises(ValueError):
                analyze(ROUTES,"stop",**kwargs)
        with self.assertRaisesRegex(ValueError,"locate"):
            analyze(sample([("a","1")]),"now",["first"],against=sample([("b","1")]),case="0")

    def test_cli(self):
        raw=(HERE/"routes.json").read_bytes()
        def run(*args,data=raw):
            return subprocess.run([sys.executable,"-B",HERE.parents[1]/"changes.py","-","stop",
                                   "--limit","minutes=6","--limit","transfers=2",*args],
                                  input=data,capture_output=True)
        for bad in [b'{"states":[],"states":[]}',b'{"v":NaN}',b'{}',b'[]']:
            self.assertTrue(run(data=bad).returncode)
        self.assertTrue(run("--case","direct","--record").returncode)
        self.assertTrue(run("--show","--record").returncode)
        self.assertEqual(json.loads(run("--json").stdout)["current"],{
            "histories":2,"patterns":1,"determined":1})
        p=run("--record")
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertFalse(any(v in p.stdout for v in [b"express",b"Hall",b"blue dispatch",b"Garden"]))
        record=json.loads(p.stdout)
        self.assertEqual(record["index_sha256"],fingerprint(run("--chapter").stdout))
        self.assertEqual(record["entry"]["board_digests"]["current"],fingerprint(raw))


if __name__ == "__main__":
    unittest.main()
