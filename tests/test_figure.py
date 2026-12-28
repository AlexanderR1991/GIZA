import unittest
from xml.etree import ElementTree as ET

from giza.figure import FIGURE, render
from giza.model import build


class FigureTest(unittest.TestCase):
    def test_derivation(self):
        svg = render(build())
        self.assertEqual(FIGURE.read_bytes(), svg.encode())
        groups = ET.fromstring(svg).findall(".//*[@data-beam]")
        self.assertEqual(len(groups), 18)
        for group in groups:
            beam = build()["beams"][int(group.get("data-beam")) - 1]
            self.assertAlmostEqual(float(group[0].get("width")),
                                   beam[group.get("data-side")] * 882 / 4123, places=3)
