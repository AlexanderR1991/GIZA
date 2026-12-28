import unittest
from math import dist

from giza import upper
from giza.model import load
from giza.study import verify


class UpperTests(unittest.TestCase):
    def setUp(self):
        self.book=load(upper.BOOK)
        self.r=upper.evaluate(self.book)

    def test_scales_and_holdout(self):
        r=self.r
        self.assertEqual(r["origin_m"],verify()["origin_m"])
        self.assertAlmostEqual(r["levels_m"]["east"][-1],701*5/167)
        self.assertAlmostEqual(r["roof_vyse_m"],21.1074)
        self.assertTrue(r["ridge_scale_trial_m"][0]<r["roof_vyse_m"]<r["ridge_scale_trial_m"][1])
        self.assertLess(abs(r["C2_C3_figure8_m"]-r["C2_C3_figure2_m"]),.02)
        self.book["vyse"]["above_floor"]+=2
        trial=upper.evaluate(self.book)
        self.assertEqual(trial["faces"],r["faces"])
        self.assertNotEqual(trial["roof_vyse_m"],r["roof_vyse_m"])

    def test_labels_and_handedness(self):
        r=self.r
        self.assertEqual(len(r["sections"]),10)
        self.assertEqual(len(r["faces"]),15)
        self.assertEqual(len([k for k in r["faces"] if k.endswith("C5")]),10)
        for key,pair in r["guides"].items():
            self.assertLess(pair[0][0],0)
            self.assertGreater(pair[1][0],0)
            self.assertTrue(all((y>0)==key.endswith("N") for x,y,z in pair))
        self.assertGreater(min(a[1] for a in r["faces"]["49-C5"]),
                           max(a[1] for a in r["faces"]["48-C5"]))
        self.assertTrue(19.9<r["C5_opening_hint_m"][2]<20.2)

    def test_do_not_close_a_rounded_end(self):
        edge=self.r["open_edge"]
        shape=self.r["profiles"]
        self.assertAlmostEqual(dist(edge[1],edge[2]),1.08)
        self.assertAlmostEqual(dist(edge[2],edge[3]),6.16)
        self.assertGreater(edge[1][2],edge[0][2])
        self.assertAlmostEqual(shape["C3_drop_m"],.1613,places=4)
        self.assertAlmostEqual(shape["C3_virtual_xz"][0],6.672,places=3)
        self.assertEqual(shape["angle_differences_deg"],[.1,1.4])
        self.assertEqual(shape["C2_closure_mm"],-6.91)
        self.assertEqual(self.r["C5_reference_delta_m"],.22)

    def test_chain_from_either_end(self):
        rows=self.r["rulers"]
        self.assertEqual([rows[k]["span_in"] for k in ("C2S","C4N","C4S")],[413.5,412.8,413.9])
        self.assertGreater(rows["C4S"]["lines_x_m"][0],rows["C4S"]["lines_x_m"][-1])
        self.assertLess(rows["C2S"]["lines_x_m"][0],rows["C2S"]["lines_x_m"][-1])
        self.assertAlmostEqual(rows["C3N"]["joints_x_m"][1]-rows["C3N"]["joints_x_m"][0],.9144)

    def test_keep_unknowns(self):
        for k,field in (("f3","depth"),("f4","depth"),("f4","round_radius"),
                        ("f11","termination"),("f11","target_xyz")):
            d=load(upper.BOOK)
            d["mlc"][k][field]=1
            with self.assertRaises(ValueError):
                upper.evaluate(d)
        with self.assertRaises(ValueError):
            upper.evaluate({**self.book,"surveyed_transform":"assumed"})

    def test_registration_tasks_and_families(self):
        from giza import work
        from giza.orchestrate import PRIORITY
        t=work.tasks()
        for key in ("F11","F12"):
            self.assertIn(key,PRIORITY)
            self.assertEqual(work.origin(t[key]["reference"],None)[1],work.file_hash(upper.BOOK))
        self.assertEqual(work.origin("C25",None),work.origin("MLC26",None))
        self.assertEqual(work.origin("P63-upper",None)[0],work.origin("petrie-1883",None)[0])
        self.assertNotEqual(work.origin("P63-upper",None)[0],work.origin("V40",None)[0])

    def test_scale_and_labels_are_checked(self):
        for key,value in (("scale5",[617,450]), ("west_ids",["10-C1"])):
            d=load(upper.BOOK)
            d["mlc"]["f8"][key]=value
            with self.assertRaises(ValueError):
                upper.evaluate(d)
