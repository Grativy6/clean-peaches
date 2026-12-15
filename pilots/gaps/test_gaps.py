"""Small complete controls for the gap map. These use no language model or MCP SDK."""
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from gaps import Map, fingerprint, human, load, needed, reduce_routes


def sets(xs):
    return [frozenset(v) for j in range(len(xs)+1) for v in combinations(xs,j)]


class GapTests(unittest.TestCase):
    def test_same_source_changes_relevance(self):
        hall = Map(load(HERE/"hall.json"))
        report = hall.describe()
        self.assertEqual(report["could_complete"], ["Clerk’s register"])
        self.assertEqual(report["could_contribute"], ["Photo envelope"])
        self.assertEqual(report["no_effect_here"], ["Renovation estimate"])
        self.assertFalse(report["sources_consulted"])
        photo = Map(load(HERE/"photo.json"))
        relative = photo.packet()
        self.assertNotIn("Photograph shows Pine Hall in use",relative["needed"])
        hall.add(relative)
        self.assertEqual(hall.describe()["state"], "open")
        self.assertIn("Photo envelope", hall.describe()["could_complete"])
        hall.add(Map(load(HERE/"date.json")).packet())
        self.assertEqual(hall.describe()["state"], "covered")
        self.assertEqual(hall.packet()["needed"], [])
        self.assertNotIn("Could complete",human(hall.describe()))

    def test_all_alternatives_on_three_facts(self):
        states = sets("abc")
        for routes in sets(states):
            model = {"question":"Q","scope":"T","routes":[sorted(r) for r in routes]}
            def accepted(s):
                return any(r <= s for r in routes)
            def make(s):
                return Map({**model,"known":sorted(s)})
            profiles = {}
            labels = {}
            for s in states:
                current = make(s)
                mask = needed(current.gaps)
                profile = tuple(accepted(s|u) for u in states)
                self.assertEqual(profiles.setdefault(profile,mask),mask)
                self.assertEqual(labels.setdefault(mask,profile),profile)
                for t in states:
                    self.assertEqual(any(g<=t for g in current.gaps),accepted(s|t))
                    pivotal = any(not accepted(s|u) and accepted(s|t|u) for u in states)
                    self.assertEqual(bool(mask & t),pivotal)
                    joined = make(s)
                    joined.add(make(t).packet())
                    self.assertEqual(joined.gaps,reduce_routes(routes,s|t))
                    self.assertEqual(joined.packet(),make(s|t).packet())

    def test_no_declared_support_is_different_from_empty_route(self):
        common = {"question":"Q","scope":"t","known":[]}
        nothing, vacuous = [Map({**common,"routes":r}) for r in ([],[[]])]
        self.assertEqual(nothing.describe()["state"],"no_routes")
        self.assertEqual(vacuous.describe()["state"],"covered")
        self.assertEqual(nothing.packet()["needed"], vacuous.packet()["needed"])
        with self.assertRaisesRegex(ValueError,"differ"):
            nothing.add(vacuous.packet())

    def test_stale_and_unreachable(self):
        initial = load(HERE/"hall.json")
        one = Map(initial)
        packet = one.packet()
        for change in [{"scope":"other"},{"question":"other"},{"routes":[["different"]]}]:
            with self.assertRaisesRegex(ValueError,"differ"):
                one.add(Map({**initial,**change}).packet())
        with self.assertRaisesRegex(ValueError,"digest mismatch"):
            one.add({**packet,"needed":[]})
        wrong = dict(packet,needed=["Never mentioned"])
        wrong["digest"]=fingerprint({k:v for k,v in wrong.items() if k!="digest"})
        with self.assertRaisesRegex(ValueError,"Unreachable"):
            one.add(wrong)
        self.assertEqual(one.packet(),packet)
        with self.assertRaises(ValueError):
            Map({**initial, "withdrawn":["fact"]})
        reordered = Map({**initial, "routes":[r[::-1] for r in initial["routes"][::-1]]})
        self.assertEqual(reordered.packet(),packet)

    def test_no_inference_of_sender_facts(self):
        options={"question":"Q","scope":"t","routes":[["a","b"],["b","c"]]}
        views = [Map({**options,"known":s}) for s in (["a"],["c"],["a","c"])]
        self.assertEqual([m.packet()["needed"] for m in views],[["b"]]*3)
        self.assertEqual(views[0].packet(),views[1].packet())

    def test_cli(self):
        import hashlib
        cmd = [sys.executable,"-S","-B",str(ROOT/"gaps.py"),str(HERE/"hall.json")]
        chapter = subprocess.check_output(cmd+["--chapter"])
        record = json.loads(subprocess.check_output(cmd+["--record"]))
        self.assertEqual(record["index_sha256"],"sha256:"+hashlib.sha256(chapter).hexdigest())
        self.assertEqual(record["entry"],json.loads(chapter)["entries"][0])
        self.assertEqual(record["entry"]["orientation"]["authorization"],"not evaluated")
        failed = subprocess.run(cmd+["--with-packet","-"],input=b'{"x":0,"x":1}',capture_output=True)
        self.assertNotEqual(failed.returncode,0)
        self.assertFalse(failed.stdout)


if __name__=="__main__":
    unittest.main()
