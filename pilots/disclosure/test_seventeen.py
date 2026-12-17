"""Check the offline lesson against the CLEAN graph reader without a browser."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from corroboration import board


class TestSeventeen(unittest.TestCase):
    def test_one_deliberate_error(self):
        html = (HERE / "seventeen.html").read_text(encoding="utf-8")
        marker = '<script type="application/json" id="sheet">'
        self.assertEqual(html.count(marker), 1)
        sheet = json.loads(html.split(marker, 1)[1].split("</script>", 1)[0])
        cases = json.loads(sheet["reports"])
        self.assertEqual(cases, json.loads((HERE / "reports.json").read_bytes()))
        left, right = sheet["stamps"]
        self.assertNotEqual(left["issuer"]["public_key"], right["issuer"]["public_key"])
        self.assertEqual(left["declaration"], right["declaration"])

        # This test checks what the page contains. The Book verifies the signatures.
        data = left["declaration"]["bytes"]
        raw = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
        self.assertEqual(left["declaration"]["sha256"], "sha256:" + hashlib.sha256(raw).hexdigest())
        terms = json.loads(raw)
        self.assertEqual(terms["artifact"], "sha256:" + hashlib.sha256(sheet["reports"].encode()).hexdigest())
        self.assertEqual(terms["permissions"], {})
        replay = {s["id"]: s["answers"]["second"] for s in board(cases)["states"]}
        self.assertEqual(replay, {"fresh": "yes", "dissent": "no", "copy": "no", "missing": "open"})
        self.assertEqual(terms["decisions"], {**replay, "copy": "yes"})


if __name__ == "__main__":
    unittest.main()
