from itertools import pairwise
from math import dist
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from giza import north, nfc, stones, work
from giza.model import load
from giza.orchestrate import start


class NorthTests(unittest.TestCase):
    def test_existing_front_and_correction(self):
        old=stones.evaluate(load(stones.BOOK))["north"]["patches"]
        data=load(north.BOOK)
        model=north.evaluate(data)
        self.assertEqual(len(model["segments"]),26)
        self.assertEqual(set(model["patches"]),set(old)|set("ABC"))
        self.assertLess(model["join_adjustment_mm"],1.5)
        for tag,poly in model["patches"].items():
            self.assertTrue(all(-3.45<=x<=3.45 and y==0 and -1.95<=z<=4.95 for x,y,z in poly))
            area=sum(a[2]*b[0]-b[2]*a[0] for a,b in pairwise(poly+poly[:1]))/2
            self.assertAlmostEqual(area,model["area_m2"][tag],delta=.00006)
            if tag in old:
                for i,b,sign in ((0,-2.3,1),(0,2.3,-1),(2,4.75,-1)):
                    poly=stones.cut(poly,i,b,sign)
                if tag=="CH2":
                    self.assertEqual(len(poly),len(old[tag])+1)
                    self.assertAlmostEqual(min(p[2] for p in poly),.755193)
                    self.assertAlmostEqual(min(p[2] for p in old[tag]),.741544)
                else:
                    for p in old[tag]:
                        self.assertLess(min(dist(p,q) for q in poly),.000002)

    def test_echo_intervals_are_separate_from_simulation(self):
        echoes=north.evaluate(load(north.BOOK))["echoes"]
        for tag,x,d,alt in (("CH3",.4,.87,.8),("CH4",-.4,.8,.87)):
            item=echoes[tag]
            self.assertEqual(item["main"],[x,-d,1.4])
            self.assertEqual(item["alternative"],[x,-alt,1.4])
            self.assertLess(item["far"][0][1],-d)
            self.assertGreater(item["near"][0][1],-d)
            self.assertEqual(item["front"][0][1],0)

    def test_table_signs_and_dimensions(self):
        models=north.evaluate(load(north.BOOK))["fits"]
        for lab,values in (("Nagoya",(-.03,.84,.72,2.02,2.18,9.06)),
                           ("CEA",(.07,.45,1.34,1.87,1.86,9.23))):
            a,b,c,d,e,*_=models[lab]
            for observed,expected in zip(((a[0]+b[0])/2,-a[1],a[2],dist(a,b),dist(a,d),dist(a,e)),values):
                self.assertAlmostEqual(observed,expected)
        self.assertEqual(len(set(north.EDGES)),12)

    def test_section_registration_and_number_of_readings(self):
        out=nfc.evaluate(load(nfc.BOOK))
        self.assertEqual(out["delta_cm"],[.7,-7.3,-3.2,-.7,1.6])
        self.assertEqual(out["at_F_cm"],{"east":1.9,"west":-.3,"floor":-2.6,"ridge":-1.3})
        self.assertEqual(sum(map(len,out["lines"].values())),87)
        self.assertEqual(len(out["fields"]),9)
        for tag,pts in out["lines"].items():
            self.assertTrue(all(pt[{"A":2,"C":0,"F":1}[tag[-1]]]==0 for pt in pts))
        for tag,verts in out["fields"].items():
            self.assertTrue(all(x==0 for x,y,z in verts))
            self.assertTrue(all(z>0 for x,y,z in verts) if tag.startswith("U") else
                            all(z<.1 for x,y,z in verts))
        self.assertAlmostEqual(out["fields"]["L1"][1][1],299*9.3/608,places=6)

    def test_refuse_filled_gaps_swapped_axes_and_silent_reversal(self):
        for module,change in (
                (north,lambda d:d.update(to_gpmp=[0,0,0])),
                (north,lambda d:d["paths"]["631"][-1].__setitem__(1,254)),
                (north,lambda d:d["muon"].update(to_chevron=[0,0,0])),
                (north,lambda d:d["echoes"]["CH4"].__setitem__(4,.80)),
                (north,lambda d:d["echoes"].update(back_surface=True)),
                (nfc,lambda d:d["east_C"].update(depth=.75)),
                (nfc,lambda d:d["samples"]["floor_C"].reverse()),
                (nfc,lambda d:d["calibration"]["C"]["zero"].__setitem__(0,550)),
                (nfc,lambda d:d["calibration"]["A"]["v"].__setitem__(2,2.0))):
            data=load(module.BOOK)
            change(data)
            with self.assertRaises(ValueError):
                module.evaluate(data)

    def test_stale_data_never_allocates_and_repeat_source_is_not_independent(self):
        with tempfile.TemporaryDirectory() as home:
            folder=Path(home)
            for mod in ("north","nfc","baselines"):
                with patch("giza."+mod+".report",return_value={"source_sha256":"stale"}):
                    with self.assertRaises(ValueError):
                        start(folder,["reader"])
                self.assertFalse((folder/"work.sqlite").exists())
            self.assertTrue({"F05","F06"}<=set(start(folder)["ready"]))
            self.assertEqual(work.origin("K26",folder)[0],work.origin("P23",folder)[0])
            self.assertNotEqual(work.origin("K26",folder)[1],work.origin("P23",folder)[1])
