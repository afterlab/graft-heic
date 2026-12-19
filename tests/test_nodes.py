"""Tests for the HEIC loader. Run from the repository root with the plugin's Python environment:

    python -m unittest discover -s tests
"""

from __future__ import annotations

import logging
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from graft_heic import nodes  # noqa: E402

INPUT = ROOT / "examples" / "input"
CTX = SimpleNamespace(log=logging.getLogger("test"))


def load(name: str, icc: str = "convert to sRGB"):
    out = nodes.load_image_heic(CTX, file=SimpleNamespace(path=str(INPUT / name)), icc=icc)
    return out["image"].tensor if hasattr(out["image"], "tensor") else out["image"], out["mask"]


class LoadHeic(unittest.TestCase):
    def test_size_and_range(self):
        image, _ = load("photo.heic")
        self.assertEqual(tuple(image.shape), (1, 792, 1280, 3))
        self.assertGreaterEqual(float(image.min()), 0.0)
        self.assertLessEqual(float(image.max()), 1.0)

    def test_orientation_is_applied(self):
        # photo-rotated.heic stores the picture turned and carries EXIF orientation 6: it must come out like photo.heic.
        plain, _ = load("photo.heic")
        turned, _ = load("photo-rotated.heic")
        self.assertEqual(tuple(turned.shape), tuple(plain.shape))
        self.assertLess(float((plain - turned).abs().mean()) * 255, 1.0)

    def test_display_p3_is_converted(self):
        plain, _ = load("photo.heic")
        converted, _ = load("photo-display-p3.heic")
        ignored, _ = load("photo-display-p3.heic", icc="ignore")
        self.assertLess(float((plain - converted).abs().mean()) * 255, 1.5)
        self.assertGreater(float((plain - ignored).abs().mean()) * 255, 2.5)

    def test_no_alpha_gives_an_empty_mask(self):
        _, mask = load("photo.heic")
        mask = mask.tensor if hasattr(mask, "tensor") else mask
        self.assertEqual(float(mask.max()), 0.0)


if __name__ == "__main__":
    unittest.main()
