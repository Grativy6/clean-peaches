"""Compare repeated requests with a direct enumeration of complete transcripts."""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from math_shelf import fingerprint
from return_path import preview

SAMPLE = json.loads((HERE/"shifts.json").read_bytes())
QUESTIONS = ["heads", "tails"]


def trial(data, **kwargs):
    return preview(data, "room", "shift", QUESTIONS, **kwargs)


class TestReturn(unittest.TestCase):
    def test_shifts(self):
        r = trial(SAMPLE, visits=1)
        self.assertEqual((r["by_arrival"], r["by_request_possible"]), (0, 0))
        self.assertTrue(r["one_bit_possible"])
        r = trial(SAMPLE, visits=4, case="slot-3")
        self.assertEqual((r["worst_fresh"], r["worst_reuse"]), ("7/8", "0"))
        self.assertEqual((r["by_request_possible"], r["by_request_certain"]), (2, 0))
        self.assertEqual(r["case"]["identifiable_after_fresh"], "7/8")
        self.assertEqual(trial(SAMPLE, case="slot-1", visits=9)["case"]["identifiable_after_fresh"], "0")
        self.assertEqual(preview(SAMPLE, "room", "shift", ["heads"])["by_request_certain"], 2)

    def test_every_transcript(self):
        # Every choice of a singleton or pair of requests from a three-symbol alphabet.
        options = ["aa", "bb", "cc", "ab", "ac", "bc"]
        data = deepcopy(SAMPLE)
        for rules in product(options, repeat=3):
            for i, row in enumerate(data["states"]):
                row["answers"]["heads"], row["answers"]["tails"] = rules[i//2]
            for n in range(1, 5):
                for i, rule in enumerate(rules):
                    r = trial(data, visits=n, case=f"slot-{2*i+1}")
                    for reuse in [False, True]:
                        cases = defaultdict(set)
                        for j, other in enumerate(rules):
                            for t in product(other, repeat=1 if reuse else n):
                                cases[t].add(j)
                        traces = list(product(rule, repeat=1 if reuse else n))
                        count = sum(len(cases[t]) == 1 for t in traces)
                        actual = r["case"]["identifiable_after_" + ("reuse" if reuse else "fresh")]
                        self.assertEqual(Fraction(actual), Fraction(count, len(traces)))

    def test_arrival_and_no_call(self):
        data = deepcopy(SAMPLE)
        data["states"] = data["states"][:3]
        r = trial(data, case="slot-3")
        self.assertEqual((r["states"], r["callers"], r["already_known"], r["by_arrival"]), (3, 2, 1, 1))
        self.assertEqual(r["case"], {"calls": False})
        self.assertIsNone(r["worst_fresh"])
        self.assertEqual(trial(data, everyone=True)["by_arrival"], 0)
        data["states"] = data["states"][::2]
        r = trial(data)
        self.assertEqual(r["callers"], 0)
        self.assertIsNone(r["one_bit_possible"])
        self.assertIsNone(r["worst_reuse"])

    def test_answer_validity(self):
        data = deepcopy(SAMPLE)
        data["states"][2]["answers"]["room"] = "gallery"
        self.assertTrue(trial(data)["one_bit_possible"])
        data["states"][5]["answers"]["room"] = "gallery"
        for row in data["states"]:
            row["answers"].update(heads="same", tails="same")
        # Three two-answer desks form a triangle.
        self.assertFalse(trial(data)["one_bit_possible"])

    def test_same_sensitive_value(self):
        data = deepcopy(SAMPLE)
        for row in data["states"]:
            row["answers"]["shift"] = "public"
        self.assertEqual(trial(data)["already_known"], 6)
        self.assertIsNone(trial(data)["worst_fresh"])

    def test_invalid(self):
        broken = deepcopy(SAMPLE)
        broken["states"][0]["answers"]["tails"] = "other"
        with self.assertRaisesRegex(ValueError, "same retained reading"):
            trial(broken)
        for times in (True, 0, -1, 1025, 1.5):
            with self.assertRaises(ValueError):
                trial(SAMPLE, visits=times)
        for fields in [[], ["heads"]*3, ["bad"]]:
            with self.assertRaises(ValueError):
                preview(SAMPLE, "room", "shift", fields)
        for v in (None, [], 0, ""):
            broken["states"][0]["answers"]["tails"] = v
            with self.assertRaises(ValueError):
                trial(broken)
        with self.assertRaises(ValueError):
            trial(SAMPLE, case="unknown")

    def test_cli(self):
        raw = (HERE/"shifts.json").read_bytes()
        def run(*args, data=raw):
            return subprocess.run([sys.executable, "-B", ROOT/"return_path.py", "-", "room",
                                   "--sensitive", "shift", "--ask", "heads", "--ask", "tails",
                                   "--visits", "4", *args], input=data, capture_output=True)
        for bad in [b'{"states":[],"states":[]}', b'[]', b'{"extra":NaN}']:
            p = run(data=bad)
            self.assertTrue(p.returncode)
            self.assertFalse(p.stdout)
        self.assertTrue(run("--case", "slot-3", "--record").returncode)
        result = run("--record")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any(v in result.stdout for v in [b"morning", b"garden", b"slot-3", b"midday"]))
        packet = json.loads(result.stdout)
        self.assertEqual(packet["index_sha256"], fingerprint(run("--chapter").stdout))
        self.assertEqual(packet["entry"]["board_sha256"], fingerprint(raw))
        self.assertEqual(packet["entry"]["report"], trial(SAMPLE, visits=4))


if __name__ == "__main__":
    unittest.main()
