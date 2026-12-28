"""Shared review and handoff for the local app and CLI. No image generation."""

import json
import math

from .review import digest
from . import identity

LEVELS = [
    "Natural · use expression and posture",
    "Accent · one bold cue beside the face",
    "Prop · an oversized object he or she can actually grip",
    "Scene · one impossible situation with a clear physical action",
]


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def compare_pose(row, item, ref):
    """Pose differences are prompts for review. Ratios use the visible cheek chord."""
    points = item["marks"]

    def dist(a, b):
        if a in points and b in points:
            return math.dist(points[a], points[b])

    width = dist("cheekL", "cheekR")
    if width and width > 1:
        row["face_px"] = width
        for name, a, b in [
            ("eye_face", "eyeL", "eyeR"),
            ("mouth_face", "lipL", "lipR"),
            ("lower_face", "nose", "chin"),
            ("jaw_face", "jawL", "jawR"),
        ]:
            if (length := dist(a, b)) is not None:
                row[name] = length / width
    if ref is None:
        return
    missing = []
    for field, limit in [
        ("face_px", 0.12),
        ("eye_face", 0.12),
        ("mouth_face", 0.15),
        ("lower_face", 0.13),
        ("jaw_face", 0.13),
        ("lip_nose", 0.07),
    ]:
        if not ref.get(field) and not (field == "lip_nose" and field in ref):
            continue
        if field not in row:
            missing.append(field)
            continue
        shift = (
            row[field] - ref[field]
            if field == "lip_nose"
            else row[field] / ref[field] - 1
        )
        row[field + "_shift"] = round(shift, 4)
        if abs(shift) > limit:
            row["flags"].append("Compare " + field.replace("_", " "))
    if missing:
        row["unmeasured"] = missing
        row["flags"].append("Compare visible features with a pose peer")
    if row.get("face_px", 100) < 32:
        row["flags"].append("Face below 4 px at 16")
    if not points and not item.get("review", {}).get("exception", "").strip():
        row["holds"].append("Mark visible features or explain full occlusion")


def validate_review(d):
    need(isinstance(d, dict), "Use a review record.")
    box = d.get("box")
    if box is not None:
        need(
            isinstance(box, list)
            and len(box) == 4
            and all(type(x) in (int, float) and 0 <= x <= 128 for x in box)
            and box[0] < box[2]
            and box[1] < box[3],
            "Mark two opposite corners within 128 px.",
        )
    need(d.get("decision", "") in ("", "keep", "revise"), "Choose a review outcome.")
    for field in ("read", "identity", "exception"):
        need(isinstance(d.get(field, ""), str), "Review notes must be text.")
    need(
        set(d)
        <= {
            "box",
            "identity",
            "read",
            "exception",
            "decision",
            "anchor",
            "plan",
            "secondary",
            "evidence",
            "proof",
        },
        "Unknown review key.",
    )


def plan(p, n):
    return p.get("plans", {}).get(n, {"meaning": "", "cue": "", "level": 0, "peer": ""})


def reference_id(p):
    return (p.get("secondary_reference") or {}).get("id")


def binding(p, k):
    spec = plan(p, p["items"][k]["name"])
    return {
        "proof": k,
        "anchor": p["anchor"] or p.get("study_reference") or k,
        "secondary": reference_id(p),
        "evidence": identity.context(p),
        "plan": digest(
            json.dumps(
                [spec, p["selections"].get(spec.get("peer"))], sort_keys=True
            ).encode()
        ),
    }


def review(p, k, row):
    ip = p["items"][k]
    spec = plan(p, ip["name"])
    d = ip.get("review", {})
    angle = spec.get("angle", "unknown")
    if angle != "unknown" and not identity.match(p, angle):
        row["flags"].append("No exact view for " + angle + ". Check the pose manually")
    if any(t["status"] in ("uncertain", "ask") for t in p.get("traits", {}).values()):
        row["flags"].append("Open identity questions. Check relevance to this pose")
    row["intent"] = spec["meaning"]
    row["cue"] = spec["cue"]
    row["level"] = spec["level"]
    box = d.get("box") if d else p.get("prior_cues", {}).get(k)
    if box:
        row["cue_basis"] = "review" if d else "legacy estimate"
        x, y, u, v = box
        # Bounding box describes the cue, not an automatically segmented silhouette.
        for s in [16, 20, 24, 32]:
            w, h = (u - x) * s / 128, (v - y) * s / 128
            row[f"cue_{s}"] = f"{w:.1f} × {h:.1f}"
        if max(u - x, v - y) < 32 or min(u - x, v - y) < 16:
            row["flags"].append("Check tiny cue at 16 px")
    row["review_status"] = (
        "prior approval" if k in p.get("prior_winners", []) else "unreviewed"
    )
    if not d and row["review_status"] == "prior approval" and identity.context(p):
        row["flags"].append("Compare legacy approval with current identity notes")
    if d:
        row["review_status"] = d.get("decision") or "unreviewed"
        row["observed"] = d.get("read", "")
        row["likeness"] = d.get("identity", "")
        current = binding(p, k)
        winner = p["selections"].get(ip["name"]) == k
        # Adding a supplemental reference never undoes an existing approval.
        if winner and current["evidence"] != d.get("evidence"):
            row["flags"].append("Identity evidence changed after approval")
            current.pop("evidence")
        if winner and current["secondary"] != d.get("secondary"):
            row["flags"].append("Alternate added after approval")
            current.pop("secondary")
        if any(d.get(q) != x for q, x in current.items()):
            row["review_status"] = "changed context"
            row["flags"].append("Recheck references or reaction plan")
    if row["review_status"] == "revise":
        row["holds"].append("Reviewer requested revision")


