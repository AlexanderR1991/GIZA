from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from giza.model import REPORT, load
from giza.orchestrate import start
from giza.study import STUDY, dimensions, verify
from giza.work import origin, run


class StudyTest(unittest.TestCase):
    def test_control_residuals_and_units(self):
        report = verify()
        self.assertAlmostEqual(report["origin_m"][2], 42.99077)
        self.assertAlmostEqual(report["room_m"][0], 10.47242)
        self.assertAlmostEqual(report["room_m"][2], 5.84454)
        self.assertAlmostEqual(report["first_visible_in"], 41.94)
        self.assertEqual(report["plotted_controls"], 13)
        self.assertEqual(report["coffer_residual_mm"],
                         {"ne_from_n":8.299,"sw_from_s":-21.39,"se_from_s":2.569})
        self.assertEqual(report["authority"], "study_only")

    def test_wrong_unit_slope_inner_and_missing_station(self):
        for change in (lambda s:s.update(unit="cm"),
                       lambda s:s["casing"].update(height=6000),
                       lambda s:s["coffer"].update(base=7),
                       lambda s:s["controls"]["segments"].append(["ante_floor","queen_ne"]),
                       lambda s:s["floor"]["east_edges_lengths_ns"][0].append(20)):
            raw = load(STUDY)
            change(raw)
            with self.assertRaises(ValueError):
                dimensions(raw,load(REPORT))

    def test_checkpoint_before_claim(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            with patch("giza.work.file_hash", return_value="stale"):
                with self.assertRaises(ValueError):
                    start(folder,["one"])
            self.assertFalse((folder/"work.sqlite").exists())
            batch = start(folder,["one","two","three"])
            self.assertEqual([x["task"]["id"] for x in batch["assignments"]],["B01","K03","K01"])
            self.assertFalse(start(folder,["one"])["assignments"])
            self.assertIsNone(batch["vera"])
            self.assertFalse(batch["geometry_authority"])
            self.assertEqual(origin("petrie-1883",folder)[0],origin("petrie-study",folder)[0])
            self.assertNotEqual(origin("smyth-1867",folder)[0],origin("petrie-study",folder)[0])
            token = batch["assignments"][0]["lease"]
            note = {"outcome":"observation","basis":["petrie-study"],
                    "observation":"Test","countercheck":"Test","locator":"Test","unknown":"Test"}
            run(folder,"submit","B01","one",token,note)
            self.assertIn("B01",start(folder)["review"])
            self.assertEqual(start(folder,["four"])["assignments"][0]["task"]["id"],"B02")
