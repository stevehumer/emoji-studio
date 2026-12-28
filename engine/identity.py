"""Private visual evidence. Angles describe the nose direction in the image."""

import json

from .review import digest

ANGLES = (
    "unknown",
    "front",
    "turn-left",
    "turn-right",
    "profile-left",
    "profile-right",
    "up",
    "down",
    "multiple",
)
KINDS = ("photo", "illustration", "sheet", "render")
STATES = ("confirmed", "inferred", "uncertain", "ask")


def validate(angle, kind):
    if angle not in ANGLES or kind not in KINDS:
        raise ValueError("Choose a listed view and reference type.")


def views(p):
    primary = {"file": p["photo"], "role": "Primary", **p.get("primary_view", {})}
    return [
        {"angle": "unknown", "kind": "photo", **v}
        for v in [primary] + p.get("photos", [])
    ]


def note(p, trait, status, detail):
    if status not in STATES or not all(
        isinstance(s, str) and s.strip() for s in (trait, detail)
    ):
        raise ValueError("Give a feature, a status and the evidence or open question.")
    trait, detail = trait.strip().lower(), detail.strip()
    if len(trait) > 60 or len(detail) > 600:
        raise ValueError(
            "Use up to 60 characters for the feature and 600 for the note."
        )
    p.setdefault("traits", {})[trait] = {"status": status, "detail": detail}
    return f"Identity · {trait} · {status} · {detail}"


def context(p):
    # Old projects have no evidence fingerprint until explicitly annotated.
    data = [
        p.get("traits"),
        p.get("primary_view"),
        [
            [v["file"], v["kind"], v["angle"], v["role"]]
            for v in p.get("photos", [])
            if "angle" in v
        ],
    ]
    if any(data):
        return digest(json.dumps(data, sort_keys=True).encode())


def match(p, angle):
    if angle in ("unknown", "multiple"):
        return []
    return [v for v in views(p) if v["angle"] == angle]


def describe(p, angle="unknown"):
    lines = []
    for trait, entry in p.get("traits", {}).items():
        lines.append(f'{entry["status"].upper()} · {trait} · {entry["detail"]}')
    if p.get("traits"):
        lines.append(
            "Preserve confirmed traits. Verify guesses. Resolve questions that affect this pose."
        )
    if angle != "unknown":
        hits = match(p, angle)
        lines.append("Requested view (viewer-relative) · " + angle)
        lines.extend(f'Matching {v["kind"]} · {v["file"]} · {v["role"]}' for v in hits)
        if not hits:
            lines.append(
                "No exact view. Inspect any sheet manually. Keep hidden features uncertain."
            )
        elif all(v["kind"] != "photo" for v in hits):
            lines.append(
                "Derived view only. Check likeness against the primary reference."
            )
    return lines
