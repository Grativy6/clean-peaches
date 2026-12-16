"""Check every grid button against all possible reply slips."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import mixed
import reveal


def useful(x):
    return 2 <= x <= 15 or 18 <= x <= 31 or x in (33, 64)


class MixedLists(unittest.TestCase):
    def test_slips(self):
        for mode in ("blank", "wrong"):
            for x in range(66):
                q = mixed.questions(x, mode)
                labels = {}
                ids = set()
                for name, start, slip, change in mixed.histories(x, mode):
                    ids.add((name, start, change))
                    labels.setdefault(slip, set()).add(name)
                self.assertEqual(len(ids), 144*(len(q)+1))
                self.assertEqual(max(map(len, labels.values())) == 1, useful(x))

    def test_single_pair_is_sharp(self):
        for mode, base in (("wrong", 2), ("blank", 1)):
            for x in range(66):
                q = mixed.questions(x, mode)
                a = set(range(66)) - {1, 64} - set(range(16, 33))
                c = set(range(66)) - {32, 33} - set(range(1, 18))
                self.assertEqual(sum(t in a ^ c for t in q), base + useful(x))
                slips = {(lab, i, j): word for lab, i, word, j in mixed.histories(x, mode)
                         if (lab, i) in (("A", 15), ("C", 1))}
                for key, data in [(("A", 15), a), (("C", 1), c)]:
                    self.assertEqual(slips[(*key, "intact")], "".join("Y" if t in data else "N" for t in q))
                self.assertEqual(slips["A", 15, "4" if mode=="wrong" else "2"] ==
                                 slips["C", 1, "6" if mode=="wrong" else "2"], not useful(x))

    def test_reader(self):
        for mode in ("blank", "wrong"):
            case = "A-15-4" if mode == "wrong" else "A-15-2"
            for x in (0, 2, 15, 16, 17, 18, 31, 32, 33, 64, 65):
                b = mixed.board(x, mode)
                out = reveal.analyze(b, "design", "start", case=case)
                self.assertEqual(out["fixed_width_bits"], 0 if useful(x) else 1)
                self.assertEqual(out["case"]["possible_answers"], 1 if useful(x) else 2)
                self.assertFalse(out["proof_replayed"])

    def test_parameters(self):
        for x, mode in ((-1,"wrong"), (66,"wrong"), (True,"blank"), (2,"both")):
            with self.assertRaises(ValueError):
                mixed.board(x, mode)


if __name__ == "__main__":
    unittest.main()
