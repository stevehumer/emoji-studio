"""Portable audit. All face targets and colors come from the selected character."""

import hashlib
import io
import math

import numpy as np
from PIL import Image

from .geometry import check_arms, check_contact, check_hands, components, lab


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


LABELS = {
    "crown": "Crown",
    "chin": "Chin",
    "eyeL": "Left eye",
    "eyeR": "Right eye",
    "nose": "Nose center",
    "lipL": "Left lip corner",
    "lipR": "Right lip corner",
    "cheekL": "Left cheek edge",
    "cheekR": "Right cheek edge",
    "hairline": "Central hairline",
    "jawL": "Left jaw",
    "jawR": "Right jaw",
    "neckL": "Left neck",
    "neckR": "Right neck",
    "button": "Open button",
    "vee": "Bottom of V",
    "closed": "Next button",
    "skin": "Cheek color",
    "hair": "Hair color",
    "fabric": "Clothing color",
}
LIMITS = {
    "head_px": 0.08,
    "eye_spacing": 0.10,
    "cheek_width": 0.10,
    "hair_height": 0.04,
    "eye_row_px": 6,
    "jaw_width": 0.13,
    "neck_width": 0.15,
    "opening": 0.02,
    "button_gap": 0.18,
    "lip_nose": 0.07,
    "lip_cheeks": 0.10,
    "skin": 6,
    "hair": 6,
    "fabric": 5,
}
# Absolute limits in proof pixels, fractions of head/eye spacing, or CIE76.
ABS = {"eye_row_px", "opening", "hair_height", "lip_nose", "lip_cheeks"}
COLORS = ("skin", "hair", "fabric")


def measure(blob, item):
    a = np.asarray(Image.open(io.BytesIO(blob)).convert("RGBA"))
    h, w = a.shape[:2]
    assert (w, h) == (128, 128)
    alpha = a[:, :, 3]
    row = {
        "sha256": digest(blob),
        "bytes": len(blob),
        "holds": [],
        "flags": [],
        "head_px": None,
        "opacity_pct": round(alpha.mean() / 2.55, 2),
    }
    if item["id"] != row["sha256"]:
        row["holds"].append("Changed pixels. Re-mark a new version")
    if len(blob) > 131072:
        row["holds"].append("PNG exceeds 128 KiB")
    if alpha.min() > 0 or alpha.max() < 16:
        row["holds"].append("Check transparency")
    y, x = np.where(alpha > 8)
    if len(y):
        row["padding_TRBL"] = [
            int(y.min()),
            int(127 - x.max()),
            int(127 - y.max()),
            int(x.min()),
        ]
        if min(row["padding_TRBL"]) == 0:
            row["holds"].append("Artwork touches the outer edge")
    if not row["holds"] and (
        alpha[0].any() or alpha[-1].any() or alpha[:, 0].any() or alpha[:, -1].any()
    ):
        row["flags"].append("Trace alpha at edge")
    if any(v <= 5 for v in components(alpha > 8)):
        row["flags"].append("Tiny detached detail")
    pts = {k: np.array(v, float) for k, v in item["marks"].items()}

    def has(*names):
        return all(k in pts for k in names)

    def length(k, j):
        return math.dist(pts[k], pts[j])

    H = length("crown", "chin") if has("crown", "chin") else None
    if H and H > 1:
        row["head_px"] = H
    elif H is not None:
        row["holds"].append("Check head axis")
    if has("eyeL", "eyeR"):
        E = length("eyeL", "eyeR")
        if E < 1 or pts["eyeR"][0] <= pts["eyeL"][0]:
            row["holds"].append("Check left and right eye order")
        else:
            axis = (pts["eyeR"] - pts["eyeL"]) / E
            row.update(
                eye_px=E,
                eye_row_px=float((pts["eyeR"][1] + pts["eyeL"][1]) / 2),
                roll_deg=math.degrees(math.atan2(axis[1], axis[0])),
            )
            if H:
                row["eye_spacing"] = E / H
            if has("lipL", "lipR"):
                mid = (pts["lipL"] + pts["lipR"]) / 2
                if has("nose"):
                    row["lip_nose"] = float((mid - pts["nose"]) @ axis / E)
                if has("cheekL", "cheekR"):
                    row["lip_cheeks"] = float(
                        (mid - (pts["cheekL"] + pts["cheekR"]) / 2) @ axis / E
                    )
    if H:
        for field, p, q in [
            ("hair_height", "crown", "hairline"),
            ("cheek_width", "cheekL", "cheekR"),
            ("jaw_width", "jawL", "jawR"),
            ("neck_width", "neckL", "neckR"),
            ("button_gap", "button", "closed"),
        ]:
            if has(p, q):
                row[field] = length(p, q) / H
        if has("button", "vee"):
            row["opening"] = float((pts["vee"][1] - pts["button"][1]) / H)
    for field in COLORS:
        if not has(field):
            continue
        x, y = pts[field].astype(int)
        patch = a[max(0, y - 2) : y + 3, max(0, x - 2) : x + 3]
        rgb = patch[patch[:, :, 3] > 230, :3]
        if len(rgb) >= 9:
            row[field] = "#{:02x}{:02x}{:02x}".format(
                *tuple(np.median(rgb, axis=0).astype(int))
            )
        else:
            row["flags"].append("Insufficient opaque " + field)
    return row


def compare(item, row, ref, limits):
    if not ref:
        return
    for key, limit in limits.items():
        a, b = row.get(key), ref.get(key)
        if a is None or b is None:
            continue
        if key in COLORS:
            delta = float(np.linalg.norm(lab(a) - lab(b)))
        elif item["pose"] != "front":
            continue
        elif key in ABS:
            delta = a - b
        elif b:
            delta = a / b - 1
        else:
            continue
        row[key + "_delta"] = delta
        if abs(delta) > limit:
            row["flags"].append(key.replace("_", " "))


def check(items, anchor, limits):
    # Peer hand references use the reaction name of the approved version.
    for key, entry in items.items():
        row, item = entry["row"], entry["d"]
        try:
            check_hands(key, items)
            check_arms(row, item)
            check_contact(row, item)
        except (
            KeyError,
            ValueError,
            TypeError,
            IndexError,
            AttributeError,
            ZeroDivisionError,
        ) as err:
            row["holds"].append("Check anatomy record. " + str(err))
        if key != anchor:
            compare(item, row, items.get(anchor, {}).get("row"), limits)
        for k, v in list(row.items()):
            if isinstance(v, float):
                row[k] = round(v, 4)
