"""Read-only exchange tests. Fixtures are synthetic and do not assert a proof."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from math_shelf import Shelf, ShelfError, MAP_URI, human


def example(key="test.ring"):
    return {
        "profile": "clean-peaches.lookup/1", "index": "sample.json",
        "index_sha256": "sha256:" + "c"*64,
        "chapter": {"chapter": "Test on a circle", "revision": 1, "origin": None},
        "entry": {"key": key, "question": "What does the meter measure?",
                  "given": "Positive radius.", "answer": "A signed component.",
                  "limit": "Not an angular average.", "source": "Example.lean",
                  "declaration": "Example.component", "tags": ["rotation", "θ"],
                  "details": {"threshold": None, "proof_replayed": True}},
    }


class TestShelf(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "shelf.json"

    def save(self, value):
        self.path.write_text(json.dumps(value), encoding="utf-8")
        return Shelf(self.path)

    def test_bare_record_includes_scope_and_keeps_unknown_fields(self):
        row = example()
        row["entry"]["source"] = "does/not/exist.lean"
        s = self.save(row)
        result = s.read("test.ring")
        self.assertEqual(result["record"], row)
        self.assertFalse(result["proof_replayed"])
        self.assertEqual(result["authorization"], "not evaluated")
        self.assertEqual(s.digest, "sha256:" + hashlib.sha256(self.path.read_bytes()).hexdigest())
        for name in ("question", "given", "answer", "limit", "source", "declaration"):
            self.assertIn(row["entry"][name], human(result))
        self.assertNotIn("checkpoint", result["record"])

    def test_index_words_ambiguity_and_pages(self):
        rows = [example("sensor."+str(i)) for i in range(9)]
        s = self.save(rows)
        first = s.find("θ rotation")
        second = s.find("angular", first["next_offset"])
        self.assertEqual(first["total"], 9)
        self.assertEqual(len(first["hits"]), 8)
        self.assertEqual(second["hits"][0]["key"], "sensor.8")
        self.assertIsNone(second["next_offset"])
        self.assertEqual(s.find("Example.component")["total"], 9)
        self.assertEqual(s.find("absent")["hits"], [])
        self.assertEqual(set(first["hits"][0]), {"question", "key"})
        for key in ("Example.component", "../sample", "sensor.10"):
            with self.assertRaises(ShelfError):
                s.read(key)
        with self.assertRaises(ShelfError):
            s.find("???")
        with self.assertRaises(ShelfError):
            s.find("meter", -1)

    def test_grouped_lookup_one_check_preserves_order_and_current_snapshot(self):
        rows = [example("first"), example("second")]
        shelf = self.save(rows)
        with patch("math_shelf._read", return_value=self.path.read_bytes()) as read:
            result = shelf.read(["second", "first"], shelf.digest)
            read.assert_called_once_with(self.path)
        self.assertEqual(result["records"], rows[::-1])
        self.assertNotIn("record", result)
        self.assertEqual(shelf.read(["first"])["records"], rows[:1])
        self.assertEqual(result["proof_replayed"], False)
        self.assertEqual(result["authorization"], "not evaluated")
        result["records"][0]["entry"]["details"]["threshold"] = 123
        self.assertEqual(shelf.read("second")["record"], rows[1])
        altered = shelf.read("first")
        altered["record"]["entry"]["given"] = "Different"
        self.assertEqual(shelf.read("first")["record"], rows[0])
        for keys in ([], ["first", "unknown"], ["first", "first"], [1], None, ["first", []]):
            with self.assertRaises(ShelfError):
                shelf.read(keys)
        with self.assertRaisesRegex(ShelfError,"digest mismatch"):
            shelf.read(["first","second"], "sha256:"+"0"*64)
        self.path.write_bytes(self.path.read_bytes()+b" ")
        with self.assertRaisesRegex(ShelfError,"changed"):
            shelf.read(["second","first"])

    def test_grouped_command_compares_only_selected_rows_without_partial_output(self):
        path = Path(__file__).with_name("ring.json")
        rows = json.loads(path.read_bytes())
        self.save(rows[::-1]+[example()])
        cmd = [sys.executable, "-S", "-B", str(ROOT/"math_shelf.py"), str(path),
               "--read", "ring.cost", "--read", "ring.turn", "--against", str(self.path)]
        result = json.loads(subprocess.check_output(cmd+["--json"]))
        self.assertEqual(result["records"], rows[::-1])
        self.assertIn("matching_record_in",result)
        output = subprocess.check_output(cmd).decode("utf-8")
        self.assertLess(output.index(rows[1]["entry"]["question"]),
                        output.index(rows[0]["entry"]["question"]))
        rows[0]["entry"]["limit"] = "Changed after packing"
        self.save(rows)
        fail = subprocess.run(cmd,capture_output=True)
        self.assertNotEqual(fail.returncode,0)
        self.assertEqual(fail.stdout,b"")
        self.assertIn(b"ring.turn",fail.stderr)

    def test_edition_change_and_restore(self):
        s = self.save(example())
        original = self.path.read_bytes()
        with self.assertRaisesRegex(ShelfError, "digest mismatch"):
            Shelf(self.path, "sha256:" + "0"*64)
        other = self.save(example("new"))
        for check in (lambda: s.find("meter"), s.describe, lambda: s.read("test.ring"),
                      lambda: other.read("new", s.digest)):
            with self.assertRaises(ShelfError):
                check()
        self.path.write_bytes(original)
        self.assertEqual(s.read("test.ring", s.digest)["record"], example())
        self.path.unlink()
        with self.assertRaisesRegex(ShelfError, "unavailable"):
            s.describe()

    def test_malformed_shelves_are_not_partially_loaded(self):
        r = example()
        for bad in [[], [r,r], [r,{}], {**r, "profile": "other"},
                    {**r, "index_sha256": "wrong"}, {**r, "checkpoint": {"file": "x"}},
                    {**r, "chapter": {"chapter": "x", "revision": True}},
                    {**r, "entry": {**r["entry"], "limit": ""}},
                    {**r, "entry": {**r["entry"], "tags": "wrong"}},
                    {**r, "corrupt": "\ud800"}]:
            with self.subTest(kind=type(bad)), self.assertRaises(ShelfError):
                self.save(bad)
        for payload in [b'{"a":1,"a":2}', b'{"x":{"a":1,"\\u0061":2}}',
                        b'{"x":1e9999}', b'[NaN]', b'\xff', b'']:
            self.path.write_bytes(payload)
            with self.assertRaises(ShelfError):
                Shelf(self.path)

    def test_exact_measurements_cannot_silently_round(self):
        row = example()
        row["entry"]["extra"] = "NUMBER"
        template = json.dumps(row)
        for number in ("1e9999", "1e-9999", "1.00000000000000001", "0e9999999999999999999999999"):
            self.path.write_text(template.replace('"NUMBER"', number), encoding="utf-8")
            with self.assertRaises(ShelfError):
                Shelf(self.path)
        self.path.write_text(template.replace('"NUMBER"', "12345678901234567890123456789"),
                             encoding="utf-8")
        self.assertEqual(Shelf(self.path).read("test.ring")["record"]["entry"]["extra"],
                         12345678901234567890123456789)

    def test_cli_without_site_packages(self):
        s = self.save(example())
        command = [sys.executable, "-B", "-S", str(ROOT/"math_shelf.py"), str(self.path)]
        result = subprocess.check_output(command + ["--read","test.ring","--expect",s.digest,"--json"])
        self.assertEqual(json.loads(result), s.read("test.ring"))
        failed = subprocess.run(command + ["--read","missing"], capture_output=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(failed.stdout, b"")
        self.assertIn(b"Unknown question", failed.stderr)

    def test_independent_record_or_shelf(self):
        row = example()
        other = self.path.with_name("other.json")
        other.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
        cmd = [sys.executable, "-B", "-S", str(ROOT/"math_shelf.py"), str(self.path),
               "--read", "test.ring", "--against", str(other)]
        s = self.save([row, example("not.shared")])
        got = json.loads(subprocess.check_output(cmd + ["--json"]))
        self.assertNotEqual(s.digest, got["matching_record_in"])
        self.assertEqual(Shelf(other).digest, got["matching_record_in"])
        self.assertFalse(got["proof_replayed"])
        for field in ("given", "answer", "limit", "declaration", "source"):
            self.save({**row, "entry": {**row["entry"], field: "changed"}})
            wrong = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(wrong.returncode, 0)
            self.assertIn(("entry."+field).encode(), wrong.stderr)
            self.assertEqual(wrong.stdout, b"")
        for bad in [{**row, "index_sha256": "sha256:"+"1"*64},
                    {**row, "chapter": {**row["chapter"], "revision": 2}},
                    {**row, "entry": {**row["entry"], "details": {"threshold": None,
                                                                "proof_replayed": 1}}},
                    example("other.key")]:
            self.save(bad)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_interval_client_keeps_the_ignored_source_with_the_result(self):
        view = Shelf(Path(__file__).with_name("route.json")).read("interval.survives")
        row = view["record"]["entry"]
        self.assertEqual(row["input"]["scope"], "test-line")
        self.assertEqual(row["input"]["ignored"], [1, 1])
        self.assertEqual(row["result"], {"survives": True, "witness": [1, 2]})
        self.assertIn("More than one", human(view))
        self.assertFalse(view["proof_replayed"])

    def test_generated_partial_reading(self):
        shelf = Shelf(Path(__file__).with_name("allowance.json"))
        result = shelf.read("split.allowance")
        row = result["record"]
        self.assertFalse(result["proof_replayed"])
        self.assertNotIn("checkpoint", row)
        e = row["entry"]
        self.assertEqual(e["input"], {"cap": 318, "total": 137})
        self.assertEqual(e["verdict"], "split")
        self.assertEqual(e["turn_cut_if_split"], 60)
        self.assertIn("Both answers", human(result))
        for d in range(69):
            self.assertEqual(21747000 * 319 * 137 <= (995499 - 150*137 - d)**2,
                             d < e["turn_cut_if_split"])

    def test_read_two_tests_on_the_same_observations(self):
        shelf = Shelf(Path(__file__).with_name("overlap-shelf.json"))
        keys = ["split.first137", "split.total137", "detour.cost", "spectral.sign",
                "spectral.overlap"]
        result = shelf.read(keys)
        self.assertFalse(result["proof_replayed"])
        entries = [row["entry"] for row in result["records"]]
        self.assertEqual(entries[0]["given"], entries[1]["given"])
        self.assertIn("60 of 69", entries[0]["answer"])
        self.assertIn("All 69", entries[1]["answer"])
        self.assertIn("12,122", entries[2]["answer"])
        self.assertIn("19 and 18", entries[3]["answer"])
        self.assertIn("every odd prime", entries[4]["answer"])
        rendered = human(result)
        self.assertEqual(rendered.count("Evidence described by the source"), len(keys))
        for e in entries:
            self.assertIn(e["evidence"], rendered)
        self.assertIn("No proof ran here.", rendered)
        self.assertTrue(all("checkpoint" not in r for r in result["records"]))

    def test_unstructured_evidence_is_still_carried(self):
        row = example()
        row["entry"]["evidence"] = {"status": "proposed"}
        view = self.save(row).read("test.ring")
        self.assertEqual(view["record"], row)
        self.assertNotIn("Evidence described by the source", human(view))

    def test_where_a_condition_came_from(self):
        from math_shelf import compare
        row = example()
        row["entry"]["route"] = {"guard": "Scale is nonzero", "guard_origin": "derived",
                                 "reopen": "Change the unit assumption."}
        a = self.save(row)
        result = a.read("test.ring")
        self.assertFalse(result["proof_replayed"])
        self.assertIn("(derived)", human(result))
        self.assertIn("Scale is nonzero", human(result))
        self.assertIn("Change the unit", human(result))
        self.assertEqual(a.find("derived nonzero")["total"], 1)
        row["entry"]["route"]["guard_origin"] = "supplied"
        b = self.save(row)
        self.assertIn("(supplied)", human(b.read("test.ring")))
        with self.assertRaisesRegex(ShelfError, "entry.route.guard_origin"):
            compare(result, b)
        del row["entry"]["route"]["guard_origin"]
        c = self.save(row)
        self.assertIn("origin unreported", human(c.read("test.ring")))
        with self.assertRaisesRegex(ShelfError, "entry.route.guard_origin"):
            compare(result, c)

    def test_nontext_route_metadata_is_carried_as_data(self):
        row = example()
        row["entry"]["route"] = {"guard": ["A", "B"], "guard_origin": False}
        answer = self.save(row).read("test.ring")
        self.assertEqual(answer["record"], row)
        self.assertNotIn("Condition described", human(answer))

    def test_worked_example(self):
        tested = Shelf(Path(__file__).with_name("ring.json"))
        self.assertEqual(tested.describe()["questions"], 2)
        self.assertEqual(tested.find("exterior energy")["hits"][0]["key"], "ring.turn")
        record = tested.read("ring.turn")["record"]
        self.assertEqual(record["entry"]["declaration"], "RingLab.example_max")
        self.assertIn("2√3", record["entry"]["answer"])
        with self.assertRaises(ShelfError):
            tested.read("ring.point")


class TestTransport(unittest.IsolatedAsyncioTestCase):
    async def test_search_read_return_and_stale_session(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        from pydantic import AnyUrl

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "math.json"
            original = json.dumps([example(), example("other")]).encode("utf-8")
            path.write_bytes(original)
            digest = "sha256:"+hashlib.sha256(original).hexdigest()
            launch = StdioServerParameters(command=sys.executable,
                args=["-B", str(ROOT/"math_shelf.py"), str(path), "--mcp"])
            async with stdio_client(launch) as (a,b), ClientSession(a,b) as session:
                hello = await session.initialize()
                self.assertIn(MAP_URI, hello.instructions)
                self.assertNotIn("test.ring", hello.instructions)
                tools = (await session.list_tools()).tools
                self.assertEqual({t.name for t in tools}, {"find_math","read_math"})
                self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                resource = await session.read_resource(AnyUrl(MAP_URI))
                self.assertEqual(json.loads(resource.contents[0].text)["shelf_sha256"], digest)
                found = await session.call_tool("find_math", {"query": "rotation"})
                self.assertEqual(found.structuredContent["total"], 2)
                args = {"key":"test.ring","shelf_sha256":digest}
                got = await session.call_tool("read_math", args)
                self.assertEqual(got.structuredContent["record"], example())
                self.assertFalse(got.structuredContent["proof_replayed"])
                many = {"key":["other","test.ring"],"shelf_sha256":digest}
                response = await session.call_tool("read_math", many)
                self.assertFalse(response.isError)
                self.assertEqual(response.structuredContent["records"], [example("other"), example()])
                self.assertNotIn("record",response.structuredContent)
                for keys in (["other","absent"], [], ["other","other"]):
                    rejected = await session.call_tool("read_math", {"key":keys})
                    self.assertTrue(rejected.isError)
                    self.assertIsNone(rejected.structuredContent)
                path.write_bytes(original+b" ")
                for tool, params in [("find_math",{"query":"meter"}),("read_math",args),("read_math",many)]:
                    bad = await session.call_tool(tool,params)
                    self.assertTrue(bad.isError)
                    self.assertIn("changed",bad.content[0].text)
                path.write_bytes(original)
                again = await session.call_tool("read_math", args)
                self.assertEqual(got.structuredContent, again.structuredContent)
            path.write_text(json.dumps([example("v2")]),encoding="utf-8")
            async with stdio_client(launch) as (a,b), ClientSession(a,b) as session:
                await session.initialize()
                stale = await session.call_tool("read_math",{"key":"v2","shelf_sha256":digest})
                self.assertTrue(stale.isError)
                self.assertIn("digest mismatch",stale.content[0].text)
                good = await session.call_tool("read_math",{"key":"v2"})
                self.assertEqual(good.structuredContent["record"],example("v2"))


if __name__ == "__main__":
    unittest.main()
