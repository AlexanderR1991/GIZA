from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from giza import work
from giza.intake import ingest
from giza.model import encode, load, ROOT
from giza.orchestrate import NEEDS, orchestrate


class DispatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.example = load(ROOT / "examples/review.json")
        # A controlled catalogue also exercises two candidates for the same role.
        catalogue = {k: v for k, v in work.tasks().items() if k.startswith("K")}
        catalogue["B01"] = catalogue["K01"] | {"id": "B01", "role": "control"}
        catalogue["B02"] = catalogue["K02"] | {"id": "B02", "role": "control"}
        catalogue["B03"] = catalogue["K02"] | {"id": "B03", "role": "control"}
        self.enterContext(patch.object(work, "tasks", return_value=catalogue))

    def submit(self, name, **changes):
        token = work.run(self.home, "claim", name, "first", now=10)["lease"]
        return work.run(self.home, "submit", name, "first", token, self.example | changes, now=11)

    def test_plan_and_expiry(self):
        plan = orchestrate(self.home, now=10)
        self.assertEqual(plan, orchestrate(self.home, now=10))
        self.assertEqual(plan["slots"]["control"], ["B01", "B03"])
        self.assertEqual(plan["ready"][0], "B01")
        self.assertEqual(plan["blocked"]["B02"], "requires:B01:awaiting_observation")
        self.assertFalse(plan["assignments"])
        a = orchestrate(self.home, ["reader"], now=10)["assignments"][0]
        self.assertEqual(a["task"]["id"], "B01")
        self.assertFalse(a["brief"]["publish"])
        self.assertEqual(a["until"], 1810)
        repeat = orchestrate(self.home, ["reader"], now=1809)
        self.assertEqual(repeat["blocked"]["B03"], "role_occupied")
        self.assertEqual(repeat["assignments"], [])
        self.assertNotIn(a["lease"], str(repeat))
        b = orchestrate(self.home, ["second"], now=1810)["assignments"][0]
        self.assertEqual(b["task"]["id"], "B01")
        self.assertNotEqual(b["lease"], a["lease"])
        with self.assertRaises(ValueError):
            work.run(self.home, "submit", "B01", "reader", a["lease"], self.example, now=1811)

    def test_independent_read_and_change_detection(self):
        path = self.home / "note.txt"
        path.write_text("test data")
        rec = ingest(path, source="study", origin="series", rights="own", vault=self.home / "vault")
        self.submit("B01", basis=[rec["record_sha256"]])
        plan = orchestrate(self.home, now=12)
        self.assertEqual(plan["ready"][0], "B02")
        self.assertEqual(plan["review"], ["B01"])
        dispatch = orchestrate(self.home, ["first", "second"], now=13)
        job = dispatch["assignments"][0]
        self.assertEqual((job["task"]["id"], job["agent"]), ("B02", "second"))
        self.assertNotIn(self.example["observation"], str(dispatch))
        (self.home / "vault/objects" / rec["sha256"]).write_bytes(b"edited")
        changed = orchestrate(self.home, now=14)
        self.assertEqual(changed["blocked"]["B01"], "invalid_evidence")
        self.assertIn("invalid_evidence", changed["blocked"]["B02"])
        self.assertFalse(changed["review"])

    def test_unknown_conflict_and_transitive_dependency(self):
        with patch.dict(NEEDS, {"K05": ("B02",)}):
            for outcome in ("unknown", "conflict"):
                with self.subTest(outcome=outcome):
                    self.home = self.home / outcome
                    self.submit("B01", outcome=outcome)
                    plan = orchestrate(self.home, now=12)
                    self.assertEqual(plan["review"], ["B01"])
                    self.assertEqual(plan["outcomes"], {"B01": outcome})
                    self.assertIn(outcome, plan["blocked"]["K05"])
                    self.assertNotIn("B02", plan["ready"])
                    self.assertFalse(plan["geometry_authority"])

    def test_rights_need_specific_operator_clearance_and_independent_worker(self):
        receipt = self.submit("K03")["receipt"]
        permit = {"schema": "giza.clearance/v1", "task": "K04", "receipt": receipt,
                  "reviewer": "curator", "allow": True, "until": 1812}
        path = self.home / "clearance/K04.json"
        path.parent.mkdir()
        for change in (None, {"allow": 1}, {"reviewer": "first"}, {"receipt": "stale"},
                       {"until": 1811}, {"task": "K03"}):
            if change:
                path.write_bytes(encode(permit | change))
            plan = orchestrate(self.home, now=12)
            self.assertEqual(plan["blocked"]["K04"], "human_clearance_required")
        path.write_bytes(encode(permit))
        self.assertIn("K04", orchestrate(self.home, now=12)["ready"])
        workers = ["curator", "first", "third"]
        jobs = orchestrate(self.home, workers, now=12)["assignments"]
        self.assertEqual([j["agent"] for j in jobs if j["task"]["id"] == "K04"], ["third"])

    def test_parallel_dispatch_has_one_slot_per_worker_and_role(self):
        def dispatch(_):
            return orchestrate(self.home, ["alpha", "beta"], now=10)["assignments"]
        with ThreadPoolExecutor(max_workers=4) as executor:
            jobs = sum(executor.map(dispatch, range(4)), [])
        self.assertEqual(len(jobs), 2)
        self.assertEqual({j["agent"] for j in jobs}, {"alpha", "beta"})
        self.assertEqual(len({j["task"]["role"] for j in jobs}), 2)

    def test_rollback_bad_graph_or_failed_claim(self):
        for bad in (["twice", "twice"], ["a", "../b"], "single"):
            with self.assertRaises(ValueError):
                orchestrate(self.home, bad)
        for graph in ({"K01": ("K01",)}, {"K01": ("missing",)}):
            with patch.dict(NEEDS, graph), self.assertRaises(ValueError):
                orchestrate(self.home, ["worker"])
        original = work.run

        def fail_second(local, command, *args, **kwargs):
            if command == "claim" and args[1] == "beta":
                raise ValueError("simulated failure")
            return original(local, command, *args, **kwargs)

        with patch.object(work, "run", side_effect=fail_second), self.assertRaises(ValueError):
            orchestrate(self.home, ["alpha", "beta"], now=10)
        self.assertEqual(orchestrate(self.home, now=11)["active"], {})
