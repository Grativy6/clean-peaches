"""Exercise the public stdio interface, including refusal to substitute another draft."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl

from read_consult import HERE, SERVER, session


class CatalogClientTests(unittest.TestCase):
    def test_optional_guides_from_an_empty_workspace(self):
        with TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            command = [sys.executable, "-B", str(HERE / "read_consult.py"), "--observations", str(workspace / "absent.json")]
            for options, filename in [(["--work-records"], "WORK-RECORDS.md"),
                                      (["--guide", "work-records"], "WORK-RECORDS.md"),
                                      (["--guide", "local-workflow"], "START-HERE.md")]:
                with self.subTest(options=options):
                    guide = subprocess.run([*command, *options], cwd=workspace, capture_output=True, text=True, encoding="utf-8", check=True)
                    self.assertEqual(guide.stdout, (SERVER.parent / filename).read_text(encoding="utf-8"))
            for options in [["--work-records", "w00-01"], ["--guide", "local-workflow", "w00-01"],
                            ["--guide", "local-workflow", "--work-records"]]:
                with self.subTest(options=options):
                    mixed = subprocess.run([*command, *options], cwd=workspace, capture_output=True)
                    self.assertEqual(mixed.returncode, 2)
                    self.assertFalse(mixed.stdout)
            self.assertEqual(list(workspace.iterdir()), [])

    def test_open_without_ticket(self):
        with TemporaryDirectory() as tmp:
            command = [sys.executable, "-B", str(HERE / "read_consult.py"),
                       "--observations", str(Path(tmp) / "absent.json")]
            note = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=True)
            data = subprocess.run([*command, "--format", "json"], capture_output=True, check=True)
        opening = json.loads(data.stdout)
        self.assertTrue(note.stdout.startswith(opening["orientation"]))
        self.assertIn(opening["catalog"]["subject"], note.stdout)
        self.assertIn("peaches://source-map", note.stdout)
        self.assertNotIn("receipt-archives/", note.stdout)

    def test_alternate_catalog_and_observation_path(self):
        catalog = HERE.parent / "consult-choice" / "catalog.json"
        command = [sys.executable, "-B", str(HERE / "read_consult.py"),
                   "maple-81", "--catalog", str(catalog)]
        matched = subprocess.run(command, capture_output=True, check=True)
        receipt = json.loads(matched.stdout)
        self.assertEqual(receipt["ticket"], "maple-81")
        self.assertEqual(receipt["recomputed_determinant"], 1_049_760)
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "observations.json"
            changed.write_bytes(b"{}")
            rejected = subprocess.run([*command, "--observations", str(changed)], capture_output=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn(b"Observation source digest mismatch", rejected.stderr)
            self.assertFalse(rejected.stdout)


class ConsultTests(unittest.IsolatedAsyncioTestCase):
    async def test_handshake_and_map_before_any_lookup(self):
        catalog = json.loads((HERE / "catalog.json").read_bytes())
        catalog["subject"] = "Test shelf / fiber B"
        catalog["open_question"] = "Archived question about the other fiber"
        with TemporaryDirectory() as tmp:
            index = Path(tmp) / "index.json"
            index.write_text(json.dumps(catalog), encoding="utf-8")
            launch = StdioServerParameters(command=sys.executable, args=[
                "-B", str(SERVER), str(index), str(Path(tmp) / "absent.json")])
            async with stdio_client(launch) as (reader, writer), ClientSession(reader, writer) as client:
                hello = await client.initialize()
                self.assertIn("one test input", hello.instructions)
                self.assertIn("peaches://source-map", hello.instructions)
                self.assertNotIn(catalog["subject"], hello.instructions)
                resources = await client.list_resources()
                uri = AnyUrl("peaches://source-map")
                self.assertIn(uri, [r.uri for r in resources.resources])
                for name, filename in [("work-records", "WORK-RECORDS.md"), ("local-workflow", "START-HERE.md")]:
                    guide_uri = AnyUrl(f"peaches://guides/{name}")
                    guide_entry = next(r for r in resources.resources if r.uri == guide_uri)
                    self.assertEqual(guide_entry.mimeType, "text/markdown")
                    self.assertNotIn(str(guide_uri), hello.instructions)
                    guide = (await client.read_resource(guide_uri)).contents[0]
                    self.assertEqual(guide.mimeType, "text/markdown")
                    self.assertEqual(guide.text, (SERVER.parent / filename).read_text(encoding="utf-8"))
                content = (await client.read_resource(uri)).contents[0]
                self.assertEqual(content.mimeType, "application/json")
                first = json.loads(content.text)
                self.assertEqual(first["orientation"], hello.instructions)
                self.assertEqual(first["catalog"]["subject"], catalog["subject"])
                self.assertEqual(first["catalog"]["basis"], catalog["basis"])
                self.assertEqual(first["catalog"]["expected_observation_sha256"], catalog["source_sha256"])
                self.assertEqual(first["observation_format"]["unmeasured_fields"], ["target_witness_coordinates"])
                tools = (await client.list_tools()).tools
                route = first["route"]
                tool = next(t for t in tools if t.name == route["tool"])
                self.assertEqual(route["arguments"], tool.inputSchema["required"])
                # The schema describes the shape of a row. Values and archived questions belong to a chosen ticket.
                for draft in catalog["drafts"]:
                    self.assertNotIn(draft["revision"], content.text)
                self.assertNotIn(catalog["open_question"], content.text)
                self.assertNotIn("recomputed_determinant", first)
                draft = catalog["drafts"][0]
                failed = await client.call_tool("consult", {"ticket": draft["ticket"], "subject": catalog["subject"],
                                                            "draft_sha256": draft["revision"]})
                self.assertTrue(failed.isError)
                self.assertIn("Observation source unavailable", failed.content[0].text)
                self.assertEqual((await client.read_resource(uri)).contents[0].text, content.text)

    async def test_receipts_and_source_failures(self):
        catalog = json.loads((HERE / "catalog.json").read_bytes())
        source = (HERE / "observations.json").read_bytes()
        with TemporaryDirectory() as tmp:
            index, observations = Path(tmp) / "index.json", Path(tmp) / "source.json"
            index.write_text(json.dumps(catalog), encoding="utf-8")
            observations.write_bytes(source)
            async with session(index, observations) as client:
                tools = await client.list_tools()
                self.assertEqual([tool.name for tool in tools.tools], ["consult"])
                for draft in catalog["drafts"]:
                    query = {"ticket": draft["ticket"], "subject": catalog["subject"], "draft_sha256": draft["revision"]}
                    result = await client.call_tool("consult", query)
                    self.assertFalse(result.isError)
                    record = result.structuredContent
                    self.assertEqual(record["draft_sha256"], draft["revision"])
                    self.assertEqual(record["source_row"], draft["row"])
                    expected = json.loads(source)[draft["row"]]
                    self.assertEqual(record["archived"], expected)
                    self.assertEqual(record["recomputed_determinant"], expected["determinant"])
                    self.assertEqual(record["audit_input"], [1, 0])
                    self.assertIsNone(record["target_witness_coordinates"])
                    self.assertEqual(record["coverage"], "one audit input")
                    self.assertEqual((await client.call_tool("consult", query)).structuredContent, record)
                for edit in ({"draft_sha256": catalog["drafts"][0]["revision"]}, {"subject": "fiber B"}, {"ticket": "other job"}):
                    rejected = await client.call_tool("consult", query | edit)
                    self.assertTrue(rejected.isError)
                    self.assertFalse(rejected.structuredContent)
                observations.write_bytes(source + b" ")
                self.assertTrue((await client.call_tool("consult", query)).isError)
                observations.unlink()
                self.assertTrue((await client.call_tool("consult", query)).isError)

            rows = json.loads(source)
            query_row = catalog["drafts"][-1]["row"]
            rows[query_row].update(first=[2, -3], second=[-4, 5], determinant=-2)
            for reported, fails in [(-2, False), (2, True)]:
                rows[query_row]["determinant"] = reported
                data = json.dumps(rows).encode("utf-8")
                observations.write_bytes(data)
                catalog["source_sha256"] = sha256(data).hexdigest()
                index.write_text(json.dumps(catalog), encoding="utf-8")
                async with session(index, observations) as client:
                    checked = await client.call_tool("consult", query)
                    self.assertEqual(checked.isError, fails)
                    if not fails:
                        self.assertEqual(checked.structuredContent["recomputed_determinant"], -2)


if __name__ == "__main__":
    unittest.main()
