"""Price complete paths directly and try every smaller packet on tiny lines."""
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from carry import advance, digest, report, start, step, trim, verify
from math_shelf import fingerprint

RAW = (HERE/"courier.json").read_bytes()


def initial():
    return start(json.loads(RAW), fingerprint(RAW), "origin","marker","paid")


def at(items, stop):
    prices = {}
    for paid, x, value in items:
        cost = paid + abs(x-stop)
        prices[value] = min(cost,prices.get(value,cost))
    order = sorted((v,k) for k,v in prices.items())
    if not order:
        return None
    if len(order)==1:
        return (*order[0],None)
    if order[0][0]==order[1][0]:
        return (order[0][0],None,order[0][0])
    return (*order[0],order[1][0])


def brute(items, stops):
    return [(p+abs(x-y),y,a) for p,x,a in items for y in stops]


class Carry(unittest.TestCase):
    def test_courier(self):
        packet=initial()
        self.assertEqual(verify(packet)["rows"],[[0,30,"Hall"],[9,30,"Garden"],[35,74,"Garden"]])
        later=advance(packet,[[74]])
        self.assertEqual(report(later,34)["status"],"no_fit")
        self.assertEqual(report(later,35,True)["answer"],"Garden")
        self.assertEqual(report(later,44)["status"],"open")
        self.assertNotIn("answer",report(later,44,True))
        self.assertEqual(report(later,45)["first_different"],44)
        self.assertEqual(at(packet["rows"][:2],74),(44,"Hall",53))
        self.assertEqual(advance(packet,[[74],[30]])["rows"],advance(later,[[30]])["rows"])
        self.assertEqual(packet,initial())

    def test_finite_minimum(self):
        # Independent full decision signature at each endpoint. Every smaller
        # subset is tried. The Lean result also handles destinations off this list.
        domain=[(0,0,"a"),(1,0,"b"),(1,1,"b"),(1,1,"c"),(2,2,"b"),
                (2,2,"c"),(0,3,"c"),(2,3,"a")]
        def signature(xs):
            return [at(xs,y) for y in range(-1,5)]
        for take in product((0,1),repeat=len(domain)):
            data=[x for x,k in zip(domain,take) if k]
            expected=signature(data)
            kept=trim(data)
            self.assertEqual(signature(kept),expected)
            self.assertEqual(trim(kept),kept)
            self.assertEqual(trim(data+data[::-1]),kept)
            for size in range(len(kept)):
                self.assertFalse(any(signature(alt)==expected for alt in combinations(data,size)))

    def test_arbitrary_continuations(self):
        data=[(1,-2,"a"),(3,0,"a"),(3,0,"b"),(4,2,"b"),(4,2,"c"),(9,3,"d")]
        for events in product([[-2],[3],[-2,0],[0,3],[-2,0,3]],repeat=4):
            reference=data
            short=trim(data)
            for visit in events:
                reference=brute(reference,visit)
                short=step(short,visit)
            for y in range(-3,5):
                self.assertEqual(at(reference,y),at(short,y))

    def test_selection_and_scope(self):
        data=json.loads(RAW)
        data["states"][0]["reading"]="other"
        with self.assertRaises(ValueError):
            start(data,fingerprint(RAW),"origin","marker","paid")
        packet=start(data,digest(data),"origin","marker","paid",case="30-30")
        self.assertEqual(packet["rows"],[[0,30,"Hall"]])
        self.assertRaises(ValueError,start,data,digest(data),"origin","marker","paid",case="absent")
        self.assertRaises(ValueError,advance,packet,[[]])
        self.assertRaises(ValueError,report,packet,-1)
        for bad in ["",None, -1,"1.5",True]:
            data["states"][1]["answers"]["paid"]=bad
            self.assertRaises(ValueError,start,data,digest(data),"origin","marker","paid",case="30-30")

    def test_packet_guards(self):
        for field,value in [("trace","bad"),("visits",True),("scope",{}),("rows",[]),
                            ("rows",[[True,2,"ok"]]),("rows",[[0,3,"x"],[9,3,"x"]])]:
            packet=initial()
            packet[field]=value
            packet["digest"]=digest({k:v for k,v in packet.items() if k!="digest"})
            self.assertRaises(ValueError,verify,packet)
        changed=deepcopy(initial())
        changed["rows"][0][2]="altered"
        self.assertRaisesRegex(ValueError,"digest",verify,changed)

    def test_command(self):
        def run(data,*args):
            return subprocess.run([sys.executable,"-B",ROOT/"carry.py","-",*args],input=data,capture_output=True)
        q=("origin","--end","marker","--spent","paid")
        result=run(RAW,*q,"--packet")
        self.assertEqual(result.returncode,0,result.stderr)
        p=result.stdout
        self.assertEqual(json.loads(p),initial())
        opts=("--visit","74","--budget","44")
        resumed=run(p,*opts,"--expect",initial()["digest"],"--json")
        self.assertEqual(resumed.stdout,run(RAW,*q,*opts,"--json").stdout)
        self.assertEqual(json.loads(resumed.stdout)["status"],"open")
        record=run(p,*opts,"--record")
        self.assertEqual(json.loads(record.stdout)["index_sha256"],fingerprint(run(p,*opts,"--chapter").stdout))
        self.assertFalse(any(x in record.stdout for x in [b"Garden",b"Hall",b"30-30",b"delivery"]))
        for args in [("--expect","bad"),("--visit",""),("--visit","2,,4"),("--spent","other"),
                     ("other",),("--budget","1","--packet"),("--show","--record")]:
            self.assertTrue(run(p,*args).returncode)
        for invalid in [b'{"a":1,"a":2}',b'{"x":Infinity}',b'{}']:
            self.assertTrue(run(invalid,*q).returncode)


if __name__ == "__main__":
    unittest.main()