def ready(p, k, row):
    if row["review_status"] == "prior approval":
        return
    d = p["items"][k].get("review", {})
    spec = plan(p, p["items"][k]["name"])
    need(
        row["review_status"] == "keep",
        "Complete the visual review on this version and current references.",
    )
    need(
        d.get("identity", "").strip() and d.get("read", "").strip(),
        "Record identity and the small-size read separately.",
    )
    need(
        spec["meaning"].strip() and spec["cue"].strip(),
        "Save the intended reply and its main cue.",
    )
    need(
        d.get("box") or d.get("exception", "").strip(),
        "Mark the cue or explain why a box would mislead.",
    )
    if "Check tiny cue at 16 px" in row["flags"]:
        need(
            d.get("exception", "").strip(),
            "Explain which other cue carries the reaction or revise it.",
        )


def handoff(p, folder, n=None):
    lines = [
        "# " + p["name"] + " · Emoji Studio",
        "",
        p["brief"],
        "",
        "Revision "
        + str(p["revision"])
        + " • "
        + str(len(p["selections"]))
        + " of "
        + str(len(p["roster"]))
        + " selected",
        "Latest local release  " + (p["releases"][-1] if p["releases"] else "None"),
        "",
        "Private project folder  " + str(folder),
    ]
    for i, r in enumerate(identity.views(p)):
        lines.append(
            f'View {i} · {r["kind"]} · {r["angle"]} · {r["file"]} · {r["role"]}'
        )
    lines.extend(
        identity.describe(p, plan(p, n).get("angle", "unknown") if n else "unknown")
    )
    if not p.get("photos"):
        lines.append(
            "One reference registered. Check a different expression or angle if available."
        )
    if p["anchor"]:
        lines.append(
            "Approved face  "
            + p["items"][p["anchor"]]["name"]
            + " · art/"
            + p["anchor"]
            + "-source.png"
        )
    if s := p.get("secondary_reference"):
        lines.append("Alternate expression  " + s["label"] + " · " + s["source"])
    else:
        lines.append(
            "No alternate approved. Test a quiet and an expressive reaction before a large run."
        )
    lines += ["", "## Winners and drafts"]
    for r in p["roster"]:
        k = p["selections"].get(r)
        versions = [a for a, b in p["items"].items() if b["name"] == r]
        lines.append(
            "- "
            + r
            + " · "
            + ("art/" + k + "-proof.png" if k else "open")
            + " · "
            + str(len(versions))
            + " versions"
        )
        if versions and versions[-1] != k:
            last = versions[-1]
            review = p["items"][last].get("review", {})
            lines.append(
                "  Latest unselected version  "
                + last
                + " · "
                + (review.get("decision") or "unselected, may be rejected")
            )
            if r == n:
                lines.append(
                    "  " + p["items"][last]["notes"] + " " + review.get("read", "")
                )
    if n:
        spec = plan(p, n)
        prior = p["selections"].get(n)
        peer = p["selections"].get(spec["peer"])
        lines += [
            "",
            "## " + p["name"] + "-" + n,
            "Reply  " + (spec["meaning"] or n),
            "Main cue  " + (spec["cue"] or "Choose before drawing"),
            LEVELS[spec["level"]],
        ]
        if prior:
            lines += [
                "Keep current winner until approval. Pose reference  art/"
                + prior
                + "-source.png",
                p["items"][prior]["notes"],
            ]
        if peer:
            lines.append("Pose peer  art/" + peer + "-source.png")
        lines += [
            (
                "Use this person’s clean anchor for identity and an appropriate expression peer. "
                "Preserve hairline, natural asymmetry, eye shape, jaw, neck, clothing and colors. "
                "Change one variable per variant. Make an original transparent square with a narrow margin. "
                "Aim for a main cue around 40–56 px on the 128 proof, with a 1 px stroke at 16 where possible. "
                "Keep the eyes clear. Check hand side, grip, depth and the working surface."
            )
        ]
    lines += ["", "## Recent decisions"] + [
        "- " + event[:250] for _, event in p["history"][-4:]
    ]
    lines += [
        "",
        (
            "Use AGENTS.md. Preserve prior proofs. Compare at source and at 128, 32, 24, 20 and 16 on both themes. "
            "Judge identity and the intended reply separately. Present alternatives with a recommendation. "
            "Only approve or package when asked."
        ),
    ]
    return "\n".join(lines) + "\n"
