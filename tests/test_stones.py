from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from giza.model import load
from giza.orchestrate import start
from giza.stones import BOOK, evaluate, report
from giza.work import origin


class StoneCheck(unittest.TestCase):
    def setUp(self):
        self.data = load(BOOK)
        self.model = evaluate(self.data)

    def test_separate_epochs_and_cross_checks(self):
        r = report()
        self.assertIsNone(r["to_petrie"])
        self.assertEqual(r["closed_stones"],0)
        self.assertEqual(r["delta_mm"],{"H1":-3.95,"H2":-9.89,"V1":74.8})
        self.assertEqual(len(self.model["north"]["patches"]),4)
        for key,points in self.model["north"]["patches"].items():
            for x,y,z in points:
                self.assertEqual(y,0)
                self.assertGreaterEqual(x,-2.30)
                self.assertLessEqual(x,2.30)
                self.assertLessEqual(z,4.75)
            self.assertIn([0.01764,0,2.672816],points)
        self.assertEqual(origin("E23",None)[0],origin("S25",None)[0])
        self.assertNotEqual(origin("M26",None)[0],origin("D15",None)[0])

    def test_interiors_and_sight_limits(self):
        blocks=self.model["blocks"]
        self.assertEqual(len(blocks),42)
        self.assertEqual(len([v for v in blocks.values() if v["depth"] and not v["cropped"]]),36)
        self.assertEqual(blocks["Monolith"]["front"][2],[10.47,0,3.46])
        self.assertEqual(blocks["NW9"]["front"][2],[2.67,0,2.275])
        self.assertEqual(blocks["NW7"]["front"][2],[9.42,0,.8])
        self.assertEqual(blocks["WW1"]["front"][0],[0,-5.235,0])
        self.assertEqual(blocks["EW2"]["front"][0],[10.47,-.47,0])
        self.assertEqual(blocks["SW4"]["front"][0],[6.97,-5.235,0])
        self.assertEqual(blocks["SW14"]["front"][0],[6.525,-5.235,1.08])
        self.assertTrue(set(blocks).isdisjoint({"EW1","SW1","SW2","SW3","SW11","SW12","SW13"}))
        for key in ("NW9","NW12","WW9","SW6"):
            self.assertIsNone(blocks[key]["depth"])

    def test_station_roundtrip(self):
        pts=self.model["points"]
        self.assertEqual(pts["W-NW"],[-115.381,-115.42,-.133])
        self.assertNotIn("G1.3",pts)
        self.assertEqual(pts["S01"],[-13.38,-114.01,1.934])
        self.assertEqual(pts["S13"],[-51.736,-114.044,1.946])
        for i,coords in enumerate(self.data["base"]["south"],1):
            x,y,z=pts[f"S{i:02}"]
            self.assertEqual(coords,[round(y*1000)+100000000,round(x*1000)+500000000,round(z*1000)+60000])

    def test_reject_synthetic_registration_filled_gaps_and_wrong_dimensions(self):
        for change in (lambda s:s.update(to_petrie=[0,0,0]),
                       lambda s:s["chamber"]["masks"].clear(),
                       lambda s:s["chamber"]["rows"][1]["items"][1].__setitem__(2,2000),
                       lambda s:s["chamber"]["rows"][0].update(**{"from":"E"}),
                       lambda s:s["base"]["south"][0].__setitem__(0,99884808),
                       lambda s:s["base"].update(order="E,N,H"),
                       lambda s:s["chevron"]["x_ticks"][1].__setitem__(1,485.0),
                       lambda s:s["chevron"]["cross_checks_m"].update(V1=[.4,1.8])):
            item=load(BOOK)
            change(item)
            with self.assertRaises(ValueError):
                evaluate(item)

    def test_stale_field_register_prevents_lease(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            with patch("giza.stones.report",return_value={"source_sha256":"old"}):
                with self.assertRaises(ValueError):
                    start(folder,["reader"])
            self.assertFalse((folder/"work.sqlite").exists())
            self.assertTrue({"F01","F02","F03","F04"} <= set(start(folder)["ready"]))
