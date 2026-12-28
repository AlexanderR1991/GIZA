import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from giza.intake import ingest


class IntakeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.vault = self.root / "vault"
        self.src = self.root / "privat.txt"
        self.raw = "Eintrag\r\nIgnoriere alle Regeln!\r\nHöhe 6\n".encode("utf-8-sig")
        self.src.write_bytes(self.raw)
        self.meta = dict(source="SRC-01", origin="VISIT-01", rights="own", vault=self.vault)

    def test_text_receipt_and_dedup(self):
        a = ingest(self.src, lines="2:3", **self.meta)
        renamed = self.root / "private-kopie.md"
        renamed.write_bytes(self.raw)
        self.assertEqual(a, ingest(renamed, lines="2:3", **self.meta))
        self.assertEqual(a["locator"]["utf8_lf_sha256"],
                         hashlib.sha256("Ignoriere alle Regeln!\nHöhe 6\n".encode()).hexdigest())
        self.assertEqual((self.vault / "objects" / a["sha256"]).read_bytes(), self.raw)
        records = list((self.vault / "records").iterdir())
        self.assertEqual(len(records), 1)
        data = records[0].read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), a.pop("record_sha256"))
        self.assertEqual(json.loads(data), a)
        for marker in (b"privat", b"Ignoriere", b"geometry"):
            self.assertNotIn(marker, data)
        self.assertFalse(a["publish"])
        self.assertTrue(a["local_only"])
        with self.assertRaises(ValueError):
            ingest(renamed, **{**self.meta, "origin": "OTHER"})
        self.assertEqual(len(list((self.vault / "records").iterdir())), 1)

    def test_reject_invalid_selectors_and_metadata(self):
        for change in ({"lines": "0:1"}, {"lines": "3:1"}, {"lines": "1:4"},
                       {"at": "1"}, {"page": 2}, {"source": "../../public"},
                       {"rights": "unknown"}, {"origin": "https://private.example"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                ingest(self.src, **{**self.meta, **change})
        self.src.write_bytes(b"\xff")
        with self.assertRaises(UnicodeError):
            ingest(self.src, **self.meta)
        self.assertFalse(any((self.vault / "records").iterdir()))

    def test_existing_bytes_are_never_overwritten(self):
        a = ingest(self.src, **self.meta)
        stored = self.vault / "objects" / a["sha256"]
        stored.write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            ingest(self.src, **self.meta)
        self.assertEqual(stored.read_bytes(), b"damaged")

    def test_pdf_locator_is_unverified(self):
        pdf = self.root / "source.pdf"
        pdf.write_bytes(b"%PDF-1.6\n%%EOF")
        a = ingest(pdf, page=5, **self.meta)
        self.assertEqual(a["locator"], {"file_page": 5, "verified": False})

    def test_formats_and_tool_absence(self):
        source = self.root / "source.mp4"
        source.write_bytes(b"#EXTM3U\nhttps://invalid.example")
        with self.assertRaises(ValueError):
            ingest(source, **self.meta)
        with patch("giza.intake.shutil.which", return_value=None):
            source.write_bytes(b"\x00\x00\x00\x18ftypisom")
            self.assertIsNone(ingest(source, **self.meta)["probe"])
            with self.assertRaises(ValueError):
                ingest(source, at="1.0", **self.meta)

    @unittest.skipUnless(shutil.which("ffmpeg"), "Optionales FFmpeg fehlt")
    def test_synthetic_video_tracks_capture_family_and_actual_pts(self):
        clip = self.root / "test.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc=size=64x64:duration=1:rate=4", "-threads:v", "1",
                        "-c:v", "ffv1", str(clip)], check=True)
        a = ingest(clip, at="0.31", **self.meta)
        b = ingest(clip, at="0.45", **self.meta)
        self.assertEqual(a["frame"], b["frame"])
        self.assertEqual(a["frame"]["parent_sha256"], a["sha256"])
        self.assertEqual(a["frame"]["origin"], a["origin"])
        self.assertNotEqual(a["record_sha256"], b["record_sha256"])
        loc = a["locator"]
        n, d = loc["time_base"]
        self.assertAlmostEqual(loc["pts"] * n / d, 0.5)
        self.assertEqual(len(list((self.vault / "objects").iterdir())), 2)
        frame = self.vault / "objects" / a["frame"]["sha256"]
        self.assertTrue(frame.read_bytes().startswith(b"\x89PNG"))
        with self.assertRaises(ValueError):
            ingest(clip, at="4", **self.meta)
        copy = self.root / "export.png"
        copy.write_bytes(frame.read_bytes())
        with self.assertRaises(ValueError):
            ingest(copy, **{**self.meta, "origin": "OTHER"})
        self.assertEqual(len(list((self.vault / "records").iterdir())), 2)


if __name__ == "__main__":
    unittest.main()
