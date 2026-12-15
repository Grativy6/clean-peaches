"""Check the loss boundary and the arithmetic correspondence."""
from itertools import product
from math import gcd, prod
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from marks import Marks, load, digest
from math_shelf import Shelf


def batch(a=(), b=(), scope="test"):
    return {"scope":scope,"added":list(a),"removed":list(b)}


class TestMarks(unittest.TestCase):
    def test_exhibit(self):
        plain, draft, edit = [Marks.read(load(HERE/(k+".json"))) for k in ["plain","draft","edit"]]
        pair = draft.combine(edit)
        self.assertEqual(plain.net,pair.net)
        self.assertEqual(plain.hidden,[])
        self.assertEqual(pair.hidden,["photo credit"])
        self.assertEqual(pair.used,sorted(["photo credit","caption","title"]))
        self.assertEqual(Marks.read(pair.packet()).packet(),pair.packet())

    def test_scope_order_and_counts(self):
        p,q=Marks.read(batch(["5"])),Marks.read(batch([],["5"]))
        self.assertEqual(p.combine(q).packet(),q.combine(p).packet())
        self.assertEqual(p.combine(q).packet(),p.combine(q).combine(p).combine(q).packet())
        self.assertNotEqual(p.combine(q).packet(),Marks.read(batch()).packet())
        self.assertEqual(p.combine(q).combine(p).packet(),p.packet())
        self.assertEqual(p.combine(p).used,p.used)
        self.assertEqual(p.combine(p).net,{"5":2})
        self.assertEqual(p.combine(q).report()["authorization"],"not evaluated")
        self.assertEqual(p.combine(q).report()["order"],"not retained")
        self.assertEqual(p.combine(q).report()["independent_sources"],"not evaluated")
        with self.assertRaisesRegex(ValueError,"Scopes"):
            p.combine(Marks.read(batch(["5"],scope="different")))

    def test_all_single_desk_counts(self):
        primes = (2,3,5,7)
        samples = [(list(entries),prod(entries)) for xs in product(range(3),repeat=4)
                   for entries in [[p for p,n in zip(primes,xs) for _ in range(n)]]]
        for (a,b),(c,d) in product(samples,repeat=2):
            m=Marks.read(batch(map(str,a),map(str,c)))
            n=prod(int(p)**v for p,v in m.net.items() if v>0)
            z=prod(int(p)**(-v) for p,v in m.net.items() if v<0)
            common=gcd(b,d)
            self.assertEqual((n,z),(b//common,d//common))
            self.assertEqual(m.hidden,[str(p) for p in primes if common%p==0 and n*z%p!=0])
            self.assertEqual(set(m.used),set(map(str,a+c)))

    def test_all_two_desk_packets(self):
        names=("two","three","five","seven")
        sets=[[p for p,v in zip(names,flags) if v] for flags in product(range(2),repeat=4)]
        cases=[(a,b,Marks.read(Marks.read(batch(a,b)).packet())) for a,b in product(sets,repeat=2)]
        for (a,b,x),(c,d,y) in product(cases,repeat=2):
            full=Marks.read(batch(a+c,b+d))
            self.assertEqual(x.combine(y).report(),full.report())

    def test_bad_shapes(self):
        valid = Marks.read(batch(["3","5"],["5"])).packet()
        for obj in [{"x":1},dict(batch(),added="5"),dict(batch(),scope=" "),
                    dict(batch(),removed=["line\nbreak"]),dict(valid,digest="other"),
                    dict(valid,extra=[]),dict(valid,profile="wrong")]:
            with self.assertRaises(ValueError):
                Marks.read(obj)
        for edit in [{"hidden":["5","5"]},{"hidden":["3"]},{"hidden":["z","a"]},
                     {"net":{"3":True}},{"net":{"3":0}},{"net":{"3":1.5}}]:
            bad={**valid,**edit}
            del bad["digest"]
            bad["digest"]=digest(bad)
            with self.assertRaises(ValueError):
                Marks.read(bad)

    def test_cli_and_reopen(self):
        cmd=[sys.executable,"-B","-S",str(ROOT/"marks.py")]
        inputs=[str(HERE/"draft.json"),str(HERE/"edit.json")]
        with tempfile.TemporaryDirectory() as tmp:
            packet=Path(tmp)/"first.json"
            packet.write_bytes(subprocess.check_output(cmd+[inputs[0],"--packet"]))
            result=subprocess.check_output(cmd+[packet,inputs[1],"--record"])
            self.assertEqual(result,subprocess.check_output(cmd+inputs+["--record"]))
            shelf=Path(tmp)/"lookup.json"
            shelf.write_bytes(result)
            answer=Shelf(shelf).read("marks.used")
            self.assertFalse(answer["proof_replayed"])
            self.assertEqual(answer["authorization"],"not evaluated")
            self.assertEqual(answer["record"]["entry"]["packet"]["hidden"],["photo credit"])
            packet.write_text('{"scope":"x","scope":"y","added":[],"removed":[]}', encoding="utf8")
            rejected=subprocess.run(cmd+[inputs[1],packet,"--record"],capture_output=True)
            self.assertNotEqual(rejected.returncode,0)
            self.assertEqual(rejected.stdout,b"")
            self.assertIn(b"Repeated field",rejected.stderr)


if __name__=="__main__":
    unittest.main()
