"""Exercise the public stdio interface, including refusal to substitute another draft."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from read_consult import HERE, session


class CatalogClientTests(unittest.TestCase):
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
