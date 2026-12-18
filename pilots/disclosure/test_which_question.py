"""Exercise both hypotheses, the three guaranteed prices and bad inputs."""
import sys
from itertools import combinations
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import which_question as q


class QuestionTests(unittest.TestCase):
    def test_three_boundaries(self):
        for case, expected in ((q.RIVAL, ("000", "111", "111", "111")),
                               (q.SAME, ("100", "100", "111", "111")),
                               (q.TIE, ("110", "110", "110", "111"))):
            bits = {q.RIVAL:"000", q.SAME:"011", q.TIE:"010"}[case]
            for n, wanted in enumerate(expected):
                row = q.inspect_packet(case,bits[:n])
                self.assertEqual(wanted, ''.join(str(int(row[key] is not None)) for
                                 key in ("geometry","original_squares","question")))

    def test_rival_repairs(self):
        packet = list(q.RIVAL)
        r = q.inspect_packet(packet)
        self.assertEqual(packet,list(q.RIVAL))
        self.assertEqual([c["changed_reading"] for c in r["explanations"]],["AB","P"])
        self.assertEqual([q.inspect_packet(packet,cutoff=k)["conclusion"] for k in
                          (21,22,23,24)], ["no","open","open","yes"])
        self.assertEqual(q.inspect_packet(packet,"1")["conclusion"],"yes")
        self.assertEqual(q.inspect_packet(packet,"0")["conclusion"],"no")

    def test_ground_truth(self):
        # Form each comparison from coordinates without using either check row.
        for pts in [((0,0),(0,0),(0,0),(0,0)), ((0,0),(0,1),(4,0),(5,-3))]:
            def square(w):
                return sum(sum(w[i]*pts[i][k] for i in range(4))**2 for k in range(2))
            xs = [square([int(i==a)-int(i==b) for i in range(4)])
                  for a,b in combinations(range(4),2)]
            for bit,(name,w,_) in enumerate(q.DESIGNS):
                true = xs + [square((1,1,-1,-1)),square(w)]
                for n in (1,2,3):
                    bits = str(bit)*n
                    variants = [(true,bits)]
                    for i in range(8):
                        bad = true.copy()
                        bad[i] = "-1/17"
                        variants.append((bad,bits))
                    for i in range(n):
                        variants.append((true,bits[:i]+str(1-bit)+bits[i+1:]))
                    for raw,label in variants:
                        row=q.inspect_packet(raw,label)
                        self.assertEqual(row["geometry"],list(map(str,xs)))
                        if n>=2:self.assertEqual(row["original_squares"],list(map(str,true)))
                        if n==3:self.assertEqual(row["question"],name)

    def test_impossible_geometry(self):
        # Both linear equalities pass for Porch but AB is too long.
        edges = [9,1,1,1,1,1]
        self.assertFalse(q.euclidean(edges))
        self.assertFalse(q.euclidean([4,4,1,4,1,1]))  # all two-by-two minors pass
        self.assertTrue(q.euclidean([0]*6))
        bad = [4,4,1,4,1,1]
        for row in [q.CHECK,q.DESIGNS[0][2]]:
            bad.append(-sum(x*w for x,w in zip(bad[:6],row)))
        self.assertTrue(min(bad)>=0)
        result=q.inspect_packet(bad,"000")
        self.assertEqual(result["conclusion"],"outside_model")
        self.assertFalse(result["explanations"])

    def test_invalid(self):
        for label in ("1?","1011",0):
            with self.assertRaises(ValueError):q.inspect_packet(q.TIE,label)
        for xs in ([1]*7, [True]*8, [0.5]*8):
            with self.assertRaises(ValueError):q.inspect_packet(xs)

if __name__=="__main__":
    unittest.main()
