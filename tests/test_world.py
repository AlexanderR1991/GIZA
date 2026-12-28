from math import dist
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from giza import corridor, globe, north, world, work
from giza.model import load
from giza.orchestrate import start


class World(unittest.TestCase):
    def setUp(self):
        self.data = load(world.BOOK)
        self.model = world.evaluate(self.data)
        self.frames = self.model["frames"]

    def test_chamber_floor_centres_only(self):
        self.assertEqual(self.model["chamber_mismatch_mm"],[2.42,7.56])
        centre=world.xyz(self.frames["KC"],[5.235,-2.6175,0])
        self.assertLess(dist(centre,[2.50698,-11.01852,42.99077]),1e-8)
        self.assertEqual(len(self.model["controls"]),13)
        self.assertNotIn("king_floor", self.model["controls"])
        self.assertTrue(all(not f["surveyed"] for f in self.frames.values()))
        for frame in self.frames.values():
            self.assertAlmostEqual(dist(world.xyz(frame,[0,0,0]),world.xyz(frame,[3,-4,12])),13)

    def test_plateau_sign_datum_and_no_height_for_foot_traces(self):
        gp,plan = self.frames["GP"],self.frames["PLAN"]
        self.assertLess(dist(world.xyz(gp,[-.013,.023,.43]),[0,0,0]),1e-8)
        self.assertEqual(plan["origin_m"][2],0)
        self.assertEqual(plan["rotation_z_rad"],gp["rotation_z_rad"])
        self.assertTrue(all(len(p)==2 for group in self.model["plan"].values() for p in group))
        self.assertEqual(sum(map(len,self.model["plan"].values())),84)
        self.assertAlmostEqual(world.xyz(gp,self.model["points"]["GI.5"])[2],137.125)
        self.assertAlmostEqual(world.xyz(gp,self.model["points"]["S01"])[2],1.504)
        north_side=[world.xyz(plan,[x,y,0]) for x,y in self.model["plan"]["N"]]
        self.assertLess(abs(north_side[-1][1]-north_side[0][1]),.04)

    def test_north_schematic_anchor_and_both_alternatives(self):
        fit=north.evaluate(load(north.BOOK))
        self.assertEqual(self.model["graphic_NZ_m"],[81.34,90.5,20.24,21.75])
        self.assertEqual(self.frames["P23"]["origin_m"],[7.3,91,19])
        self.assertAlmostEqual(dist(world.xyz(self.frames["CH"],fit["patches"]["CH3"][-1]),
                                    [7.3,91,19]),0)
        point=world.xyz(self.frames["K26"],[0,355/65,-64/65])
        self.assertLess(dist(point,[7.27,90.16,19.72]),1e-7)
        self.assertIsNone(north.report()["to_gpmp"])
        self.assertIsNone(corridor.report()["to_front"])
        self.assertIsNone(world.report()["surveyed_transform"])

    def test_only_open_roof_patches_and_no_extrapolation(self):
        data=load(corridor.BOOK)
        a=corridor.evaluate(data)
        self.assertEqual(len(a["fields"]),8)
        self.assertEqual({row["field"] for row in a["tests"]},{"W2","E2"})
        self.assertEqual([r["difference_cm"] for r in a["tests"]],[5.7,6.1,3.2,5.4,3.1,2.0])
        for tag,verts in a["fields"].items():
            self.assertTrue(all((x>0)==tag.startswith("E") and 0<y<355/65 for x,y,z in verts))
            self.assertIsNone(corridor.height(verts,0,0))
            for x,y,z in verts:
                self.assertAlmostEqual(corridor.height(verts,x,y),z)
        data["test_E"]["roof"][0][1]+=4
        b=corridor.evaluate(data)
        self.assertEqual(a["fields"],b["fields"])
        self.assertNotEqual(a["tests"][0],b["tests"][0])

    def test_joint_stress_and_independence_of_frame(self):
        a,b=corridor.report()["joints"]
        self.assertEqual([q["north_difference_cm"][1] for q in (a,b)],[-9.2,-7.4])
        self.assertEqual([q["local_A_minus_prediction_px"] for q in (a,b)],[4.274,3.403])
        self.assertGreater(a["extreme_residual_px"]["1"][0],0)
        self.assertLess(b["extreme_residual_px"]["1"][0],0)
        self.assertTrue(all(q["extreme_residual_px"]["2"][0]<0 for q in (a,b)))
        self.assertAlmostEqual(corridor.residual([4,8,12],[13,17,21]),0)
        self.assertAlmostEqual(corridor.residual([4,8,12],[6,14,22]),0)

    def test_reject_silent_registration_filled_gap_and_wrong_direction(self):
        for mod,change in ((world,lambda d:d.update(scale=.01)),
                           (world,lambda d:d.update(surveyed_transform={})),
                           (world,lambda d:d["GPMP"].update(baseline_height=60.43)),
                           (world,lambda d:d["GPMP"].update(building_bearing_arcsec=234)),
                           (corridor,lambda d:d.update(thickness=.4)),
                           (corridor,lambda d:d.update(display_trim=0)),
                           (corridor,lambda d:d["west"]["side"].reverse()),
                           (corridor,lambda d:d["east"]["B"][-1].__setitem__(0,660))):
            data=load(mod.BOOK)
            change(data)
            with self.assertRaises(ValueError):
                mod.evaluate(data)

    def test_handoff_before_lease_or_duplicate_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            for mod in (world,corridor,globe):
                with patch.object(mod,"report",return_value={"source_sha256":"stale"}):
                    with self.assertRaises(ValueError):
                        start(Path(d),["reader"])
                self.assertFalse((Path(d)/"work.sqlite").exists())
            batch=start(Path(d))
            self.assertTrue({"F07","F08"}<=set(batch["ready"]))
            self.assertEqual(work.origin("K26",d)[0],work.origin("K26-BDE",d)[0])
            self.assertNotEqual(work.origin("K26",d)[1],work.origin("K26-BDE",d)[1])
