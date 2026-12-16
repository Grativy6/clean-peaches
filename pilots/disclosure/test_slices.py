"""Cross-check the signals, collisions, prices and enumeration of short integer designs."""
from pathlib import Path
from itertools import combinations
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import reveal
import slices


def spectra(w):
    return {sum(s) for k in range(len(w)+1) for s in combinations(w,k)}


class Slices(unittest.TestCase):
    def test_classify(self):
        for n in (3,4,5):
            total = 2**n + 1
            good = [w for w in combinations(range(1,total),n)
                    if sum(w)==total and len(spectra(w))==2**n]
            self.assertEqual(set(good), {tuple(w) for _,w in slices.designs(n)})

    def test_observed(self):
        for n in range(3,11):
            total, q = 2**n + 1, 2**(n-2)
            holes = [{"A":1,"B":q,"C":2*q}[k] for k in "ABC"]
            for (k,w), h in zip(slices.designs(n), holes):
                record = slices.table(w)
                self.assertEqual(set(record), spectra(w))
                self.assertEqual(set(range(total+1))-record.keys(), {h,total-h})
                self.assertEqual(len(record),2**n)
                for lost in (0, 3, total):
                    observed = set(record)-{lost}
                    self.assertEqual(observed | {total-v for v in observed},set(record))
            answer = reveal.analyze(slices.board(n), "design", "ordered")
            cost = 0 if n == 3 else 1 if (slices.prime(2*q+1) or slices.prime(3*q+1)) else 2
            self.assertEqual(answer["fixed_width_bits"],cost)
            self.assertFalse(answer["proof_replayed"])
            self.assertEqual(reveal.analyze(slices.board(n,"all"),"design","ordered")["fixed_width_bits"],0)
            if n >= 4:
                self.assertEqual(reveal.analyze(slices.board(n),"ordered","design")["still_open"],2 if cost==2 else 0)

    def test_seventeen(self):
        a,b,c = slices.board(5)["states"]
        self.assertEqual(a["reading"],b["reading"])
        self.assertNotEqual(b["reading"],c["reading"])
        self.assertEqual([s["answers"]["origin"] for s in (a,b,c)],["2+3+4+8","17","absent"])
        self.assertEqual(reveal.analyze(slices.board(5),"ordered","design")["still_open"],0)
        self.assertEqual(reveal.analyze(slices.board(6),"ordered","design")["still_open"],2)

    def test_losses_and_assumptions(self):
        self.assertEqual(spectra([1,2,6])-{1,8},spectra([2,3,4])-{4,5})
        self.assertEqual(spectra([1,2,4])-{4},spectra([1,2,5])-{8})
        self.assertEqual(spectra([1,2,3,6]),spectra([1,2,4,5]))
        for bad in ([1,2,3,6],[1,2,4,5]):
            with self.assertRaises(ValueError):
                slices.table(bad)


if __name__ == "__main__":
    unittest.main()
