"""Temporary fictional projects only."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import studio
from engine import continuity, identity
from evals import run
from tools import skill


class Evidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        local = patch.object(studio, "HOME", self.root)
        local.start()
        self.addCleanup(local.stop)
        self.examples = studio.ROOT / "examples"
        b = (self.examples / "happy.png").read_bytes()
        self.p = studio.create("tester", ["happy"], "", b)
        self.plan = dict(meaning="smile", cue="teeth", peer="", level=0)
        studio.set_plan(self.p, "happy", self.plan)
        self.k = studio.add(self.p, "happy", b, b)
        self.form = json.loads((self.examples / "happy.json").read_text())
        studio.edit(self.p, self.k, self.form)

    def test_legacy_draft_and_change(self):
        p, k = self.p, self.k
        p["items"][k]["review"].pop("evidence")
        self.assertEqual(studio.audit(p)[k]["review_status"], "keep")
        studio.save(p, identity.note(p, "Ear", "ask", "Which side?"))
        self.assertEqual(studio.audit(p)[k]["review_status"], "changed context")
        with self.assertRaises(ValueError):
            studio.recommend(p, k, "old")
        studio.save(p, identity.note(p, "ear", "confirmed", "Left"))
        self.assertEqual(len(p["traits"]), 1)
        self.assertIn(
            "CONFIRMED · ear · Left",
            continuity.handoff(studio.read("tester"), self.root),
        )
        studio.edit(p, k, self.form)
        studio.recommend(p, k, "Current")
        self.assertFalse(p["selections"])

    def test_new_reference_preserves_winner_and_privacy(self):
        p, k = self.p, self.k
        studio.approve(p, k, True)
        studio.set_view(p, 0, "front", "illustration")
        private = (self.examples / "coffee.png").read_bytes()
        studio.add_photo(p, private, "PRIVATE source", "multiple", "sheet")
        studio.save(p, identity.note(p, "fur", "inferred", "PRIVATE trait"))
        self.assertEqual(p["selections"], {"happy": k})
        self.assertIn(
            "Identity evidence changed after approval", studio.audit(p)[k]["flags"]
        )
        self.assertEqual(studio.doctor(p), [])
        release = studio.export(p)
        packages = list((release / "Packages").glob("*.zip"))
        self.assertEqual(len(packages), 2)
        for package in packages:
            with ZipFile(package) as pack:
                for filename in pack.namelist():
                    self.assertNotIn(b"PRIVATE", pack.read(filename))
                    self.assertNotEqual(private, pack.read(filename))

    def test_view_and_direction(self):
        p = self.p
        b = (self.examples / "coffee.png").read_bytes()
        studio.add_photo(p, b, "pose only", "turn-right", "render")
        studio.set_plan(p, "happy", dict(self.plan, angle="turn-left"))
        self.assertIn("No exact view", continuity.handoff(p, self.root, "happy"))
        studio.set_view(p, 1, "turn-left", "render")
        studio.set_plan(p, "happy", self.plan)
        self.assertIn("Derived view only", continuity.handoff(p, self.root, "happy"))
        self.assertEqual(studio.audit(p)[self.k]["review_status"], "changed context")
        for bad in [-1, 2, True]:
            with self.assertRaises(ValueError):
                studio.set_view(p, bad, "front", "photo")
        with self.assertRaises(ValueError):
            studio.set_plan(p, "happy", dict(self.plan, angle="multiple"))
        with self.assertRaises(ValueError):
            identity.note(p, "hair", "certain", "maybe")
        with self.assertRaises(ValueError):
            studio.set_view(p, 0, "right", "photo")

    def test_install_zip_and_run(self):
        out = self.root / "Skill.zip"
        skill.build(out)
        with ZipFile(out) as archive:
            self.assertTrue(
                all(x.startswith("emoji-studio/") for x in archive.namelist())
            )
            self.assertFalse(
                any(
                    "projects/" in x or "references/local" in x
                    for x in archive.namelist()
                )
            )
            archive.extractall(self.root)
        with patch.dict(os.environ, CODEX_HOME=str(self.root)):
            skill.install("codex")
            with self.assertRaises(FileExistsError):
                skill.install("codex")
        with patch.object(Path, "home", return_value=self.root):
            skill.install("claude")
            self.assertTrue(
                (self.root / ".claude/skills/emoji-studio/SKILL.md").is_file()
            )
        app = self.root / "emoji-studio" / "studio"

        def cli(*args):
            return subprocess.check_output(
                [sys.executable, "studio.py", *args],
                cwd=app,
                env={
                    **os.environ,
                    "PYTHONIOENCODING": "utf-8",
                    "EMOJI_STUDIO_HOME": str(self.root),
                },
                encoding="utf-8",
            )

        cli("view", "tester", "0", "--kind", "illustration", "--angle", "front")
        cli("trait", "tester", "hood", "confirmed", "Mint")
        cli(
            "plan",
            "tester",
            "happy",
            "--meaning",
            "smile",
            "--cue",
            "eyes",
            "--angle",
            "front",
        )
        text = cli("resume", "tester", "happy")
        self.assertIn("Matching illustration", text)
        self.assertIn("CONFIRMED · hood · Mint", text)
        self.assertEqual(len(list((app / "examples" / "pip").glob("*.png"))), 48)

    def test_blind_packets(self):
        dest = self.root / "blind"
        run.prepare(dest)
        grades = json.loads((dest / "grades.json").read_text())
        self.assertEqual(set(grades), set(run.load("rubric.json")))
        self.assertEqual(len(grades), len(run.load("cases.json")))
        self.assertFalse((dest / "rubric.json").exists())
        self.assertTrue((dest / "08" / "A.png").is_file())
        with self.assertRaises(ValueError):
            run.score(dest)
        for key in grades:
            (dest / key / "response.md").write_text("test")
            grades[key] = {"pass": True, "evidence": "test"}
        (dest / "grades.json").write_text(json.dumps(grades))
        with patch("builtins.print"):
            run.score(dest)
        grades["01"]["pass"] = False
        (dest / "grades.json").write_text(json.dumps(grades))
        with self.assertRaises(SystemExit), patch("builtins.print"):
            run.score(dest)
