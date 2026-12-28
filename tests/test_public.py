"""Verify the distributable using only checked-in fixtures."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import studio
from tools.build_quick_pack import build


class PublicExamples(unittest.TestCase):
    def test_download(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "demo.zip"
            build(dest)
            with ZipFile(dest) as archive:
                self.assertEqual(len(archive.namelist()), 9)
                self.assertNotIn(b"../examples", archive.read("Quick Pack.html"))
                samples = (
                    archive.read("Quick Pack.html")
                    .split(b'id="samples">')[1]
                    .split(b"</script>")[0]
                )
                self.assertEqual(len(json.loads(samples)), 12)
                self.assertFalse(any("projects" in name for name in archive.namelist()))

    def test_walkthrough(self):
        src = Path(__file__).resolve().parents[1] / "examples"
        image = (src / "happy.png").read_bytes()
        record = json.loads((src / "happy.json").read_text())
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(studio, "HOME", Path(folder)),
        ):
            p = studio.create("pip", ["happy"], "private notes", image)
            studio.set_plan(
                p, "happy", {"meaning": "Happy", "level": 0, "cue": "Smile", "peer": ""}
            )
            key = studio.add(p, "happy", image, image)
            studio.edit(p, key, record)
            studio.approve(p, key, True)
            release = studio.export(p)
            with ZipFile(release / "Packages/Pip-1-Share.zip") as archive:
                self.assertEqual(
                    set(archive.namelist()), {"Index.html", "pip-happy.png"}
                )
                self.assertEqual(archive.read("pip-happy.png"), image)
                self.assertNotIn(b"private notes", archive.read("Index.html"))
