"""Color, silhouette and anatomy checks for transparent emoji proofs."""

import math

import numpy as np


def components(mask):
    pts = set(zip(*np.where(mask)))
    L = []
    while pts:
        part = [pts.pop()]
        for y, x in part:
            for i in range(y - 1, y + 2):
                for j in range(x - 1, x + 2):
                    if (i, j) in pts:
                        pts.remove((i, j))
                        part.append((i, j))
        L.append(len(part))
    return sorted(L, reverse=True)


def lab(hex):
    q = np.array(list(bytes.fromhex(hex[1:]))) / 255.0
    a = np.where(q > 0.04045, ((q + 0.055) / 1.055) ** 2.4, q / 12.92)
    xyz = (
        np.array(
            [
                [0.412456, 0.357576, 0.180438],
                [0.212673, 0.715152, 0.072175],
                [0.019334, 0.119192, 0.950304],
            ]
        )
        @ a
    ) / [0.95047, 1, 1.08883]
    x, y, z = np.where(xyz > 216 / 24389, xyz ** (1 / 3), (841 / 108 * xyz) + 4 / 29)
    return np.array([116 * y - 16, 500 * (x - y), 200 * (y - z)])


# v4.1. Hand measurements use visible projected segments in 128 px coordinates.
# Geometry is specific to a pose and direction of view. See docs/Anatomy.md.
def hand_metrics(hand, H):
    if not hand.get("pose") or not hand.get("side"):
        raise ValueError("Hand needs a pose and anatomical side")

    def length(segment):
        if len(segment) != 2 or any(
            len(p) != 2 or any(not 0 <= x < 128 for x in p) for p in segment
        ):
            raise ValueError("Invalid projected segment")
        size = math.dist(*segment)
        if size <= 0:
            raise ValueError("Empty projected segment")
        return size

    changes = {}
    span = length(hand["span"])
    changes["span_px"] = span
    if H:
        changes["span_H"] = span / H
    if hand.get("wrist"):
        changes["wrist_span"] = length(hand["wrist"]) / span
    if hand.get("stack"):
        pts = hand["stack"]
        if len(pts) != 5:
            raise ValueError("Four curled finger intervals require five marks")
        gaps = [length(pts[i : i + 2]) for i in range(4)]
        if abs(sum(gaps) - span) > 0.03 * span or any(
            math.dist(a, b) > 0.025 * span
            for a, b in zip(hand["span"], [pts[0], pts[-1]])
        ):
            raise ValueError("Recheck the ordered finger boundaries")
        changes["finger_max_min"] = max(gaps) / min(gaps)
        for key, w in zip(["index", "middle", "ring", "little"], gaps):
            changes[key + "_share"] = w / span
    if not hand.get("digits") and not hand.get("stack"):
        raise ValueError("Document the visible digit or explain the occlusion")
    for digit, marks in hand.get("digits", {}).items():
        if digit not in ["thumb", "index", "middle", "ring", "little"]:
            raise ValueError("Unknown digit")
        L = length(marks["extension"])
        W = [length(cut) for cut in marks["sections"]]
        if len(W) != 3:
            raise ValueError("Use three cross sections")
        for frac, cut in zip([0.35, 0.5, 0.65], marks["sections"]):
            p, q = np.array(marks["extension"])
            axis = (q - p) / L
            location = (np.mean(cut, axis=0) - p) @ axis / L
            if (
                abs(location - frac) > 0.055
                or abs(np.subtract(*cut) @ axis) > length(cut) * 0.15
            ):
                raise ValueError("Recheck " + digit + " section position or angle")
        mid = float(np.median(W))
        changes.update(
            {
                digit + "_" + name: value
                for name, value in {
                    "length_px": L,
                    "width_px": mid,
                    "length_span": L / span,
                    "width_span": mid / span,
                    "aspect": L / mid,
                    "taper": W[-1] / W[0],
                }.items()
            }
        )
        if hand.get("stack"):
            changes[digit + "_vs_finger"] = mid / float(np.median(gaps))
    return changes


def check_hands(n, items):
    row = items[n]["row"]
    d = items[n]["d"]
    if row["holds"]:
        return
    if d.get("hand_required") and not d.get("hands") and not d.get("hand_exclusion"):
        row["holds"].append("Missing hand marks or exclusion")
    if d.get("hand_exclusion"):
        row["hand_exclusion"] = d["hand_exclusion"]
    for i, h in enumerate(d.get("hands", [])):
        if h.get("proof") != row["sha256"]:
            row["holds"].append("Re-mark changed hand")
            continue
        key = "hand" + str(i + 1) + "_"
        values = hand_metrics(h, row["head_px"])
        row.update({key + k: round(v, 4) for k, v in values.items()})
        row[key + "pose"] = h["pose"]
        row[key + "side"] = h["side"]
        if values.get("finger_max_min", 1) > 1.7:
            row["flags"].append("Finger widths")
        if not h.get("peer"):
            if not h.get("basis"):
                row["holds"].append("Document hand reference or exception")
            continue
        name = h["peer"]
        other = items.get(name)
        if (
            not other
            or other["row"]["holds"]
            or other["row"]["sha256"] != h.get("peer_sha")
        ):
            row["holds"].append("Recheck hand reference")
            continue
        refhand = other["d"]["hands"][h.get("peer_index", 0)]
        if refhand["pose"] != h["pose"] or refhand.get("proof") != h["peer_sha"]:
            row["holds"].append("Incompatible hand pose or marks")
            continue
        ref = hand_metrics(refhand, other["row"]["head_px"])
        row[key + "peer"] = name
        tested = 0
        for field, v in values.items():
            if field not in ref:
                continue
            limit = next(
                (
                    a
                    for end, a in [
                        ("_length_span", 0.15),
                        ("_width_span", 0.15),
                        ("_aspect", 0.18),
                        ("_taper", 0.25),
                        ("_share", 0.35),
                        ("span_H", 0.15),
                        ("wrist_span", 0.20),
                        ("_vs_finger", 0.20),
                    ]
                    if field.endswith(end)
                ),
                None,
            )
            if limit is None:
                continue
            delta = v / ref[field] - 1
            tested += 1
            row[key + field + "_delta_pct"] = round(delta * 100, 2)
            if abs(delta) > limit:
                row["flags"].append("Hand " + field.replace("_", " "))
        if not tested or any(
            digit + "_aspect" not in ref for digit in h.get("digits", {})
        ):
            row["holds"].append("Need comparable digit landmarks")


