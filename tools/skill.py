"""Build or install a self-contained Emoji Studio skill from a source checkout."""

import argparse
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = "emoji-studio"
APP = """LICENSE README.md AGENTS.md CHANGELOG.md CONTRIBUTING.md
requirements.txt studio.py presets.json index.html ui.js
docs/Skill.md evals/README.md evals/run.py evals/cases.json evals/rubric.json docs/Anatomy.md docs/Getting-started.md docs/Identity.md docs/Pip.md docs/Playbook.md
docs/Review.md docs/review.png docs/preview.png
engine/__init__.py engine/ballot.py engine/continuity.py engine/dashboard.html
engine/dashboard.js engine/dashboard.py engine/demo.py engine/gallery.html
engine/geometry.py engine/gift.py engine/identity.py engine/pairs.py engine/review.py
quick-pack/index.html quick-pack/pack.js quick-pack/style.css
examples/coffee.png examples/happy.json examples/happy.png examples/laugh.png
examples/thanks.png examples/pip/approved.json examples/pip/study.json""".split()
PIP = "coffee happy idea laugh oops popcorn snooze thanks thinking this-is-fine wave yes".split()


def contents():
    # No directory walks. In particular, never include agent-local paths or user data.
    files = {}
    for name in ("SKILL.md", "agents/openai.yaml"):
        files[name] = (ROOT / "skills" / SKILL / name).read_bytes()
    images = [
        f"examples/pip/{n}-{v}{suffix}.png"
        for n in PIP
        for v in "ab"
        for suffix in ("", "-proof")
    ]
    for name in APP + images:
        src = ROOT / name
        if src.is_symlink() or ROOT not in src.resolve().parents:
            raise ValueError("Unexpected path " + name)
        files["studio/" + name] = src.read_bytes()
    return files


def build(path):
    files = {SKILL + "/" + k: v for k, v in contents().items()}
    with ZipFile(path, "x", ZIP_DEFLATED) as archive:
        for k, data in files.items():
            archive.writestr(k, data)
    with ZipFile(path) as archive:
        if archive.namelist() != list(files) or any(
            archive.read(k) != v for k, v in files.items()
        ):
            raise ValueError("Archive verification failed")


def install(target):
    agent = (
        Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser()
        if target == "codex"
        else Path.home() / ".claude"
    )
    path = agent / "skills" / SKILL
    files = contents()
    path.mkdir(exist_ok=False, parents=True)
    for name, data in files.items():
        dest = path / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        with dest.open("xb") as stream:
            stream.write(data)
    print(path)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    commands.add_parser("install").add_argument("target", choices=["codex", "claude"])
    commands.add_parser("build").add_argument(
        "--out", type=Path, default="Emoji-Studio-Skill.zip"
    )
    args = cli.parse_args()
    try:
        if args.action == "build":
            build(args.out)
        else:
            install(args.target)
    except FileExistsError as e:
        cli.error(f"Already exists. Move the old copy aside first. {e.filename}")
