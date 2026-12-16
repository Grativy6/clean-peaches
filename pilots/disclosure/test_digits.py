"""Exercise the local reader, including the timing of the score."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import digits
import reveal


class Digits(unittest.TestCase):
    def test_six(self):
        board = digits.board()
        a, b, c = (s["answers"] for s in board["states"])
        self.assertEqual(a["split"], b["split"])
        self.assertNotEqual(a["ten"], b["ten"])
        self.assertEqual(b["seventeen"], c["seventeen"])
        self.assertEqual([x["saved"] for x in (a, b, c)], ["1", "2", "0"])
        self.assertEqual([x["square7"] for x in (a, b, c)], ["3", "1", "6"])
        for target in ("split", "seventeen"):
            self.assertEqual(reveal.analyze(board, target, "design")["still_open"], 2)
        for target in ("ten", "saved", "square7"):
            self.assertEqual(reveal.analyze(board, target, "design")["newly_determined"], 3)

    def test_lengths(self):
        for n in range(3, 13):
            rows = [s["answers"] for s in digits.board(n)["states"]]
            self.assertEqual(len({s["saved"] for s in rows}), 3)
            self.assertEqual(len({s["ten"] for s in rows}), 3)
            self.assertEqual(len({s["seventeen"] for s in rows}) < 3, n % 8 in (1, 2, 6))
            self.assertEqual(len({s["square7"] for s in rows}) == 3, n % 3 == 0)

    def test_damaged(self):
        for n in range(3, 13):
            length = 2**n
            for loss in (0, 1, length//2-1, length//2, length-3, length-2, length):
                board = digits.board(n, loss)
                groups = len({s["reading"] for s in board["states"]})
                self.assertEqual(groups, 3 if loss < length//2 else 2 if loss < length-2 else 1)
                for target in ("saved", "recomputed"):
                    answer = reveal.analyze(board, target, "design", case="B")
                    self.assertEqual(answer["case"]["together"], 1 if target == "saved" else
                                     4-groups)
                    self.assertFalse(answer["proof_replayed"])

    def test_invalid(self):
        for n, e in ((2, None), (13, 0), (6, -1), (6, 65), (6, False), (6.0, 0)):
            with self.assertRaises(ValueError):
                digits.board(n, e)


if __name__ == "__main__":
    unittest.main()
