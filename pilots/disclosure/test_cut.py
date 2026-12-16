"""Control the questions against all actual cuts, then test the existing reader."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import cut
import reveal


class ExactCut(unittest.TestCase):
    def test_every_answer(self):
        for n in range(4, 9):
            m = 2**(n-2)
            for original in (True, False):
                q = [1, m, 3*m+1, 4*m if original else 2*m+1]
                states = cut.board(n, original)["states"]
                self.assertEqual(len(states), 27*m)
                self.assertEqual(len(set(s["id"] for s in states)), 27*m)
                seen = {}
                for s in states:
                    label, loss, start = s["id"].split("-")
                    d, j = int(loss), int(start)
                    self.assertTrue(m <= d <= m+2 and 0 <= j <= 4*m-d)
                    self.assertEqual(s["answers"], {"design": label, "length": loss, "start": start})
                    a = {"A": 1, "B": m, "C": 2*m}[label]
                    b = 4*m+1-a
                    word = ""
                    for x in q:
                        index = x - int(a < x) - int(b < x)
                        word += "N" if x in (a, b) or j <= index < j+d else "Y"
                    self.assertEqual(s["reading"], f"{n} visits, ordered questions {q}, replies {word}")
                    seen.setdefault((d, word), set()).add(label)
                ties = {d for (d, _), labels in seen.items() if len(labels) > 1}
                self.assertEqual(ties, set() if original else {m, m+2})

    def test_length_is_evidence(self):
        board = cut.board()
        result = reveal.analyze(board, "length", "design")
        self.assertEqual([result[key] for key in
                          ("states", "already_known", "only_together", "still_open")],
                         [432, 378, 34, 20])
        for case, word in [("C-17-0", "NNYN"), ("A-18-15", "NNYN"),
                           ("C-16-0", "NYYN"), ("A-16-17", "NYYN")]:
            state = next(s for s in board["states"] if s["id"] == case)
            self.assertTrue(state["reading"].endswith(word))
            answer = reveal.analyze(board, "length", "design", case=case)
            self.assertEqual(answer["case"]["before"], 2)
            self.assertEqual(answer["case"]["together"], 1 if "-17-" in case else 2)
            self.assertFalse(answer["proof_replayed"])
        ordinary = reveal.analyze(cut.board(original=True), "length", "design", case="C-17-0")
        self.assertEqual(ordinary["case"]["before"], 1)
        self.assertGreater(reveal.analyze(board,"length","start",case="C-17-0")["case"]["together"],1)

    def test_boundary(self):
        for value in (3, 9, 6.0, True):
            with self.assertRaises(ValueError):
                cut.board(value)


if __name__ == "__main__":
    unittest.main()
