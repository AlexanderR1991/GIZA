"""Cross-check source readings, signs, unobserved values and the two display frames."""
from math import dist
import unittest
from giza import scales
from giza.model import load


class ScaleTests(unittest.TestCase):
    def setUp(self):
        self.raw = load(scales.BOOK)
        self.r = scales.evaluate(self.raw)
        self.p = self.r["plateau"]
        self.a = self.r["ante"]

    def test_east_north_up(self):
        f = self.p["forms"]
        self.assertEqual(f["G1"]["centre_m"],[0,0,0])
        for key,x,y,z in (("G2",-333.8963,-354.3486,10.11),("G3",-573.3707,-740.0255,12.68)):
            for a,b in zip(f[key]["centre_m"],[x,y,z]):
                self.assertAlmostEqual(a,b,3)
        self.assertAlmostEqual(self.p["top_2_minus_1_m"],7.2652)
        self.assertAlmostEqual(self.p["alternate_g3_top_m"],78.23232)

    def test_forms(self):
        for k,side in zip(("G1","G2","G3"),(230.34752,215.26246,105.50144)):
            f = self.p["forms"][k]
            v = f["corners_m"]
            for u,w in zip(v,v[1:]+v[:1]):
                self.assertAlmostEqual(dist(u,w),side)
            self.assertEqual(f["apex_m"][:2],f["centre_m"][:2])
            self.assertEqual(v[2][1]>v[3][1], k!="G3")

    def test_retain_distance_conflict(self):
        for key,mm in (("12",.139),("13",-27.631),("23",-2.815)):
            c = self.p["comparisons"][key]
            self.assertAlmostEqual(c["difference_mm"],mm,3)
            self.assertEqual(c["within_tenth_rounding"],key!="13")
        self.raw["plateau"]["pairs"]["13"][2] += 5
        self.assertEqual(scales.evaluate(self.raw)["plateau"]["forms"],self.p["forms"])

    def test_no_open_triangle(self):
        self.raw["plateau"]["pairs"]["23"][1] += .2
        with self.assertRaises(ValueError):
            scales.evaluate(self.raw)

    def test_no_fitted_stations(self):
        for key,mm in (("gallery", -22.352),("granite",-12.192),("joint2",-10.922),
                       ("joint3",.762),("end",1.524)):
            self.assertAlmostEqual(self.a["p_minus_s_mm"][key],mm)
        self.assertAlmostEqual(self.a["floor_length_p_in"],116.08)

    def test_different_datums(self):
        self.assertAlmostEqual(self.a["rise_mm"],20.32)
        self.assertAlmostEqual(self.a["s_rise_approx_mm"],20.32)
        self.assertAlmostEqual(self.a["base_to_raised_mm"],109.22)
        self.assertIsNone(self.a["door_height_m"])
        self.assertIsNone(self.a["lateral_registration"])
        self.assertEqual(self.r["verified_whole_blocks"],0)

    def test_open_surfaces(self):
        patches = self.a["patches_m"]
        self.assertEqual(len(patches),12)
        self.assertEqual(len(self.a["profiles_m"]),16)
        self.assertAlmostEqual(self.a["ceiling_total_in"],116.5)
        self.assertAlmostEqual(self.a["height_offset_ew_m"],.22098)
        for tag in ("E1","W1","leaf"):
            self.assertAlmostEqual(min(v[2] for v in patches[tag]),1.10998)
        self.assertGreater(patches["E1"][0][0],0)
        self.assertLess(patches["W1"][0][0],0)
        for x,y in zip(self.a["leaf_plan_minus_text_mm"],[7.62,5.08]):
            self.assertAlmostEqual(x,y)

    def test_reject_invented_coordinates(self):
        self.raw["ante"]["axis_x_in"] = 284.4
        with self.assertRaises(ValueError):
            scales.evaluate(self.raw)

    def test_no_overlapping_north_grooves(self):
        self.raw["ante"]["s"]["grooves_e"][1][0] = 35
        with self.assertRaises(ValueError):
            scales.evaluate(self.raw)

    def test_survey_families(self):
        from giza.work import origin
        for key,prior in (("P92-plateau","petrie-1883"),("S65-ante","smyth-1867")):
            family,stamp = origin(key,None)
            other,old_stamp = origin(prior,None)
            self.assertEqual(family,other)
            self.assertNotEqual(stamp,old_stamp)
