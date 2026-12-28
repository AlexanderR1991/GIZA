import math
import unittest

from giza import globe


class GlobeTest(unittest.TestCase):
    def test_tie(self):
        meta = globe.report()
        phi, lam = globe.horizontal(*globe.E1_NE)
        self.assertAlmostEqual(phi, 29.97916678055556, places=12)
        self.assertAlmostEqual(lam, 31.13418244444444, places=12)
        card = meta["card"]
        self.assertEqual(card["offset_ne_m"], [1.469, 2.070])
        self.assertIsNone(card["absolute_accuracy_m"])
        self.assertIsNone(card["ellipsoid_height_m"])
        self.assertFalse(meta["registered_3d"])
        self.assertEqual(meta["authority"], "orientation_only")
        # Independent check of both components in a local Cartesian tangent frame.
        a = globe.xyz(lam, phi)
        b = globe.xyz(card["longitude"], card["latitude"])
        dx, dy, dz = [(v-u)*globe.SCALE for u, v in zip(a,b)]
        t, p = map(math.radians, (lam, phi))
        north = dz*math.cos(p) - (dx*math.cos(t) + dy*math.sin(t))*math.sin(p)
        east = dy*math.cos(t) - dx*math.sin(t)
        self.assertAlmostEqual(north, 1.469, places=4)
        self.assertAlmostEqual(east, 2.070, places=4)

    def test_axes_and_shape(self):
        for lon, lat, axis, m in [(0,0,0,6378137), (90,0,1,6378137), (0,90,2,6356752.314245)]:
            v = globe.xyz(lon,lat)
            self.assertAlmostEqual(v[axis]*globe.SCALE, m, places=5)
            self.assertAlmostEqual(math.hypot(*v), v[axis])

    def test_schematic_lines(self):
        self.assertLess(globe.BOOK.stat().st_size, 100000)
        data = globe.map_data()
        self.assertGreater(len(data["coast"]), 100)
        self.assertTrue(all(29 < x < 36 and 0 <= y < 32 for x,y in data["nile"]))
        self.assertTrue(all(abs(p[0]-q[0]) < 180
                            for path in data["coast"] for p,q in zip(path,path[1:])))
