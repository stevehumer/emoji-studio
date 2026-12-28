"""Run from the studio directory. Exercises copies only, never a live export."""

import copy
import tempfile
import unittest
import zipfile
from pathlib import Path

import studio as t


class Study(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        here = t.HOME
        self.addCleanup(setattr, t, "HOME", here)
        examples = Path(__file__).resolve().parents[1] / "examples"
        self.samples = []
        for name in ["happy", "laugh", "coffee"]:
            b = (examples / (name + ".png")).read_bytes()
            item = {
                "pose": "front",
                "limbs": "none",
                "marks": {
                    "crown": [62, 15],
                    "chin": [63, 100],
                    "eyeL": [47, 64],
                    "eyeR": [84, 63],
                    "nose": [65, 71],
                    "lipL": [55, 79],
                    "lipR": [75, 79],
                    "cheekL": [21, 78],
                    "cheekR": [105, 78],
                },
                "notes": "Synthetic test coordinates",
                "anatomy": {},
            }
            self.samples.append((b, b, item))
        t.HOME = Path(self.tmp.name)
        self.p = t.create("trial", ["happy"], "PRIVATE", self.samples[0][0])

    def candidate(self, n, index):
        src, lo, i = self.samples[index]
        t.set_plan(
            self.p, n, {"meaning": "well done", "cue": "smile", "peer": "", "level": 1}
        )
        key = t.add(self.p, n, src, lo)
        form = copy.deepcopy(
            {k: i[k] for k in ["marks", "anatomy", "pose", "notes", "limbs"]}
        )
        form["review"] = {
            "identity": "test comparison",
            "read": "test read",
            "box": [15, 28, 74, 65],
            "decision": "keep",
        }
        t.edit(self.p, key, form)
        return key, form

    def test_new_add_refine(self):
        p = self.p
        k, _ = self.candidate("happy", 0)
        t.approve(p, k, True)
        first = t.export(p)
        manifest = (first / "manifest.json").read_bytes()
        other, form = self.candidate("cheer", 1)
        prior = t.read("trial")
        with self.assertRaises(ValueError):
            t.export(p)
        t.approve(p, other, False)
        with self.assertRaises(ValueError):
            t.save(prior, "stale")
        new, form = self.candidate("cheer", 2)
        self.assertEqual(t.read("trial")["selections"]["cheer"], other)
        form["review"]["box"] = [10, 12, 18, 20]
        t.edit(p, new, form)
        with self.assertRaises(ValueError):
            t.approve(p, new, False)
        form["review"]["exception"] = "Test only, face still reads."
        t.edit(p, new, form)
        t.approve(p, new, False)
        second = t.export(p)
        self.assertEqual(manifest, (first / "manifest.json").read_bytes())
        self.assertEqual(t.doctor(p), [])
        with zipfile.ZipFile(second / "Packages/Trial-2-Share.zip") as z:
            self.assertEqual(
                set(z.namelist()), {"Index.html", "trial-happy.png", "trial-cheer.png"}
            )
            self.assertEqual(z.read("trial-cheer.png"), self.samples[2][1])
            self.assertNotIn(b"PRIVATE", z.read("Index.html"))

    def test_reject_stale_or_missing_review(self):
        p = self.p
        k, f = self.candidate("happy", 0)
        t.approve(p, k, True)
        new, f = self.candidate("job", 1)
        for field in ["identity", "read"]:
            d = copy.deepcopy(f)
            d["review"][field] = ""
            t.edit(p, new, d)
            with self.assertRaises(ValueError):
                t.approve(p, new, False)
        t.edit(p, new, f)
        t.set_plan(
            p,
            "job",
            {"level": 3, "meaning": "different", "cue": "smile", "peer": "happy"},
        )
        with self.assertRaises(ValueError):
            t.approve(p, new, False)
        t.edit(p, new, f)
        t.approve(p, new, False)
        t.file(p, new, "source").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            t.export(p)

    def test_expression_drift(self):
        p = self.p
        k, f = self.candidate("happy", 0)
        t.approve(p, k, True)
        new, f = self.candidate("job", 1)
        f["pose"] = "expression"
        f["marks"]["lipL"] = [16, 72]
        t.edit(p, new, f)
        self.assertIn("Compare lip nose", t.audit(p)[new]["flags"])
        self.assertEqual(t.file(p, k, "proof").read_bytes(), self.samples[0][1])

    def test_photo_and_approval(self):
        p = self.p
        with self.assertRaises(ValueError):
            t.add_photo(p, (t.folder("trial") / p["photo"]).read_bytes(), "duplicate")
        k, f = self.candidate("happy", 0)
        f["review"]["decision"] = "revise"
        t.edit(p, k, f)
        with self.assertRaises(ValueError):
            t.approve(p, k, True)
        self.assertIsNone(p["anchor"])
        self.assertIsNone(t.read("trial")["anchor"])
