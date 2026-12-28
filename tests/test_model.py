import json
from pathlib import Path
import tempfile
import unittest

from giza.model import LEDGER, REPORT, REQUEST, load, compile_report, build, encode, sync


class ModelTest(unittest.TestCase):
    def test_published_widths_in_tenths(self):
        item = build()
        self.assertEqual(encode(item), REPORT.read_bytes())
        self.assertEqual(item["beams"][1]["delta"], 3)
        self.assertEqual(item["beams"][1]["north"], 455)
        self.assertEqual(item["beams"][1]["south"], 458)
        self.assertEqual(item["skew_south_minus_north"], [-46, -43, -38, -19, -4, 6, 18, -1])
        self.assertEqual(sum(b["delta"] for b in item["beams"]), 0)
        self.assertEqual([b["number"] for b in item["beams"] if b["edge"]], [1, 9])
        self.assertEqual(item["open_readings"][0]["joint"], 4)
        self.assertFalse(item["geometry_authority"])
        for field in ("solid", "uncertainty", "profile_separation", "world_transform", "edge_overhangs"):
            self.assertIsNone(item[field])

    def test_corruption_and_silent_repair(self):
        for mutate in [
            lambda d: d["north"]["visible_widths"].__setitem__(1, 456),
            lambda d: d["south"]["visible_stations"].__setitem__(0, False),
            lambda d: d["north"]["visible_stations"].__setitem__(3, 120.4),
            lambda d: d.update(uncertainty=0.1), lambda d: d.update(frame="global"),
            lambda d: d.update(unresolved=[]), lambda d: d.update(unit="cm"),
            lambda d: d["printed_skew"].__setitem__(3, -19),
            lambda d: d["printed_inner_deltas"].__setitem__(0, 0)
        ]:
            book = load(LEDGER)
            mutate(book)
            with self.assertRaises(ValueError):
                compile_report(book, load(REQUEST))

    def test_vera_contract_never_accepts_arbitrary_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            peer = Path(tmp)
            channel = peer / "public/research/giza"
            channel.mkdir(parents=True)
            query = channel / "request.v1.json"
            query.write_bytes(REQUEST.read_bytes())
            site = channel.parent / "nile-sites.v1.json"
            site.write_text('{"sites":[{"id":"khufu"}]}')
            expected = sync(peer, write=True)
            self.assertEqual(sync(peer), expected)
            snapshot = channel / "roof.v1.json"
            self.assertEqual(snapshot.read_bytes(), REPORT.read_bytes())
            snapshot.write_text("{}")
            with self.assertRaises(ValueError):
                sync(peer)
            with self.assertRaises(ValueError):
                sync(peer, write=True)
            for change in ({"geometry_authority": True}, {"question": ["a", "b"]},
                           {"path": "untrusted"}, {"scope": "eg.delta.tanis"}):
                query.write_text(json.dumps({**load(REQUEST), **change}))
                with self.assertRaises(ValueError):
                    sync(peer, write=True)
            query.write_bytes(REQUEST.read_bytes())
            site.write_text('{"sites":[]}')
            with self.assertRaises(ValueError):
                sync(peer, write=True)
            self.assertEqual(snapshot.read_text(), "{}")
