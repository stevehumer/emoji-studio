"""Blind, offline agent evaluation. Never passes responses to a model."""

import argparse
import json
from pathlib import Path
from shutil import copyfile

BASE = Path(__file__).resolve().parent


def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def prepare(dest):
    cases = load("cases.json")
    dest.mkdir(parents=True, exist_ok=False)
    scores = {}
    for case in cases:
        folder = dest / case["id"]
        folder.mkdir()
        prompt = "Use Emoji Studio to answer this review request. Do not change a project.\n\n"
        prompt += case["request"] + "\n\n" + case["evidence"] + "\n"
        (folder / "request.md").write_text(prompt, encoding="utf-8")
        for label, name in zip("AB", case.get("assets", [])):
            copyfile(BASE.parent / "examples" / "pip" / name, folder / (label + ".png"))
        scores[case["id"]] = {"pass": None, "evidence": ""}
    (dest / "grades.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")


def score(dest):
    grades = json.loads((dest / "grades.json").read_text(encoding="utf-8"))
    rubric = load("rubric.json")
    if set(grades) != set(rubric):
        raise ValueError("Use every case exactly once.")
    failed = []
    for key, grade in grades.items():
        if (
            type(grade["pass"]) is not bool
            or not grade["evidence"].strip()
            or not (dest / key / "response.md").read_text(encoding="utf-8").strip()
        ):
            raise ValueError(f"Missing answer, judgment or evidence for {key}")
        if not grade["pass"]:
            failed.append(key)
    print(f"{len(grades) - len(failed)}/{len(grades)} cases passed reviewer scoring.")
    if failed:
        raise SystemExit("Revisit " + ", ".join(failed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "score"))
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    (prepare if args.action == "prepare" else score)(args.dest)
