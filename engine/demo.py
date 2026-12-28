"""A reproducible, fictional study. Loading it never records a vote."""

import json
from pathlib import Path

from .review import digest

ROOT = Path(__file__).resolve().parents[1] / "examples" / "pip"


def load(studio, name):
    study = json.loads((ROOT / "study.json").read_text(encoding="utf-8"))
    assets = {}
    for n, record in study.items():
        for letter, item in record["versions"].items():
            stem = studio.slug(n + "-" + letter.lower())
            src, proof = [
                (ROOT / (stem + suffix)).read_bytes()
                for suffix in (".png", "-proof.png")
            ]
            if digest(src) != item["source"] or digest(proof) != item["proof"]:
                raise ValueError(
                    f"Changed artwork for {stem}. Check the study before importing."
                )
            assets[n, letter] = src, proof
    p = studio.create(
        name,
        list(study),
        "Pip · Red panda with two tufts, cream eyebrows and cheek fans, warm orange fur, red blush and a mint hoodie. Compare against Happy A. Paws are stylized mittens.",
        assets["happy", "A"][0],
    )
    p["primary_view"] = {"kind": "illustration", "angle": "front"}
    p["recommendations"] = {}
    for n, record in study.items():
        studio.set_plan(
            p,
            n,
            {
                "meaning": record["meaning"],
                "cue": record["cue"],
                "level": record["level"],
                "peer": "",
            },
        )
        for letter, item in record["versions"].items():
            key = studio.add(p, n, *assets[n, letter])
            if n == "happy" and letter == "A":
                p["study_reference"] = key
            studio.edit(p, key, item["form"])
            if letter == record["pick"]:
                p["recommendations"][n] = {"key": key, "reason": record["reason"]}
    studio.save(p, "Loaded Pip study. All votes open.")
    return p
