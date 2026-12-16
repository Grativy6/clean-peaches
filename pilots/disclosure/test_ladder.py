"""Cross-check the full schedule and distinguish genuine changes from no-ops."""
import sys
from pathlib import Path
from itertools import combinations, product
from collections import Counter
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import ladder
import reveal


class Ladder(unittest.TestCase):
    def test_every_change(self):
        self.assertEqual(len(ladder.pairs()), 6912)
        q = ladder.original()
        self.assertEqual(len(q), 108)
        self.assertEqual(len(set(q)), 20)
        self.assertEqual(Counter(q)[1]+Counter(q)[64], 26)
        groups = []
        for a in (1, 16, 32):
            r = [x for x in range(66) if x not in (a, 65-a)]
            groups.append([set(r[:k]+r[k+17:]) for k in range(48)])
        changes = set()
        same = failed = 0
        for x, y in product(set(q), range(66)):
            edited, d, a, b = ladder.closest(x, y)
            self.assertEqual(sum((t in a[2]) != (t in b[2]) for t in edited), d)
            self.assertEqual(len(edited), 108)
            if x == y:
                self.assertEqual((edited, d), (q, 27))
                same += 1
            elif d == 27:
                changes.add((x, y))
                self.assertEqual(edited.count(1)+edited.count(64), 27)
            else:
                self.assertEqual(d, 26)
                failed += 1
        good = {(x,64) for x in range(18,32,2)} | {(x,1) for x in range(35,49,2)}
        self.assertEqual(changes, good)
        self.assertEqual((same, failed), (20, 1286))
        for x,y in good | {(18,18), (18,2), (32,1)}:
            schedule, d, _, _ = ladder.closest(x, y)
            count = Counter(schedule)
            self.assertEqual(min(sum(count[z] for z in a^b)
                                 for u,v in combinations(groups, 2)
                                 for a,b in product(u,v)), d)

    def test_closest_slip(self):
        for y, need in [(2, 2), (18, 1), (64, 1)]:
            q, d, a, b = ladder.closest(18,y)
            slip = ladder.near_slip(q,a,b)
            self.assertEqual(a[:2], ("A",18))
            self.assertEqual(b[:2], ("C",17))
            for rec, expected in [(a,13),(b,d-13)]:
                self.assertEqual(sum(z!=w for z,w in zip(slip, ladder.replies(q,rec))), expected)
            analysis = reveal.analyze(ladder.board(18,y),"design","start",case="A-18")
            self.assertFalse(analysis["proof_replayed"])
            self.assertEqual(analysis["case"]["possible_answers"],need)

    def test_bad(self):
        for x,y in ((0,18),(17,1),(18,66),(True,0),(18,False)):
            with self.assertRaises(ValueError):
                ladder.move(x,y)


if __name__ == "__main__":
    unittest.main()
