import csv
from io import StringIO
from math import dist
import unittest

from giza import passage as p
from giza.model import load
from giza.study import STUDY


class PassageTests(unittest.TestCase):
    def setUp(self):
        self.book = load(p.BOOK)
        self.r = p.evaluate(self.book)

    def test_blind_comparison(self):
        self.assertEqual(self.r["offset"], 12421)
        checks = self.r["withheld_mm"]
        self.assertEqual(list(checks),list(range(10,22)))
        self.assertEqual(max(checks.values()),27.432)
        self.assertEqual(min(checks.values()),6.858)
        self.assertEqual(self.r["F09_candidates_in"],[646.65,647.18])
        self.assertNotIn("PF09",self.r["marks"])
        self.assertEqual(self.r["F21_E_minus_W_mm"],-398.78)
        self.assertEqual(self.r["F20_21_W_difference_mm"],-2.286)
        self.book["petrie"]["floor"][-1] += 20
        changed = p.evaluate(self.book)
        self.assertEqual(changed["offset"],self.r["offset"])
        self.assertNotEqual(changed["withheld_mm"],checks)

    def test_direction_and_metric_scale(self):
        vectors = [self.r[k] for k in ("east","normal","down")]
        for i, a in enumerate(vectors):
            for j, b in enumerate(vectors):
                self.assertAlmostEqual(sum(u*v for u,v in zip(a,b)), int(i==j))
        self.assertTrue(vectors[0][0] > .99 and vectors[1][2] > .8 and vectors[2][1] < -.8)
        m = self.r["marks"]
        self.assertAlmostEqual(dist(m["SW20"]["display_m"],m["SW21"]["display_m"]),1.18364)
        self.assertAlmostEqual(dist(m["SE20"]["display_m"],m["SE21"]["display_m"]),.91948)
        self.assertAlmostEqual(dist(self.r["j39"],self.r["asc"]["plug_foot"]),1.88468)

    def test_table_is_not_silently_repaired(self):
        self.assertEqual(self.r["height_conflict_mm"],177.8)
        self.assertEqual(self.r["ascending_residual_mm"],[.92,-76.882])
        self.assertAlmostEqual(self.r["descending_residual_mm"],-8.68,places=2)
        self.assertEqual(self.r["j64"],[v*.0254 for v in
                         load(STUDY)["controls"]["points"]["ascending_start"]])
        self.assertAlmostEqual(self.r["j39"][2],4.39166)

    def test_refuse_filled_gaps_and_other_frames(self):
        for key, value in [("authority","survey"), ("unit","m"),("surveyed_transform",[])]:
            with self.assertRaises(ValueError):
                p.evaluate({**self.book,key:value})
        self.book["petrie"]["floor"][8] = 64665
        with self.assertRaises(ValueError):
            p.evaluate(self.book)

    def test_station_export(self):
        buf = StringIO()
        p.export(self.r["marks"], buf)
        buf.seek(0)
        rows = list(csv.DictReader(buf))
        self.assertEqual(len({r["id"] for r in rows}),82)
        self.assertTrue(all(r["authority"] == "study_only" for r in rows))
        self.assertEqual(rows[0]["raw_in"],"54.1")
        self.assertIsNone(p.report()["surveyed_transform"])

    def test_depths_are_vertical(self):
        depths = self.r["vertical_depth_guides"]
        self.assertEqual(len(depths),8)
        row = depths[6]
        self.assertEqual(row["top"][:2],row["bottom"][:2])
        self.assertAlmostEqual(row["top"][2]-row["bottom"][2],.7874)
        self.assertEqual(depths[-1]["top"],depths[-1]["bottom"])

    def test_campaign_identity_and_open_tasks(self):
        from giza import work
        from giza.orchestrate import PRIORITY
        catalogue = work.tasks()
        for key, old in [("F09","smyth-1867"),("F10","petrie-study")]:
            self.assertIn(key,PRIORITY)
            new = catalogue[key]["reference"]
            family, stamp = work.origin(new,None)
            self.assertEqual(family,work.origin(old,None)[0])
            self.assertEqual(stamp,work.file_hash(p.BOOK))

    def test_petrie_steel_tape(self):
        # Plate-independent check against the printed test distances, §35 p.57.
        # All values in hundredths of an inch. Rod readings are a repeat by
        # the same party, not an independent campaign or a tolerance.
        observed = [("PF05","PF06",5942,5945), ("PW07","PF08",2272,2272),
                    ("PW14","PF15",1160,1158), ("PW14","PF16",3692,3693),
                    ("PW15","PF16",353,347)]
        marks = self.r["marks"]
        for a,b,tape,rod in observed:
            with self.subTest(a=a,b=b):
                self.assertEqual(abs(marks[a]["raw"]-marks[b]["raw"]),tape)
        self.assertEqual([rod-tape for a,b,tape,rod in observed],[3,0,-2,1,-6])

    def test_published_comparison(self):
        from giza.station_plot import chart
        from xml.etree import ElementTree
        svg = chart()
        ElementTree.fromstring(svg)
        self.assertEqual((p.ROOT/"docs/westfugen.svg").read_text(encoding="utf-8"),svg)
