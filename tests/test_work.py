from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from giza.intake import ingest
from giza.model import ROOT, load, REPORT
from giza.work import run


class WorkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.example = load(ROOT / "examples/review.json")

    def test_leases_and_draft_immutability(self):
        def try_claim(n):
            try:
                return run(self.home, "claim", "K01", f"reader{n}", now=10)["lease"]
            except ValueError:
                return None
        with ThreadPoolExecutor(max_workers=4) as executor:
            leases = list(executor.map(try_claim, range(4)))
        self.assertEqual(sum(bool(x) for x in leases), 1)
        n = next(i for i, x in enumerate(leases) if x)
        with self.assertRaises(ValueError):
            run(self.home, "submit", "K01", f"reader{n}", leases[n], self.example, now=1810)
        lease = run(self.home, "claim", "K01", "new", now=1811)["lease"]
        for invalid in [{"publish": True}, {"outcome": "approved"}, {"basis": []},
                        {"unknown": ""}, {"basis": ["../../outside"]}]:
            with self.assertRaises(ValueError):
                run(self.home, "submit", "K01", "new", lease, self.example | invalid, now=1812)
        before = REPORT.read_bytes()
        run(self.home, "submit", "K01", "new", lease, self.example, now=1813)
        self.assertEqual(run(self.home, "read", "K01")["state"], "awaiting_review")
        self.assertEqual(REPORT.read_bytes(), before)
        with self.assertRaises(ValueError):
            run(self.home, "claim", "K01", "again", now=9000)

    def test_receipt_to_proposal_and_changed_source(self):
        vault = self.home / "vault"
        text = self.home / "note.txt"
        text.write_text("test one\ntest two\n")
        refs = [ingest(text, source="fixture", origin="series", rights="own",
                       vault=vault, lines=lines)["record_sha256"] for lines in ("1:1", "2:2")]
        lease = run(self.home, "claim", "K04", "worker")["lease"]
        packet = self.example | {"basis": refs, "outcome": "conflict"}
        res = run(self.home, "submit", "K04", "worker", lease, packet)
        self.assertEqual(res["families"], 1)
        self.assertEqual(run(self.home, "read", "K04")["payload"]["outcome"], "conflict")
        next((vault / "objects").iterdir()).write_bytes(b"edited")
        with self.assertRaises(ValueError):
            run(self.home, "read", "K04")
