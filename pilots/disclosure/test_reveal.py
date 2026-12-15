"""An independent search over every binary reading, answer and code on four states."""
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from math_shelf import Shelf, fingerprint
from reveal import analyze, answer_only_bit, chapter, record

DESK = (HERE / "print-desk.json").read_bytes()


def sample(f, g, h):
    return {"questions": ["g", "h"], "states": [
        {"id": str(i), "reading": str(x), "answers": {"g": str(y), "h": str(z)}}
        for i, (x, y, z) in enumerate(zip(f, g, h, strict=True))]}


class Disclosure(unittest.TestCase):
    def test_all_four(self):
        binary = list(product(range(2), repeat=4))
        pairs = list(product(range(4), repeat=2))
        for f, g in product(binary, repeat=2):
            # Search every one-bit encoder and test the reconstruction condition directly.
            codes = [r for r in binary if all(f[i] != f[j] or r[i] != r[j] or g[i] == g[j]
                                             for i, j in pairs)]
            self.assertTrue(codes)
            width = int((0, 0, 0, 0) not in codes)
            for h in binary:
                def knows(i, r):
                    return all(f[j] != f[i] or r[i] != r[j] or h[j] == h[i] for j in range(4))

                b = sample(f, g, h)
                report = analyze(b, "g", "h")
                before = {i for i in range(4) if knows(i, (0,)*4)}
                forced = {i for i in range(4) if all(knows(i, r) for r in codes)}
                self.assertEqual(report["fixed_width_bits"], width)
                self.assertEqual(report["already_known"], len(before))
                self.assertEqual(report["newly_determined"], len(forced-before))
                self.assertEqual(report["still_open"], 4-len(forced))
                for i in range(4):
                    c = analyze(b, "g", "h", case=str(i))["case"]
                    self.assertEqual(c["together"] == 1, i in forced)

    def test_every_graph_on_five_answers(self):
        edges = list(combinations(range(5), 2))
        for take in product([False, True], repeat=len(edges)):
            pairs = [e for e, use in zip(edges, take) if use]
            brute = any(all(bits[i] != bits[j] for i, j in pairs)
                        for bits in product([0, 1], repeat=5))
            self.assertEqual(answer_only_bit([set(e) for e in pairs]), brute)
        self.assertFalse(answer_only_bit([{0, 1, 2}]))
        self.assertTrue(answer_only_bit([{0}, {1}, {0, 1}]))

    def test_three_ties(self):
        b = sample([0, 0, 1, 1, 2, 2], [0, 1, 1, 2, 2, 0], list(range(6)))
        r = analyze(b, "g", "h")
        self.assertEqual(r["fixed_width_bits"], 1)
        self.assertFalse(r["answer_only_one_bit_suffices"])
        b["states"].pop()
        self.assertTrue(analyze(b, "g", "h")["answer_only_one_bit_suffices"])

    def test_combination(self):
        data = json.loads(DESK)
        report = analyze(data, "room", "volunteer", case="slot-1")
        self.assertEqual(report["only_together"], 4)
        self.assertEqual(report["case"], {"cases_at_reading": 2, "possible_answers": 2, "before": 2,
                                          "answer_alone": 2, "together": 1, "status": "newly_determined"})
        self.assertEqual(analyze(data, "open", "volunteer")["still_open"], 4)
        self.assertEqual(analyze(data, "room", "volunteer", ["room"])["already_known"], 4)
        self.assertEqual(analyze(data, "room", "volunteer", ["room"])["fixed_width_bits"], 0)
        with self.assertRaises(ValueError):
            chapter(report, fingerprint(DESK))

    def test_neither_all_nor_nothing(self):
        b = sample([1]*4, [1, 1, 1, 0], [3, 4, 4, 5])
        r = analyze(b, "g", "h", case="0")
        self.assertEqual((r["narrowed_open"], r["newly_determined"]), (3, 1))
        self.assertEqual((r["case"]["before"], r["case"]["together"]), (3, 2))
        self.assertEqual(r["only_together"], 0)

    def test_common_state_is_an_assumption(self):
        # Four states form one base reading. Either field alone leaves two
        # sources, their intersection names one. A fifth state is separate.
        data = sample(["a"]*4 + ["b"], [0, 1, 0, 1, 2], list(range(5)))
        data["questions"].append("prior")
        for row, v in zip(data["states"], [0, 0, 1, 1, 0], strict=True):
            row["answers"]["prior"] = str(v)
        r = analyze(data, "g", "h", ["prior"], case="2")
        link = r["link_comparison"]
        self.assertEqual(link["possible_pairs"], 17)
        self.assertEqual(link["new_determinations_requiring_link"], 4)
        self.assertFalse(link["link_verified"])
        self.assertEqual((r["case"]["together"], r["case"]["separate_sources"]), (1, 2))
        s = analyze(data, "g", "h", ["h"])["link_comparison"]
        self.assertEqual((s["determinations_requiring_link"], s["new_determinations_requiring_link"]), (4, 0))

    def test_separate_source_products(self):
        # Explicitly build all pairs with equal base reading and project onto
        # the current state. Compare each diagonal observation to the shortcut.
        for f, g, k in product(list(product("01", repeat=3)), repeat=3):
            data = sample(f, g, ["a","b","c"])
            data["questions"].append("prior")
            for row, label in zip(data["states"], k, strict=True):
                row["answers"]["prior"] = label
            pairs = [(i,j) for i,j in product(range(3), repeat=2) if f[i] == f[j]]
            for x in range(3):
                out = analyze(data, "g", "h", ["prior"], case=str(x))
                options = {j for i,j in pairs if f[j]==f[x] and g[j]==g[x] and k[i]==k[x]}
                self.assertEqual(out["case"]["separate_sources"], len(options))
                self.assertEqual(out["link_comparison"]["possible_pairs"], len(pairs))

    def test_missing(self):
        b = json.loads(DESK)
        for broken in [{}, {**b, "states": []}, {**b, "states": b["states"]*2},
                       {**b, "questions": b["questions"]*2}, {**b, "states": [None]}]:
            with self.assertRaises(ValueError):
                analyze(broken, "room", "volunteer")
        for value in [None, "", "  ", False, 0, {}, []]:
            broken = deepcopy(b)
            broken["states"][2]["answers"]["room"] = value
            with self.assertRaises(ValueError):
                analyze(broken, "open", "volunteer", ["room"])
        for k in [{"case": "absent"}, {"keep": ["missing"]}]:
            with self.assertRaises(ValueError):
                analyze(b, "room", "volunteer", **k)

    def test_cli(self):
        def invoke(data, *flags):
            return subprocess.run([sys.executable, "-B", ROOT / "reveal.py", "-", "room",
                                   "--sensitive", "volunteer", *flags], input=data, capture_output=True)

        for bad in [b'{"states":[],"states":[]}', b'{"error":NaN}', b'[]', b'not a board']:
            p = invoke(bad)
            self.assertTrue(p.returncode)
            self.assertFalse(p.stdout)
        self.assertTrue(invoke(DESK, "--case", "slot-1", "--record").returncode)
        result = invoke(DESK, "--record")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any(word in result.stdout for word in [b"Robin", b"slot-1", b"garden", b"morning"]))
        packet = json.loads(result.stdout)
        self.assertEqual(packet, record(chapter(analyze(json.loads(DESK), "room", "volunteer"), fingerprint(DESK))))
        self.assertEqual(packet["index_sha256"], fingerprint(invoke(DESK, "--chapter").stdout))
        self.assertEqual(packet["entry"]["board_sha256"], fingerprint(DESK))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "aggregate.json"
            path.write_bytes(result.stdout)
            self.assertEqual(Shelf(path).read("disclosure.preview")["record"]["entry"], packet["entry"])


if __name__ == "__main__":
    unittest.main()
