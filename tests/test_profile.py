import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

from giza.intake import ingest
from giza.profile import evaluate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "profile-synthetic.json"


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class ProfileTests(unittest.TestCase):
    def test_synthetic_fit_and_threshold(self):
        spec = example()
        spec["limit_mm"] = 0.2
        report = evaluate(spec)
        self.assertEqual(report["mode"], "synthetic")
        self.assertFalse(report["certified"])
        self.assertFalse(report["publish"])
        self.assertEqual(report["visible_width_mm"], 156)
        self.assertEqual([r["residual_mm"] for r in report["residuals"]],
                         [-0.1, 0.2, -0.1, -0.15, 0.05])

    def test_reserve_is_outside_fit_and_can_block_width(self):
        spec = example()
        spec["checks"][0]["mm"] = 52
        report = evaluate(spec)
        self.assertEqual(report["mm_per_px"], 0.5)
        self.assertEqual(report["offset_mm"], -50)
        self.assertFalse(report["calibration_passed"])
        self.assertNotIn("visible_width_mm", report)
        self.assertEqual(report["residuals"][3]["residual_mm"], -2)

    def test_control_failure_returns_exit_one_without_width(self):
        with tempfile.TemporaryDirectory() as folder:
            spec = example()
            spec["limit_mm"] = 0.18
            path = Path(folder) / "negative.json"
            path.write_text(json.dumps(spec))
            process = subprocess.run([sys.executable, "-B", "-m", "giza.profile", str(path)],
                                     cwd=ROOT, capture_output=True)
            self.assertEqual(process.returncode, 1)
            report = json.loads(process.stdout)
            self.assertNotIn("visible_width_mm", report)
            self.assertEqual([r["id"] for r in report["residuals"] if not r["within_limit"]], ["B"])

    def test_minimum_unique_marks_no_extrapolation(self):
        for key in ("id", "mm", "px"):
            spec = example()
            spec["checks"][0][key] = spec["controls"][0][key]
            with self.assertRaises(ValueError):
                evaluate(spec)
        for group in ("checks", "controls"):
            spec = example()
            spec[group].pop()
            with self.assertRaises(ValueError):
                evaluate(spec)
        spec = example()
        spec["checks"][0]["px"] = 515
        with self.assertRaises(ValueError):
            evaluate(spec)
        for change in ({"limit_mm": 0}, {"limit_mm": True}, {"limit_mm": float("inf")},
                       {"edges_px": [100, 550]}, {"edges_px": [80, 175]}, {"edges_px": [130, 130]},
                       {"reference_uncertainty_mm": None}, {"basis": "perspective"},
                       {"reference_uncertainty_mm": -2}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evaluate({**example(), **change})

    def test_real_mode_checks_objects_origin_and_manifest(self):
        # A local fixture exercises the verification path, never archaeological evidence.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def chunk(name, data):
                return (struct.pack(">I", len(data)) + name + data +
                        struct.pack(">I", zlib.crc32(name + data)))
            image = root / "sample.png"
            image.write_bytes(b"\x89PNG\r\n\x1a\n" +
                              chunk(b"IHDR", struct.pack(">IIBBBBB", 550, 64, 8, 0, 0, 0, 0)) +
                              chunk(b"IDAT", zlib.compress(bytes(551 * 64))) + chunk(b"IEND", b""))
            survey = root / "reference.txt"
            survey.write_text("synthetic marks for testing")
            args = {"rights": "own", "vault": root}
            receipt = ingest(image, source="CAM", origin="A", **args)
            same = ingest(survey, source="SURVEY", origin="A", **args)
            spec = {**example(), "mode": "real", "survey_locator": "table 1",
                    "image_receipt": receipt["record_sha256"], "survey_receipt": same["record_sha256"]}
            with self.assertRaises(ValueError):
                evaluate(spec, vault=root)
            survey.write_text("independent test fixture")
            other = ingest(survey, source="SURVEY", origin="B", **args)
            spec["survey_receipt"] = other["record_sha256"]
            self.assertFalse(evaluate(spec, vault=root)["certified"])
            binding = root / "origins" / other["sha256"]
            binding.write_bytes(b"A")
            with self.assertRaises(ValueError):
                evaluate(spec, vault=root)
            binding.write_bytes(b"B")
            manifest = root / "records" / (spec["survey_receipt"] + ".json")
            original = manifest.read_bytes()
            manifest.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                evaluate(spec, vault=root)
            manifest.write_bytes(original)
            (root / "objects" / receipt["sha256"]).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                evaluate(spec, vault=root)

    @unittest.skipUnless(shutil.which("ffmpeg"), "Optionales FFmpeg fehlt")
    def test_frame_requires_both_video_and_frame(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            clip = root / "video.mkv"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc=size=550x64:duration=1:rate=4", "-threads:v", "1",
                            "-c:v", "ffv1", str(clip)], check=True)
            survey = root / "reference.txt"
            survey.write_text("synthetic example")
            video = ingest(clip, vault=root, source="CAM", origin="A", rights="own", at="0.4")
            ref = ingest(survey, vault=root, source="SURVEY", origin="B", rights="own")
            spec = {**example(), "mode": "real", "survey_locator": "table 1",
                    "image_receipt": video["record_sha256"], "survey_receipt": ref["record_sha256"]}
            self.assertFalse(evaluate(spec, vault=root)["certified"])
            for digest in (video["frame"]["sha256"], video["sha256"]):
                obj = root / "objects" / digest
                original = obj.read_bytes()
                obj.write_bytes(b"corrupt")
                with self.assertRaises(ValueError):
                    evaluate(spec, vault=root)
                obj.write_bytes(original)
