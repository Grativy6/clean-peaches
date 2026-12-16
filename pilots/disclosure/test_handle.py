"""Recompute the Pascal readings and compare what travels on the finite board."""
import json
from math import comb, gcd, isqrt
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import reveal

BOARD = json.loads((HERE / "handle.json").read_bytes())


class Handle(unittest.TestCase):
    def test_actual_columns(self):
        rows = []
        for case in BOARD["states"]:
            g, gap = map(int, case["reading"].split(" / gap "))
            answer = case["answers"]
            p = int(answer["prime"])
            rows.append((g, gap, p))
            self.assertGreater(p, gap + 1)
            self.assertTrue(all(p % d for d in range(2, isqrt(p) + 1)))
            self.assertEqual(g % p, 0)
            n = gap + p
            readings = [gcd(g, comb(n, i)) for i in range(gap+2)]
            self.assertEqual(next(i for i, r in enumerate(readings) if r % p == 0), gap+1)
            x, y = readings[-2:]
            self.assertEqual(answer, dict(where=str(gap+1), earlier=str(x), later=str(y),
                                          both=f"{x},{y}", prime=str(p)))
            self.assertEqual(y // gcd(x, y), p)
        self.assertEqual(rows, [(77, 1, 7), (77, 1, 11), (35, 3, 5), (35, 3, 7),
                                (77, 5, 7), (77, 5, 11), (2431, 9, 11),
                                (2431, 9, 13), (2431, 9, 17)])

    def test_what_travels(self):
        for question, count in [("where", 0), ("earlier", 7), ("later", 2), ("both", 9)]:
            r = reveal.analyze(BOARD, question, "prime")
            self.assertEqual((r["already_known"], r["newly_determined"], r["still_open"]),
                             (0, count, 9-count))
            self.assertEqual(r["scope"], "declared states only")
            self.assertFalse(r["proof_replayed"])
        self.assertEqual(reveal.analyze(BOARD, "later", "where")["already_known"], 9)

    def test_add_an_observation(self):
        for target, keep, known in [("later", "earlier", 7), ("earlier", "later", 2)]:
            result = reveal.analyze(BOARD, target, "prime", keep=[keep])
            self.assertEqual(result["already_known"], known)
            self.assertEqual(result["newly_determined"], 9-known)
            self.assertEqual(result["still_open"], 0)

    def test_which_assumptions_matter(self):
        # A composite numerator can share a factor with the denominator.
        self.assertEqual([gcd(8, comb(11, j)) for j in (3, 4)], [1, 2])
        # At n = 2p - 1 the proposed first column is already outside the band.
        self.assertTrue(all(comb(13, j) % 7 for j in range(14)))
        # If the input lacked the selected prime, no factor appears.
        self.assertEqual([gcd(1, comb(8, j)) for j in (3, 4)], [1, 1])


if __name__ == "__main__":
    unittest.main()
