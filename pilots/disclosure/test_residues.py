"""Finite checks independent of the gcd test, using lists of actual candidates."""
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
import carry
import residues as r


def direct(values, modulus):
    outputs = {n%modulus for n in values}
    if not outputs:
        return {"modulus":modulus, "status":"no_fit"}
    if len(outputs)>1:
        return {"modulus":modulus, "status":"open"}
    return {"modulus":modulus, "status":"determined", "remainder":outputs.pop()}


def sample():
    return {"questions":["answer","end","paid"],"states":[
        {"id":"a"+str(x),"reading":"plain","answers":{
            "answer":str(x),"end":str(p),"paid":str(c)}}
        for x,p,c in [(3,0,0),(11,0,1),(15,0,1),(9,2,2),(5,2,5)]]}


def options(full, fee, dest=None):
    return [a for cost,x,a in full if cost + (0 if dest is None else abs(x-dest)) <= fee]


class TestResidues(unittest.TestCase):
    def test_lists_and_merges(self):
        self.assertIsNone(r.summarize([]))
        self.assertEqual(r.summarize([0,0]),(0,0))
        self.assertEqual(r.summarize([54,62,68]),(0,2))
        self.assertEqual(r.summarize([54,62]),(6,8))
        self.assertEqual(r.summarize([0,1]),(0,1))
        for flags in product(range(2),repeat=9):
            values=[i for i,k in enumerate(flags) if k]
            pair=r.summarize(reversed(values))
            self.assertEqual(r.merge(pair,pair),pair)
            for i in range(len(values)+1):
                self.assertEqual(r.merge(r.summarize(values[:i]),r.summarize(values[i:])),pair)
            for m in range(1,16):
                self.assertEqual(r.verdict(pair,m),direct(values,m))

    def test_changes(self):
        for n in range(1,6):
            for xs in combinations(range(9),n):
                pair=r.summarize(xs)
                for a,b in [(0,3),(3,1),(2,0)]:
                    self.assertEqual(r.transform(pair,(a,b)),r.summarize(a*x+b for x in xs))
                for wave in [(0,1,2,1),(2,0,2,4),(4,5,4,5),(2,2,2,2)]:
                    self.assertEqual(r.transform(pair,cycle=wave),r.summarize(wave[x%4] for x in xs))
        self.assertEqual(r.summarize([1,2]),r.summarize([1,2,3]))
        self.assertNotEqual(r.summarize([1,4]),r.summarize([1,4,9]))
        for bad in [(0,1,2,3),(1,1,1,3),(-1,0,1,0),(1,2)]:
            self.assertRaises(ValueError,r.transform,None,None,bad)

    def test_every_prefix(self):
        space=[(0,0,54),(0,0,62),(1,0,68),(2,1,54),(4,3,1),(5,1,65),(1,4,68)]
        for mask in product([False,True],repeat=len(space)):
            rows=[t for t,x in zip(space,mask) if x]
            packet=r.compact((cost,u,v,0) for cost,u,v in rows)
            self.assertEqual(r.compact(packet),packet)
            for dest,fee in product([None,-1,0,1,2,3,4,5],range(9)):
                expected=options(rows,fee,dest)
                self.assertEqual(r.read(packet,fee,dest),r.summarize(expected))
            # Each emitted record changes the observation at its own point.
            for k,(fee,z,_,_) in enumerate(packet):
                self.assertNotEqual(r.read(packet,fee,z),r.read(packet[:k]+packet[k+1:],fee,z))

    def test_visit_orders(self):
        board=sample()
        start=r.start(board,carry.digest(board),"answer","end","paid")
        all_rows=[(int(x["answers"]["paid"]),int(x["answers"]["end"]),int(x["answers"]["answer"]))
                  for x in board["states"]]
        for choices in product([[0],[-1,2],[1,2],[0,3,4]],repeat=3):
            current=all_rows
            packet=start
            for visit in choices:
                current=[(c+abs(z-x),z,v) for c,x,v in current for z in visit]
                packet=r.verify(r.advance(packet,[visit]))
                for fee in range(8):
                    self.assertEqual(r.read(packet["rows"],fee),r.summarize(options(current,fee)))

    def test_bad_inputs(self):
        for bad in [-1,1.5,"3",None,False]:
            self.assertRaises(ValueError,r.summarize,[bad])
        for bad in [-3,0,0.5,True]:
            self.assertRaises(ValueError,r.verdict,(7,0),bad)
        board=sample()
        p=r.start(board,carry.digest(board),"answer","end","paid")
        self.assertRaises(ValueError,carry.verify,p)
        self.assertRaises(ValueError,r.verify,carry.start(board,carry.digest(board),"answer","end","paid"))
        altered=deepcopy(p)
        altered["rows"][0][2]=44
        self.assertRaisesRegex(ValueError,"digest",r.verify,altered)
        for rows in [[], [[0,0,3,2]], [[0,1,0,-1]], [[1,0,4,0],[2,0,4,0]],
                     [[True,0,0,1]], [[3,0,"1",1]]]:
            self.assertRaises(ValueError,r.verify,carry.pack(p["scope"],0,p["trace"],rows,profile=r.PROFILE))
        self.assertRaises(ValueError,r.advance,p,[[]])

    def test_cli(self):
        def cmd(*args,data=None):
            return subprocess.run([sys.executable,"-B",ROOT/"residues.py",*args],
                                  input=data, capture_output=True)
        for bad in [b'{"q":1,"q":1}',b'{"x":NaN}',b'[]']:
            self.assertTrue(cmd("-","--mod","2",data=bad).returncode)
        values=("--values","54","62","68","--mod","2","4","8")
        results=json.loads(cmd(*values,"--json").stdout)
        self.assertEqual([v["status"] for v in results["results"]],["determined","open","open"])
        self.assertTrue(cmd(*values,"--packet").returncode)
        self.assertTrue(cmd(*values,"--record","--show").returncode)
        record=json.loads(cmd(*values,"--record").stdout)
        self.assertNotIn("remainder",record["entry"]["report"]["results"][0])
        self.assertEqual(record["index_sha256"],carry.fingerprint(cmd(*values,"--chapter").stdout))
        raw=json.dumps(sample()).encode()
        q=("-","answer","--end","end","--spent","paid")
        first=cmd(*q,"--packet",data=raw)
        self.assertEqual(first.returncode,0,first.stderr)
        kept=first.stdout
        key=json.loads(kept)["digest"]
        opts=("--visit","2","--mod","2","3","--cycle","0","1","2","1","--json")
        out=cmd("-",*opts,"--expect",key,data=kept)
        self.assertEqual(out.returncode,0,out.stderr)
        self.assertEqual(out.stdout,cmd(*q,*opts,data=raw).stdout)
        self.assertTrue(cmd("-","new",*opts,data=kept).returncode)
        self.assertTrue(cmd("-",*opts,"--expect","other",data=kept).returncode)
        self.assertTrue(cmd("-",*opts,"--packet",data=kept).returncode)


if __name__=="__main__":
    unittest.main()
