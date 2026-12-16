"""Compare the two six-address menus on Pascal rows built by addition."""
from math import gcd
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import addresses
import reveal


class Tags(unittest.TestCase):
    def test_plans(self):
        row = [1]
        count = 0
        for n in range(1, 65):
            row = [a+b for a,b in zip(row+[0], [0]+row)]
            for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61):
                s = n+1-p
                if not 1 <= s <= 23 or s >= p:
                    continue
                for multiple in range(1, 51):
                    g = multiple*p
                    if gcd(g,row[s-1]) != 1:
                        continue
                    count += 1
                    for policy in addresses.SCHEMES:
                        i,tag,r = addresses.measure(policy,s,p,g)
                        self.assertEqual(r,gcd(row[i],g))
                        self.assertEqual(addresses.recover(policy,tag,r),p)
        self.assertGreater(count,1000)

    def test_ambiguity(self):
        for scheme, bits, count in [("greedy",3,5),("swap",2,4)]:
            data = addresses.board(scheme)
            result = reveal.analyze(data,"tag","prime")
            self.assertEqual(result["fixed_width_bits"],bits)
            self.assertEqual(result["still_open"],0)
            self.assertFalse(result["proof_replayed"])
            tied = {x["answers"]["prime"] for x in data["states"] if x["reading"]=="1"}
            self.assertEqual(len(tied),count)
            s1,s2 = data["states"][-2:]
            self.assertEqual(s1["reading"],"7")
            self.assertEqual(s2["reading"],"7")
            self.assertNotEqual(s1["answers"]["tag"],s2["answers"]["tag"])
            self.assertEqual([s1["answers"]["prime"],s2["answers"]["prime"]],["7","11"])

    def test_changed_promise(self):
        for scheme in addresses.SCHEMES:
            with self.assertRaises(ValueError):
                addresses.measure(scheme,6,7,77)  # row 12 has earlier reading 11
            with self.assertRaises(ValueError):
                addresses.measure(scheme,7,7,7)
            with self.assertRaises(ValueError):
                addresses.measure(scheme,1,9,9)


if __name__ == "__main__":
    unittest.main()
