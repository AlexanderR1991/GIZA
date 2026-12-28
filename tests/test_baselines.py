import unittest

from giza import stones
from giza.baselines import BOOK, evaluate, report
from giza.model import digest, encode, load


class BaselineCheck(unittest.TestCase):
    def setUp(self):
        self.data = load(BOOK)
        self.model = evaluate(self.data)

    def test_plan_coordinates_roundtrip(self):
        for side, count in {"N": 16, "E": 25, "S": 13, "W": 30}.items():
            points = self.model[side]["points"]
            self.assertEqual(len(points), count)
            rows = self.data["sides"][side]["points"]
            for (x, y), row in zip(points, rows, strict=True):
                self.assertEqual([round(y*1000)+100000000, round(x*1000)+500000000], row)
        self.assertEqual(self.model["N"]["points"][0], [-15.712, 115.185])
        self.assertEqual(self.model["E"]["points"][-1], [115.164, -11.857])
        self.assertEqual(self.model["S"]["points"][0], [-13.38, -115.192])
        self.assertEqual(self.model["W"]["points"][-1], [-115.166, -32.813])

    def test_south_is_derived_from_the_same_campaign(self):
        field = load(stones.BOOK)
        self.assertEqual(self.data["source"]["campaign"], field["sources"]["D15"]["campaign"])
        top = field["base"]["south"]
        foot = self.data["sides"]["S"]["points"]
        for (n, e, h), (adjusted, e2) in zip(top, foot, strict=True):
            self.assertEqual(e, e2)
            # Approximate setback check in mm only. Never replace the tabulated northing.
            self.assertAlmostEqual(n - adjusted, (h - 60430)*11/14, delta=1)

    def test_recomputed_fits_in_local_metres(self):
        # Published rows transcribed separately. Regress Y on X for N/S and X on Y for E/W.
        expected = {"N": (0.000728201161, 115.1945533, 8.695),
                    "E": (-0.001479147284, 115.1475094, 15.487),
                    "S": (0.001043775842, -115.1756061, 5.393),
                    "W": (-0.001265839063, -115.2095460, 21.908)}
        for side, (slope, intercept, deviation) in expected.items():
            r = self.model[side]
            self.assertAlmostEqual(r["slope"], slope, places=12)
            self.assertAlmostEqual(r["intercept"], intercept, places=7)
            self.assertAlmostEqual(r["max_mm"], deviation, places=3)

    def test_report_scope(self):
        r = report()
        self.assertEqual(r["source_sha256"], digest(encode(self.data)))
        self.assertEqual(r["authority"], "study_only")
        self.assertEqual(r["points_2d"], 84)
        self.assertEqual(r["adjusted_south"], 13)
        self.assertIsNone(r["z"])
        self.assertIsNone(r["to_petrie"])

    def test_reject_wrong_projection_and_bad_rows(self):
        for change in (lambda d: d.update(z=0),
                       lambda d: d.update(to_petrie=[0, 0]),
                       lambda d: d.update(order="E,N"),
                       lambda d: d.update(units="m"),
                       lambda d: d["source"].update(campaign="unknown"),
                       lambda d: d["sides"].pop("W"),
                       lambda d: d["sides"]["S"].update(columns="Northing, Easting"),
                       lambda d: d["sides"]["S"]["points"][0].__setitem__(0, 99885990),
                       lambda d: d["sides"]["N"]["points"][0].append(0),
                       lambda d: d["sides"]["E"]["points"][0].__setitem__(0, 99972509.0),
                       lambda d: d["sides"]["E"]["points"].reverse(),
                       lambda d: d["sides"]["W"]["points"].pop(),
                       lambda d: d["sides"]["N"]["points"].__setitem__(1, [100115185, 499984288])):
            data = load(BOOK)
            change(data)
            with self.assertRaises(ValueError):
                evaluate(data)