def check_arms(row, d):
    """Projected landmark checks, opt-in for historic round compatibility."""
    if row["holds"] or not d.get("arm_required"):
        return
    if not d.get("arms"):
        row["holds"].append("Mark visible arms or document individual exclusions")
        return
    seen = set()
    for i, m in enumerate(d["arms"], 1):
        k = "arm" + str(i) + "_"
        try:
            if m.get("proof") != row["sha256"]:
                row["holds"].append("Re-mark changed arm")
                continue
            side = m["side"]
            if side not in ("left", "right") or side in seen:
                raise ValueError
            seen.add(side)
            row[k + "side"] = side
            if not m["basis"].strip():
                raise ValueError
            row[k + "basis"] = m["basis"]
            if m.get("exclusion", "").strip():
                row[k + "excluded"] = m["exclusion"]
                if m.get("bend_expected"):
                    row["flags"].append("Elbow unresolved")
                continue

            def point(name, arm=m):
                p = arm[name]
                if len(p) != 2 or not all(0 <= x < 128 for x in p):
                    raise ValueError
                return p

            H = row["head_px"]
            if not H:
                raise ValueError
            s, e, w = map(point, ("shoulder", "elbow", "wrist"))
            F = math.dist(e, w)
            U = math.dist(s, e)
            reach = math.dist(s, w)
            width = math.dist(point("edge1"), point("edge2"))
            if min(U, F, width, reach) < 1:
                raise ValueError
            angle = math.degrees(
                math.acos(
                    max(-1, min(1, (U * U + F * F - reach * reach) / (2 * U * F)))
                )
            )
            vals = {
                "upper_H": U / H,
                "fore_H": F / H,
                "reach_H": reach / H,
                "width_H": width / H,
                "fore_upper": F / U,
                "bend_deg": angle,
            }
            row.update({k + field: round(val, 4) for field, val in vals.items()})
            for q in ("bend_expected", "crease", "contour", "depth", "small_read"):
                if type(m[q]) is not bool:
                    raise ValueError
                row[k + q] = m[q]
            if m["bend_expected"] and (
                not m["crease"] or not m["contour"] or angle > 155
            ):
                row["flags"].append("Inspect elbow bend")
            if not m["small_read"]:
                row["flags"].append("Arm unclear at small sizes")
            if not m["depth"] and not 0.65 <= F / U <= 1.50:
                row["flags"].append("Inspect projected limb lengths")
            if m.get("raised_pump"):
                if not 0.50 <= F / H <= 1.0:
                    row["flags"].append("Forearm vs head")
                if not 0.18 <= width / H <= 0.39:
                    row["flags"].append("Sleeve vs head")
                if reach / H < 0.68:
                    row["flags"].append("Pump reach vs head")
            if m["depth"] and not m.get("overlap", "").strip():
                raise ValueError
        except (KeyError, ValueError, AttributeError, TypeError, ZeroDivisionError):
            row["holds"].append("Invalid arm marks or missing pose evidence")
    if any(h["side"] not in seen for h in d.get("hands", [])):
        row["holds"].append("Unaccounted hand side in arm check")


def check_contact(row, d):
    """Optional, hash-bound annotation of a tool touching a flat working surface."""
    if row["holds"] or not d.get("contact_required"):
        return
    mark = d.get("contact") or {}
    if mark.get("proof") != row["sha256"]:
        row["holds"].append("Mark tool contact on this proof")
        return
    try:

        def point(p):
            if len(p) != 2 or not all(0 <= v < 128 for v in p):
                raise ValueError
            return p

        tip = point(mark["tip"])
        stroke = point(mark["stroke"])
        corners = [point(p) for p in mark["surface"]]
        if len(corners) != 4 or not mark["observation"].strip():
            raise ValueError

        def distance(a, b, c):
            return (
                (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            ) / math.dist(a, b)

        sides = list(zip(corners, corners[1:] + corners[:1]))
        if any(
            distance(a, b, corners[(i + 2) % 4]) <= 0 for i, (a, b) in enumerate(sides)
        ):
            raise ValueError
        clearance = min(distance(a, b, tip) for a, b in sides)
        gap = math.dist(tip, stroke)
        row.update(
            contact_clearance_px=clearance,
            contact_gap_px=gap,
            contact_note=mark["observation"],
        )
        if mark["face_visible"] is not True or clearance <= 0:
            row["holds"].append("Incorrect working surface")
        elif clearance < 8:
            row["flags"].append("Contact within a 16 px sample of edge")
        if gap > 1:
            row["flags"].append("Tool separated from mark")
        if mark["small_read"] is not True:
            row["flags"].append("Recheck action at native sizes")
    except (KeyError, TypeError, ValueError, ZeroDivisionError, AttributeError):
        row["holds"].append("Incomplete or invalid contact annotation")
