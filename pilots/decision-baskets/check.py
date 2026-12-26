"""Try to pass an incorrect comparison while preserving its aggregate score."""
from copy import deepcopy
from pathlib import Path
import json
import unittest

import audit


class TestComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.counts, cls.words = audit.replay()
        cls.receipt = json.loads(audit.read("comparison.json"))
        cls.choices = json.loads(audit.read("choices.json"))

    def test_order_observations(self):
        raw = (Path(__file__).resolve().parent / "pairs.tsv").read_bytes()
        self.assertEqual(raw, audit.pairs(self.rows).encode("ascii"))
        self.assertEqual(self.counts, [348, 24, 24, 324])

    def test_same_margins_do_not_settle_the_claim(self):
        false = deepcopy(self.receipt)
        false["totals"] = [372, 0, 0, 348]
        false["changes"] = 0
        with self.assertRaisesRegex(ValueError, "Different decisions"):
            audit.classify(self.rows, false)

    def test_witness_has_direction(self):
        false = deepcopy(self.receipt)
        false["blue_to_gold"]["order"] = false["gold_to_blue"]["order"]
        with self.assertRaisesRegex(ValueError, "Wrong direction"):
            audit.classify(self.rows, false)

    def test_a_copy_does_not_fill_a_missing_order(self):
        with self.assertRaisesRegex(ValueError, "Repeated or missing"):
            audit.classify(self.rows[:-1] + self.rows[:1], self.receipt)

    def test_same_group_different_path(self):
        blue = audit.table(audit.read("blue.tsv"))
        wrong = deepcopy(self.choices)
        path = next(x for x in wrong["paths"] if x["id"] == 29)
        path["path"] = list(self.words[27])
        with self.assertRaisesRegex(ValueError, "Wrong choice"):
            audit.verify_choices(blue, wrong)

    def test_repeated_and_nonminimal_have_separate_counts(self):
        wrong = deepcopy(self.choices)
        wrong.update(repeat=4, nonminimal=28)
        with self.assertRaisesRegex(ValueError, "Accounting"):
            audit.verify_choices(audit.table(audit.read("blue.tsv")), wrong)


if __name__ == "__main__":
    unittest.main()
