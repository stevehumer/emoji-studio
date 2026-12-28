"""Run the fictional pack through a real project in a temporary directory."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import studio
from engine import dashboard, demo


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        scope = patch.object(studio, "HOME", Path(tmp.name))
        scope.start()
        cls.addClassCleanup(scope.stop)
        demo.load(studio, "sample")

    def test_audit_snapshot(self):
        p = studio.read("sample")
        rows = studio.audit(p)
        self.assertEqual(len(rows), 24)
        self.assertFalse([r["holds"] for r in rows.values() if r["holds"]])
        self.assertFalse(p["selections"])
        self.assertIsNone(p["anchor"])
        with self.assertRaises(ValueError):
            studio.export(p)
        groups = dashboard.snapshot(p, rows, studio.file)
        self.assertEqual(len(groups["groups"]), 12)
        self.assertEqual(len(groups["pairs"]), 24)
        for g in groups["groups"]:
            self.assertEqual(len(g["options"]), 2)
            self.assertEqual(sum(v["pick"] for v in g["options"]), 1)
            for v in g["options"]:
                self.assertNotIn("source", v)
                self.assertGreaterEqual(min(v["row"]["padding_TRBL"]), 2)
                self.assertIn("cue_16", v["row"])
        with self.assertRaises(ValueError):
            demo.load(studio, "sample")

    def test_private_and_safe_render(self):
        p = studio.read("sample")
        p["brief"] = "PRIVATE-PORTRAIT-CONTEXT"
        p["history"].append([0, "PRIVATE-HISTORY"])
        p["items"][p["study_reference"]]["notes"] = "</script><script>alert(1)</script>"
        page = dashboard.render(p, studio.audit(p), studio.file)
        self.assertNotIn(b"PRIVATE-", page)
        self.assertNotIn(b"<script>alert", page)
        self.assertNotIn(b"STUDY_DATA", page)
        self.assertNotIn(b'src="/dashboard.js"', page)
        self.assertIn(b"\\u003c/script", page)

    def test_different_anchor_requires_recheck(self):
        p = studio.read("sample")
        key = next(
            k
            for k, v in p["items"].items()
            if v["name"] == "happy" and v["version"] == 2
        )
        import copy

        form = copy.deepcopy(p["items"][key])
        form["review"]["decision"] = "keep"
        with patch.object(studio, "save"):
            studio.edit(p, key, form)
            studio.approve(p, key, True)
            rows = studio.audit(p)
            self.assertEqual(
                rows[p["recommendations"]["wave"]["key"]]["review_status"],
                "changed context",
            )
            self.assertEqual(len(p["selections"]), 1)

    def test_published_set(self):
        from base64 import b64decode

        from tools.build_quick_pack import build

        p = studio.read("sample")
        approved = json.loads((demo.ROOT / "approved.json").read_text(encoding="utf-8"))
        self.assertEqual(list(approved), p["roster"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "quick.zip"
            build(path)
            with ZipFile(path) as z:
                samples = json.loads(
                    z.read("Quick Pack.html")
                    .split(b'id="samples">')[1]
                    .split(b"</script>")[0]
                )
        self.assertEqual(list(samples), p["roster"])
        for name, item in approved.items():
            k = item["proof"]
            self.assertEqual(p["items"][k]["name"], name)
            self.assertEqual(p["items"][k]["version"], "AB".index(item["version"]) + 1)
            self.assertEqual(p["items"][k]["source_sha"], item["source"])
            self.assertEqual(
                studio.file(p, k, "proof").read_bytes(),
                b64decode(samples[name], validate=True),
            )
        self.assertEqual(approved["happy"]["proof"], p["study_reference"])

    def test_training_release_isolated(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(studio, "HOME", Path(tmp)),
        ):
            p = demo.load(studio, "rehearsal")
            for n in p["roster"]:
                k = p["recommendations"][n]["key"]
                studio.approve(p, k, n == "happy")
            self.assertEqual(studio.doctor(p), [])
            path = studio.export(p)
            self.assertEqual(studio.doctor(p), [])
            with ZipFile(next((path / "Packages").glob("*-Share.zip"))) as z:
                self.assertEqual(len(z.namelist()), 13)
                for n, k in p["selections"].items():
                    self.assertEqual(
                        z.read("rehearsal-" + n + ".png"),
                        studio.file(p, k, "proof").read_bytes(),
                    )
                self.assertNotIn(b"review_status", z.read("Index.html"))

    def test_pick_and_edit(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(studio, "HOME", Path(tmp)),
        ):
            b = (demo.ROOT.parent / "happy.png").read_bytes()
            p = studio.create("test", ["happy"], "", b)
            studio.set_plan(
                p, "happy", {"meaning": "Glad", "cue": "Smile", "level": 0, "peer": ""}
            )
            k = studio.add(p, "happy", b, b)
            with self.assertRaises(ValueError):
                studio.recommend(p, k, "Unreviewed")
            f = json.loads((demo.ROOT.parent / "happy.json").read_text())
            studio.edit(p, k, f)
            studio.recommend(p, k, "Smile reads more clearly.")
            self.assertFalse(p["selections"])
            self.assertEqual(p["recommendations"]["happy"]["key"], k)
            f["notes"] = "New read"
            studio.edit(p, k, f)
            self.assertFalse(p["recommendations"])
