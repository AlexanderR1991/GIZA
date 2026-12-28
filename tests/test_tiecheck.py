import unittest

from giza.tiecheck import demo, evaluate


class RigidCheckTests(unittest.TestCase):
    def test_known_rotation_and_withheld_error(self):
        r=evaluate(demo())
        self.assertEqual(r["fit_mm"],[0,0,0])
        self.assertAlmostEqual(r["rms_holdout_mm"],10)
        self.assertEqual(r["out_of_plane_m"],[2])
        self.assertFalse(r["geometry_authority"])

    def test_arbitrary_orientation_multiple_checks(self):
        p=demo()
        p["holdout"].append(dict(id="E",source=[-3,1,1],target=[0,0,0]))
        for row in p["fit"]+p["holdout"]:
            x,y,z=row["source"]
            row["target"]=[500000+y,100000+z,61+x]
        r=evaluate(p)
        self.assertLess(r["max_holdout_mm"],1e-5)
        p["holdout"][0]["target"][1]+=1
        self.assertAlmostEqual(evaluate(p)["holdout_mm"][1],0)

    def test_no_hidden_scale_or_mirror(self):
        p=demo()
        p["fit"][1]["target"]=[7,4,3]
        self.assertAlmostEqual(evaluate(p)["fit_mm"][1],3000)
        p=demo()
        p["holdout"][0]["target"]=[6,-1,1]
        self.assertAlmostEqual(evaluate(p)["max_holdout_mm"],4000)

    def test_degenerate_or_reused_controls(self):
        for bad in ([2,0,0],[2,.000001,0],[0,0,0],[0,float("nan"),0],[True,1,0]):
            p=demo()
            p["fit"][2]["source"]=bad
            with self.assertRaises(ValueError):
                evaluate(p)
        for group in ([],demo()["fit"][:1],[dict(demo()["fit"][0],id="duplicate")]):
            with self.assertRaises(ValueError):
                evaluate(dict(demo(),holdout=group))
        with self.assertRaises(ValueError):
            evaluate(dict(demo(),units="mm"))

    def test_documented_example_through_stdin(self):
        import json
        import subprocess
        import sys
        from giza.model import ROOT
        raw=(ROOT/"docs/passpunkte.md").read_text(encoding="utf-8").split("```json\n")[1].split("```")[0]
        self.assertEqual(json.loads(raw),demo())
        run=subprocess.run([sys.executable,"-m","giza.tiecheck"],input=raw.encode(),
                           cwd=ROOT,check=True,capture_output=True)
        result=json.loads(run.stdout)
        self.assertAlmostEqual(result["holdout_mm"][0],10)
        self.assertNotIn("target",result)
        self.assertNotIn("source",result)
