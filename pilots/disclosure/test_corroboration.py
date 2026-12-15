"""Check the second claim without revising either original report."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import changes
import corroboration as c
from gaps import load


class TestReports(unittest.TestCase):
    def setUp(self):
        self.data = load(HERE / "reports.json")

    def test_three_outcomes_for_agreement(self):
        original = deepcopy(self.data)
        full = c.board(self.data)
        self.assertEqual(original, self.data)
        self.assertEqual([r["answers"]["second"] for r in full["states"]],
                         ["yes", "no", "no", "open"])
        pair = dict(full, states=full["states"][:2])
        report = changes.analyze(full, "second", by=["match"], case="fresh",
                                 show=True, against=pair)
        self.assertEqual(report["case"]["baseline_answers"], ["yes"])
        self.assertEqual(report["case"]["answers"], ["no", "open", "yes"])
        self.assertFalse(report["link_verified"])
        for state in full["states"]:
            result = changes.analyze(full, "second", by=["route"], case=state["id"], show=True)
            self.assertEqual(result["case"]["answers"], [state["answers"]["second"]])

    def test_question_scope_and_backflow(self):
        case = self.data["cases"][0]
        other = deepcopy(self.data["cases"][1])
        before = c.board(self.data)
        # A single upstream draft supplies an answer to both otherwise separate desks.
        case["parents"]["A"].append("sender")
        case["parents"]["B"].append("wrapper")
        case["parents"]["wrapper"] = ["sender"]
        after = c.board(self.data)
        self.assertEqual(before["states"][1:], after["states"][1:])
        self.assertEqual(self.data["cases"][1], other)
        self.assertEqual(c.evaluate(case)["overlap"], "shared")
        self.assertEqual(c.evaluate(case)["match"], "yes")
        self.assertEqual(c.evaluate(case)["second"], "no")
        case["parents"]["wrapper"] = ["someone-else"]
        self.assertEqual(c.evaluate(case)["second"], "open")

    def test_loops_diamonds_and_long_chains(self):
        case = self.data["cases"][0]
        parents = case["parents"]
        parents.update(A=["p", "q"], p=["trial"], q=["trial"])
        self.assertEqual(c.evaluate(case)["second"], "yes")
        parents["q"].append("A")
        self.assertEqual(c.evaluate(case)["second"], "open")
        parents["q"] = ["0"]
        parents.update({str(i): [str(i + 1)] for i in range(3000)})
        parents["3000"] = ["trial"]
        self.assertEqual(c.evaluate(case)["second"], "yes")
        parents["3000"] = ["B"]
        self.assertEqual(c.evaluate(case)["second"], "no")

    def test_each_small_graph_against_fixed_point(self):
        # Three nodes, each with any subset of five parents. No parents means missing.
        nodes, roots = "ABx", {"L", "R"}
        choices = [{n for i, n in enumerate("ABxLR") if mask >> i & 1} for mask in range(32)]
        for edges in product(choices, repeat=3):
            graph = dict(zip(nodes, edges))
            parents = {k: v for k, v in graph.items() if v}
            closed = set(roots)
            reach = {k: {k} for k in nodes}
            for _ in nodes:
                closed |= {k for k, v in parents.items() if v <= closed}
                for k in nodes:
                    reach[k] |= set().union(*(graph.get(v, set()) for v in reach[k]))
            for start in "AB":
                self.assertEqual(c.trace(start, parents, roots), (reach[start], start in closed))

    def test_invalid_inputs(self):
        case = self.data["cases"][0]
        for bad in (dict(case, roots=["trial", "trial"]), dict(case, B=""),
                    dict(case, roots=["A"]), dict(case, extra="yes"),
                    dict(case, parents={"x": []}), dict(case, parents={"trial": ["x"]}),
                    dict(case, parents={"A": "trial"})):
            with self.assertRaises(ValueError):
                c.evaluate(bad)
        with self.assertRaises(ValueError):
            c.board(dict(self.data, cases=[case, case]))

    def test_cli(self):
        def run(text):
            return subprocess.run([sys.executable, "-B", str(ROOT / "corroboration.py"), "-", "--board"],
                                  input=text, text=True, capture_output=True)
        output = run(json.dumps(self.data))
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertEqual(json.loads(output.stdout), c.board(self.data))
        self.assertNotIn("trial", output.stdout)
        self.assertNotIn("ledger", output.stdout)
        bad = run('{"question":"a","question":"b","cases":[]}')
        self.assertNotEqual(bad.returncode, 0)
        self.assertFalse(bad.stdout)
        self.assertIn("Repeated field", bad.stderr)


if __name__ == "__main__":
    unittest.main()
