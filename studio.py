#!/usr/bin/env python3
"""Emoji Studio. An offline, one-person-per-pack review workspace."""

import argparse
import base64
import copy
import csv
import io
import json
import os
import re
import secrets
import sys
import tempfile
import time
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

from engine import continuity as c
from engine import gift, identity
from engine.pairs import closest
from engine.review import LABELS, LIMITS, check, digest, measure

ROOT = Path(__file__).resolve().parent
HOME = (
    Path(
        os.environ.get("EMOJI_STUDIO_HOME", Path.home() / ".emoji-studio" / "projects")
    )
    .expanduser()
    .resolve()
)
PRESETS = json.loads((ROOT / "presets.json").read_text(encoding="utf-8"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def slug(value):
    require(
        isinstance(value, str)
        and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", value)
        and len(value) <= 48,
        "Use lowercase letters, numbers and single hyphens. Maximum 48 characters.",
    )
    return value


def folder(name):
    path = HOME / slug(name)
    require(not path.is_symlink(), "Use a regular local project directory.")
    return path


def roster(values):
    vals = [slug(v) for v in values]
    require(
        vals and len(vals) == len(set(vals)) and len(vals) <= 100,
        "Choose 1–100 unique reactions.",
    )
    return vals


def save(p, event):
    f = folder(p["name"]) / "project.json"
    if f.exists():
        require(
            json.loads(f.read_text(encoding="utf-8"))["revision"] == p["revision"],
            "Project changed. Reload before saving.",
        )
    p["revision"] += 1
    p["history"].append([time.strftime("%Y-%m-%d %H:%M:%S"), event])
    tmp = f.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(p, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8"
    )
    tmp.replace(f)


def read(name):
    p = json.loads((folder(name) / "project.json").read_text(encoding="utf-8"))
    require(p["name"] == name, "Project key mismatch")
    return p


def inspect_image(data, photo=False):
    require(len(data) <= 25 * 1024 * 1024, "Image exceeds 25 MB.")
    with Image.open(io.BytesIO(data)) as im:
        require(
            im.width * im.height <= 40000000 and getattr(im, "n_frames", 1) == 1,
            "Choose a single image under 40 megapixels.",
        )
        require(
            im.format in (["JPEG", "PNG", "WEBP"] if photo else ["PNG"]),
            "Use JPEG, PNG or WebP for a photo and PNG for artwork.",
        )
        if not photo:
            require(
                im.width == im.height and im.width >= 128,
                "Use a square PNG of at least 128 px.",
            )
            require(im.mode == "RGBA", "Use an RGBA PNG with a transparent background.")
            lo, hi = im.getchannel("A").getextrema()
            require(
                lo == 0 and hi >= 16,
                "Artwork needs both transparent and visible pixels.",
            )
        im.load()
        return im.width, im.format.lower()


def create(name, names, brief, photo):
    _w, fmt = inspect_image(photo, True)
    path = folder(name)
    require(not path.exists(), "That project exists. Open it from the project menu.")
    p = {
        "name": name,
        "roster": roster(names),
        "brief": brief,
        "photo": "reference." + fmt,
        "photo_sha": digest(photo),
        "anchor": None,
        "selections": {},
        "items": {},
        "revision": 0,
        "history": [],
        "limits": LIMITS,
        "releases": [],
    }
    (path / "art").mkdir(parents=True)
    (path / p["photo"]).write_bytes(photo)
    save(p, "Created workspace")
    return p


def file(p, key, kind):
    require(
        re.fullmatch("[0-9a-f]{64}", key)
        and key in p["items"]
        and kind in ["proof", "source"],
        "Unknown artwork",
    )
    return folder(p["name"]) / "art" / (key + "-" + kind + ".png")


def add(p, n, src, proof):
    require(n in p["roster"], "Unknown reaction")
    side, _ = inspect_image(src)
    require(inspect_image(proof)[0] == 128, "Use a 128 px proof.")
    key = digest(proof)
    require(key not in p["items"], "This exact proof is already in the project.")
    count = sum(i["name"] == n for i in p["items"].values())
    p["items"][key] = {
        "id": key,
        "name": n,
        "version": count + 1,
        "source_sha": digest(src),
        "size": side,
        "pose": "front",
        "marks": {},
        "notes": "",
        "limbs": "unknown",
        "anatomy": {},
    }
    for kind, data in [("source", src), ("proof", proof)]:
        file(p, key, kind).write_bytes(data)
    save(p, "Added " + n + " v" + str(count + 1) + " " + key)
    return key


def set_plan(p, n, plan, persist=True):
    slug(n)
    for a in ("meaning", "cue", "peer"):
        require(
            isinstance(plan.get(a), str), "Provide meaning, cue and an optional peer."
        )
    require(
        type(plan["level"]) is int and 0 <= plan["level"] <= 3,
        "Use a level from 0 to 3.",
    )
    require(
        not plan["peer"] or plan["peer"] in p["selections"] and plan["peer"] != n,
        "Use another approved reaction as a peer.",
    )
    angle = plan.get("angle", c.plan(p, n).get("angle", "unknown"))
    require(angle in identity.ANGLES[:-1], "Choose one target view.")
    if n not in p["roster"]:
        p["roster"] = roster(p["roster"] + [n])
    p.setdefault("plans", {})[n] = {
        a: plan[a] for a in ("meaning", "cue", "level", "peer")
    }
    if angle != "unknown":
        p["plans"][n]["angle"] = angle
    if persist:
        save(p, "Planned " + n + " · " + plan["meaning"] + " · " + plan["cue"])


def set_view(p, index, angle, kind):
    identity.validate(angle, kind)
    require(type(index) is int and 0 <= index < len(identity.views(p)), "Unknown view.")
    view = p["photos"][index - 1] if index else p.setdefault("primary_view", {})
    view.update(angle=angle, kind=kind)
    save(p, f"Tagged reference {index} · {kind} · {angle}")


def add_photo(p, b, role, angle="unknown", kind="photo"):
    identity.validate(angle, kind)
    _, fmt = inspect_image(b, True)
    require(role.strip(), "Describe the view and which person to use.")
    root = folder(p["name"])
    require(
        all(
            digest((root / name).read_bytes()) != digest(b)
            for name in [p["photo"]] + [r["file"] for r in p.get("photos", [])]
        ),
        "This photo is already registered.",
    )
    name = "view-" + digest(b) + "." + fmt
    (root / name).write_bytes(b)
    p.setdefault("photos", []).append(
        {"file": name, "role": role, "sha": digest(b), "angle": angle, "kind": kind}
    )
    save(p, "Additional reference · " + role)


def set_alternate(p, k, label):
    require(
        k != p["anchor"] and p["anchor"] and label.strip(),
        "Choose a distinct approved expression and describe its role.",
    )
    i = p["items"][k]
    row = audit(p)[k]
    require(
        not row["holds"]
        and all(
            x in i["marks"] for x in ["eyeL", "eyeR", "nose", "lipL", "lipR", "chin"]
        ),
        "Review this face first.",
    )
    require(
        k in p["selections"].values() or i.get("review", {}).get("decision") == "keep",
        "Check the alternate and its likeness first.",
    )
    p["secondary_reference"] = {
        "id": k,
        "source": "art/" + k + "-source.png",
        "proof": "art/" + k + "-proof.png",
        "source_sha": i["source_sha"],
        "label": label,
    }
    save(p, "User chose alternate expression " + k + " · " + label)


def add_frame(p, k, b):
    require(
        k in p["items"] and inspect_image(b)[0] == 512,
        "Choose a proof and a matching 512 px render.",
    )
    root = folder(p["name"]) / "frames"
    root.mkdir(exist_ok=True)
    f = root / (k + ".png")
    require(
        not f.exists() or digest(f.read_bytes()) == digest(b),
        "This proof already has a different saved frame.",
    )
    f.write_bytes(b)
    p.setdefault("framed", {})[k] = digest(b)
    save(p, "Attached 512 px preview " + k)


def alternate(p):
    s = p.get("secondary_reference")
    if not s:
        return None
    if s["id"] in p["items"]:
        return p["items"][s["id"]]
    if s.get("markers"):
        root = folder(p["name"])
        location = (root / s["markers"]).resolve()
        require(root.resolve() in location.parents, "Check alternate reference")
        return next(
            (
                i
                for i in json.loads(location.read_text(encoding="utf-8")).values()
                if i["id"] == s["id"]
            ),
            None,
        )


def audit(p):
    reference = p["anchor"] or p.get("study_reference")
    results = {}
    items = {}
    for k, i in p["items"].items():
        b = file(p, k, "proof").read_bytes()
        require(k == i["id"] and re.fullmatch("[0-9a-f]{64}", k), "Check proof id")
        row = measure(b, i)
        if digest(file(p, k, "source").read_bytes()) != i["source_sha"]:
            row["holds"].append("Source changed")
        d = dict(i)
        for field in ("hands", "arms", "contact", "contact_required", "hand_exclusion"):
            if field in i["anatomy"]:
                d[field] = i["anatomy"][field]
        d["arm_required"] = i["limbs"] in ("arms", "hands")
        d["hand_required"] = i["limbs"] == "hands"
        if i["limbs"] == "unknown":
            row["holds"].append("Declare visible hands and arms")
        if i["limbs"] == "none" and (d.get("arms") or d.get("hands")):
            row["holds"].append("Review limb selection")
        if i["limbs"] == "arms" and d.get("hands"):
            row["holds"].append("Review visible hands")
        if not all(
            a in i["marks"]
            for a in (
                "eyeL",
                "eyeR",
                "crown",
                "chin",
                "nose",
                "lipL",
                "lipR",
                "cheekL",
                "cheekR",
            )
        ):
            row["flags"].append("Partial face marks")
        if i["pose"] != "front":
            row["flags"].append("Pose review")
        results[k] = row
        items[k] = {"row": row, "d": d}

    # Look up approved geometry by reaction slug for peer checks without rechecking aliases.
    class Peers(dict):
        def get(self, k, default=None):
            return super().get(p["selections"].get(k, k), default)

    check(Peers(items), reference, p["limits"])
    alt = alternate(p)
    second = {}
    if alt:
        c.compare_pose(second, alt, None)
    for k, row in results.items():
        c.compare_pose(row, p["items"][k], None)
    for k, row in results.items():
        if reference and k != reference:
            c.compare_pose(row, p["items"][k], results[reference])
        if second:
            for metric in ("eye_face", "mouth_face", "lower_face", "jaw_face"):
                if metric in row and second.get(metric):
                    row[metric + "_vs_alternate"] = round(
                        row[metric] / second[metric] - 1, 4
                    )
        c.review(p, k, row)
    return results


def edit(p, key, form):
    i = p["items"][key]
    marks = form["marks"]
    require(
        all(
            k in LABELS
            and len(v) == 2
            and all(isinstance(x, (int, float)) and 0 <= x < 128 for x in v)
            for k, v in marks.items()
        ),
        "Check marker coordinates.",
    )
    require(
        form["pose"] in ("front", "turn", "covered", "action", "expression"),
        "Invalid pose",
    )
    require(
        form["limbs"] in ("none", "arms", "hands", "unknown"),
        "Choose the visible limb setting.",
    )
    a = form["anatomy"]
    require(
        isinstance(a, dict)
        and set(a)
        <= {"hands", "arms", "hand_exclusion", "contact", "contact_required"},
        "Check anatomy JSON keys.",
    )
    if a.get("contact"):
        a["contact_required"] = True
    for entry in a.get("hands", []):
        require(entry.get("side") in ("left", "right"), "Specify anatomical hand side")
        if entry.get("peer"):
            require(
                entry["peer"] in p["selections"]
                and p["selections"][entry["peer"]] != key,
                "Choose an approved hand peer from another reaction",
            )
            entry.setdefault("peer_sha", p["selections"][entry["peer"]])
    for arm in a.get("arms", []):
        require(
            type(arm.get("bend_expected")) is bool, "Record bend_expected for each arm"
        )

    for entry in (
        a.get("hands", [])
        + a.get("arms", [])
        + ([a["contact"]] if a.get("contact") else [])
    ):
        require(
            isinstance(entry, dict) and entry.get("proof", key) == key,
            "Landmarks from another proof need a new check.",
        )
        entry["proof"] = key
    if "hand_exclusion" in a:
        require(
            isinstance(a["hand_exclusion"], str) and a["hand_exclusion"].strip(),
            "Explain the hidden hand.",
        )
    updates = {
        field: form[field] for field in ["marks", "pose", "limbs", "notes", "anatomy"]
    }
    if i.get("review") and "review" not in form:
        raise ValueError("Submit a fresh review with any changed landmarks.")
    if "review" in form:
        check = form["review"]
        c.validate_review(check)
        updates["review"] = {**check, **c.binding(p, key)}
    if (
        key in p.get("prior_winners", [])
        and not any(
            i.get(a) != updates[a]
            for a in ("marks", "pose", "limbs", "notes", "anatomy")
        )
        and not any(
            form.get("review", {}).get(q)
            for q in ("decision", "read", "identity", "exception")
        )
    ):
        return
    if all(i.get(x) == v for x, v in updates.items()):
        return
    if key in p.get("prior_winners", []):
        p["prior_winners"].remove(key)
    recs = p.get("recommendations", {})
    if recs.get(i["name"], {}).get("key") == key:
        del recs[i["name"]]
    i.update(updates)
    if key == p["anchor"]:
        p["anchor"] = None
        p["selections"] = {}
    elif p["selections"].get(i["name"]) == key:
        del p["selections"][i["name"]]
    audit(p)
    save(p, "Re-marked " + i["name"] + " " + key)


def recommend(p, key, why):
    require(
        key in p["items"] and why.strip(), "Choose a proof and explain the tradeoff."
    )
    row = audit(p)[key]
    c.ready(p, key, row)
    require(not row["holds"], "Resolve holds before recommending this proof.")
    name = p["items"][key]["name"]
    p.setdefault("recommendations", {})[name] = {"key": key, "reason": why.strip()}
    save(p, "Recommended " + name + " " + key)


def approve(p, key, anchor):
    live = p
    i = p["items"][key]
    n = i["name"]
    if anchor:
        require(
            i["pose"] == "front"
            and all(
                x in i["marks"]
                for x in (
                    "crown",
                    "chin",
                    "eyeL",
                    "eyeR",
                    "nose",
                    "lipL",
                    "lipR",
                    "cheekL",
                    "cheekR",
                )
            ),
            "Choose a clear front view and set the first nine face marks for the anchor.",
        )
        if p["anchor"] != key:
            p = copy.deepcopy(p)
            p["selections"] = {}
            p["anchor"] = key
    require(p["anchor"], "Approve the first front-facing portrait as anchor first.")
    require(
        n != p["items"][p["anchor"]]["name"] or key == p["anchor"],
        "Replace the baseline using Set anchor.",
    )
    row = audit(p)[key]
    if anchor and i.get("review") and i["review"].get("anchor") != key:
        require(
            i["review"]["anchor"] == (live["anchor"] or live.get("study_reference")),
            "Recheck the previous anchor first.",
        )
        # Replacing the anchor only renews the anchor part of the review.
        # A changed plan or new evidence still needs a fresh decision.
        i = p["items"][key]
        i["review"]["anchor"] = key
        row = audit(p)[key]
    c.ready(p, key, row)
    require(not row["holds"], "Resolve the holds first.")
    require(
        not row["flags"]
        or i["notes"].strip()
        or i.get("review", {}).get("identity", "").strip(),
        "Record why the flagged items are acceptable before approval.",
    )
    p["selections"][n] = key
    save(
        p,
        ("Anchor and approval " if anchor else "Approval ")
        + n
        + " "
        + key
        + " "
        + i["notes"],
    )
    if live is not p:
        live.update(p)


def report(p, rows):
    buf = io.StringIO()
    entries = [
        dict(
            reaction=i["name"],
            version=i["version"],
            selected=p["selections"].get(i["name"]) == k,
            anchor=k == p["anchor"],
            pose=i["pose"],
            notes=i["notes"],
            **rows[k],
        )
        for k, i in p["items"].items()
    ]
    w = csv.DictWriter(
        buf, fieldnames=list(dict.fromkeys(k for row in entries for k in row))
    )
    w.writeheader()
    for row in entries:
        for field, value in row.items():
            if isinstance(value, str) and value.lstrip().startswith(
                ("=", "+", "-", "@")
            ):
                row[field] = "'" + value
        w.writerow(row)
    return buf.getvalue()


def doctor(p):
    root = folder(p["name"])
    problems = []

    def verify(f, expected):
        path = (root / f).resolve()
        if (
            root.resolve() not in path.parents
            or not path.is_file()
            or (expected and digest(path.read_bytes()) != expected)
        ):
            problems.append("Check " + str(f))

    verify(p["photo"], p.get("photo_sha"))
    for x in p.get("photos", []):
        verify(x["file"], x["sha"])
    if alt := p.get("secondary_reference"):
        verify(alt["proof"], alt["id"])
        verify(alt["source"], alt["source_sha"])
    for k, h in p.get("framed", {}).items():
        verify("frames/" + k + ".png", h)
    rows = audit(p)
    chosen = p["selections"]
    for n, k in chosen.items():
        if p["items"][k]["name"] != n:
            problems.append(n + " roster mismatch")
        if rows[k]["holds"]:
            problems.append(n + " " + str(rows[k]["holds"]))
        try:
            c.ready(p, k, rows[k])
        except ValueError as e:
            problems.append(n + " " + str(e))
    if not p["anchor"] or p["anchor"] not in chosen.values():
        problems.append("No approved anchor")
    for n in p["roster"]:
        if n not in chosen:
            problems.append(n + " still open")
    if p["releases"]:
        version = p["releases"][-1]
        require(re.fullmatch(r"v[0-9]+", version), "Invalid version")
        rel = root / "releases" / version
        rec = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
        for typ, col in [("Slack", "proof"), ("Originals", "source")]:
            with zipfile.ZipFile(rel / (p["name"] + "-" + typ + ".zip")) as pack:
                if sorted(pack.namelist()) != sorted(rec) or any(
                    digest(pack.read(f)) != r[col] for f, r in rec.items()
                ):
                    problems.append("Check " + typ + " release archive")
        checksum = rel / "Packages" / "SHA256SUMS.txt"
        if checksum.exists():
            for line in checksum.read_text(encoding="utf-8").splitlines():
                h, fn = line.split(None, 1)
                verify(checksum.parent / fn, h)
    print(
        p["name"],
        len(chosen),
        "selected,",
        len(rows),
        "versions,",
        sum(bool(rows[k]["flags"]) for k in chosen.values()),
        "selected with inspection flags,",
        len(problems),
        "issues",
    )
    return problems


def export(p):
    require(
        read(p["name"])["revision"] == p["revision"],
        "Reload the current project before export.",
    )
    require(
        p["anchor"] and set(p["roster"]) == set(p["selections"]),
        "Approve one winner for every reaction.",
    )
    rows = audit(p)
    path = folder(p["name"])
    require(p["anchor"] in p["selections"].values(), "Recheck reference approval")
    pack = {}
    masters = {}
    manifest = {}
    for n in p["roster"]:
        k = p["selections"][n]
        i = p["items"][k]
        f = slug(p["name"]) + "-" + slug(n) + ".png"
        require(
            i["id"] == k
            and i["name"] == n
            and not rows[k]["holds"]
            and (
                not rows[k]["flags"]
                or i["notes"].strip()
                or i.get("review", {}).get("identity", "").strip()
            ),
            "Recheck " + n,
        )
        c.ready(p, k, rows[k])
        pack[f] = file(p, k, "proof").read_bytes()
        masters[f] = file(p, k, "source").read_bytes()
        require(
            digest(pack[f]) == k and digest(masters[f]) == i["source_sha"],
            "Digest mismatch",
        )
        manifest[f] = {"proof": k, "source": i["source_sha"]}
    dest = path / "releases" / ("v" + str(p["revision"] + 1))
    require(not dest.exists(), "That release already exists.")
    dest.parent.mkdir(exist_ok=True)
    final = dest
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        dest = Path(tmp) / "release"
        dest.mkdir()
        write_release(p, path, dest, pack, masters, manifest, rows)
        gift.build(p, dest, pack, masters, path)
        dest.rename(final)
    p["releases"].append(final.name)
    save(p, "Packaged " + final.name)
    return final


def write_release(p, path, dest, pack, masters, manifest, rows):
    for name, files in [("Slack", pack), ("Originals", masters)]:
        target = dest / (p["name"] + "-" + name + ".zip")
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f, b in files.items():
                z.writestr(f, b)
        with zipfile.ZipFile(target) as z:
            require(
                z.testzip() is None
                and sorted(z.namelist()) == sorted(files)
                and all(z.read(f) == b for f, b in files.items()),
                "Archive verification failed",
            )
    (dest / "private-pairs.csv").write_text(closest(pack))
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2))
    (dest / "private-audit.csv").write_text(report(p, rows), encoding="utf-8")
    (dest / "private-record.json").write_text(json.dumps(p, indent=2))


def serve(open_browser):
    token = secrets.token_hex(24)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, blob, mime="application/json", code=200):
            if not isinstance(blob, bytes):
                blob = json.dumps(blob, allow_nan=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(blob)))
            self.end_headers()
            self.wfile.write(blob)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.reply({}, code=403)
            try:
                route = urlparse(self.path).path
                if route == "/":
                    return self.reply(
                        (ROOT / "index.html")
                        .read_text(encoding="utf-8")
                        .replace("TOKEN", token)
                        .encode(),
                        "text/html; charset=utf-8",
                    )
                if route == "/dashboard.js":
                    return self.reply(
                        (ROOT / "engine" / "dashboard.js").read_bytes(),
                        "text/javascript",
                    )
                if route == "/ui.js":
                    return self.reply((ROOT / "ui.js").read_bytes(), "text/javascript")
                parts = route.split("/")
                require(parts[1] == token, "Private file")
                p = read(parts[2])
                path = folder(p["name"])
                kind = parts[3]
                if kind == "handoff":
                    n = parts[4]
                    require(n in p["roster"], "Unknown reaction")
                    return self.reply(
                        c.handoff(p, path, n).encode(), "text/plain; charset=utf-8"
                    )
                if kind in ("alternate", "photo"):
                    rel = (
                        p["secondary_reference"]["proof"]
                        if kind == "alternate"
                        else p["photos"][int(parts[4])]["file"]
                    )
                    f = (path / rel).resolve()
                    require(
                        path.resolve() in f.parents
                        and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"),
                        "Invalid image",
                    )
                    return self.reply(f.read_bytes(), "image/" + f.suffix[1:])
                if kind in ("Share", "Complete"):
                    ver = parts[4]
                    require(
                        ver in p["releases"] and re.fullmatch("v[0-9]+", ver),
                        "Unknown release",
                    )
                    target = list(
                        (path / "releases" / ver / "Packages").glob(
                            "*-" + kind + ".zip"
                        )
                    )
                    require(len(target) == 1, "Package unavailable")
                    return self.reply(target[0].read_bytes(), "application/zip")
                if kind == "reference":
                    f = path / p["photo"]
                    require(
                        f.name in ("reference.jpeg", "reference.png", "reference.webp")
                        and f.parent == path,
                        "Invalid reference",
                    )
                    return self.reply(f.read_bytes(), "image/" + f.suffix[1:])
                if kind == "pairs.csv":
                    return self.reply(
                        closest(
                            {
                                n: file(p, k, "proof").read_bytes()
                                for n, k in p["selections"].items()
                            }
                        ).encode(),
                        "text/csv",
                    )
                if kind == "dashboard":
                    from engine.dashboard import render

                    return self.reply(
                        render(p, audit(p), file, live=True), "text/html; charset=utf-8"
                    )
                if kind == "report.csv":
                    return self.reply(report(p, audit(p)).encode(), "text/csv")
                if kind in ["Slack", "Originals"]:
                    ver = parts[4]
                    require(
                        ver in p["releases"] and re.fullmatch("v[0-9]+", ver),
                        "Unknown release",
                    )
                    return self.reply(
                        (
                            path / "releases" / ver / (p["name"] + "-" + kind + ".zip")
                        ).read_bytes(),
                        "application/zip",
                    )
                return self.reply(file(p, parts[4], kind).read_bytes(), "image/png")
            except (OSError, ValueError, LookupError, TypeError):
                self.reply({}, code=404)

        def do_POST(self):
            if (
                self.headers.get("Host") != host
                or self.headers.get("X-Studio") != token
                or self.path != "/api"
            ):
                return self.reply({}, code=403)
            try:
                length = int(self.headers["Content-Length"])
                require(0 < length < 38000000, "Request too large")
                v = json.loads(self.rfile.read(length))
                op = v["op"]
                n = v.get("name")
                if op == "list":
                    return self.reply(
                        {
                            "names": sorted(
                                f.name
                                for f in HOME.iterdir()
                                if (f / "project.json").is_file() and not f.is_symlink()
                            ),
                            "presets": PRESETS,
                            "labels": LABELS,
                        }
                    )
                key = v.get("key")

                def blob(field):
                    return base64.b64decode(v[field].split(",", 1)[1], validate=True)

                if op == "demo":
                    from engine.demo import load

                    p = load(sys.modules[__name__], n)
                    key = None
                elif op == "new":
                    p = create(n, v["roster"], v["brief"], blob("photo"))
                else:
                    p = read(n)
                    if op != "open":
                        require(
                            v["revision"] == p["revision"],
                            "Project changed. Reload before saving.",
                        )
                    if op == "photo":
                        add_photo(
                            p,
                            blob("photo"),
                            v["role"],
                            v.get("angle", "unknown"),
                            v.get("kind", "photo"),
                        )
                    if op == "view":
                        set_view(p, v["index"], v["angle"], v["kind"])
                    if op == "trait":
                        save(p, identity.note(p, v["trait"], v["status"], v["detail"]))
                    if op == "alternate":
                        set_alternate(p, key, v["label"])
                    if op == "intent":
                        set_plan(p, v["reaction"], v["plan"])
                    if op == "add":
                        frame = blob("frame") if v.get("frame") else None
                        if frame:
                            require(
                                inspect_image(frame)[0] == 512,
                                "Check the optional frame. Use 512 px.",
                            )
                        key = add(p, v["reaction"], blob("source"), blob("proof"))
                        if frame:
                            add_frame(p, key, frame)
                    if op == "edit":
                        if "plan" in v:
                            require(
                                p["items"][key]["name"] == v["reaction"],
                                "Mismatched reaction",
                            )
                            set_plan(p, v["reaction"], v["plan"], persist=False)
                        edit(p, key, v["form"])
                    if op == "approve":
                        approve(p, key, v["anchor"])
                    if op == "plan":
                        names = roster(v["roster"])
                        require(
                            set(p["selections"]) <= set(names),
                            "Unselect winners before retiring their reaction.",
                        )
                        p.update(brief=v["brief"], roster=names)
                        save(p, "Updated plan")
                    if op == "unselect":
                        require(key != p["anchor"], "Replace your anchor first.")
                        del p["selections"][p["items"][key]["name"]]
                        save(p, "Unselected " + key)
                    if op == "export":
                        export(p)
                active = p["releases"][-1] if p["releases"] else ""
                packages = bool(
                    active
                    and list(
                        (folder(n) / "releases" / active / "Packages").glob(
                            "*-Share.zip"
                        )
                    )
                )
                ref = alternate(p)
                self.reply(
                    {
                        "p": p,
                        "rows": audit(p),
                        "key": key,
                        "packages": packages,
                        "alternate": ref["marks"] if ref else None,
                    }
                )
            except (
                ValueError,
                LookupError,
                TypeError,
                OSError,
                zipfile.BadZipFile,
                Image.DecompressionBombError,
            ) as ex:
                self.reply(
                    {"error": str(ex) or "Check the project or image."}, code=400
                )

    class LocalServer(HTTPServer):
        request_queue_size = 64

    server = LocalServer(("127.0.0.1", 0), Handler)
    host = "127.0.0.1:" + str(server.server_port)
    print("Emoji Studio   http://" + host + "   •   Control-C to stop", flush=True)
    if open_browser:
        webbrowser.open("http://" + host)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="op", required=True)
    commands.add_parser("serve").add_argument("--no-open", action="store_true")
    make = commands.add_parser("new")
    make.add_argument("name")
    make.add_argument("photo", type=Path)
    make.add_argument("--reactions", nargs="+", default=next(iter(PRESETS.values())))
    make.add_argument("--brief", default="")
    commands.add_parser("list")
    demo = commands.add_parser("demo", help="Load Pip in a fresh project")
    demo.add_argument("name", nargs="?", default="pip-study")
    dash = commands.add_parser(
        "dashboard", help="Write a private offline review and ballot"
    )
    dash.add_argument("name")
    dash.add_argument("--out", type=Path, required=True)
    dash.add_argument(
        "--sources",
        action="store_true",
        help="Also embed original PNGs. Review metadata before sharing.",
    )
    suggest = commands.add_parser(
        "recommend", help="Add a reviewer pick without approving"
    )
    suggest.add_argument("name")
    suggest.add_argument("key")
    suggest.add_argument("--why", required=True)
    vote = commands.add_parser("ballot")
    vote.add_argument("name")
    vote.add_argument("reaction")
    vote.add_argument("versions", type=int, nargs="+")
    vote.add_argument("--pick", type=int, required=True)
    vote.add_argument("--why", required=True)
    vote.add_argument("--out", type=Path, required=True)
    for op in ["resume", "plan", "photo", "alternate", "frame", "trait", "view"]:
        a = commands.add_parser(op)
        a.add_argument("name")
        if op == "resume":
            a.add_argument("reaction", nargs="?")
        if op == "plan":
            a.add_argument("reaction")
            a.add_argument("--meaning", required=True)
            a.add_argument("--cue", required=True)
            a.add_argument("--level", type=int, default=0)
            a.add_argument("--peer", default="")
            a.add_argument(
                "--angle", choices=identity.ANGLES[:-1], default=argparse.SUPPRESS
            )
        if op == "trait":
            a.add_argument("feature")
            a.add_argument("status", choices=identity.STATES)
            a.add_argument("detail")
        if op == "view":
            a.add_argument(
                "index", type=int, help="0 for primary, 1 for first additional view"
            )
        if op in ("view", "photo"):
            a.add_argument(
                "--angle",
                choices=identity.ANGLES,
                required=op == "view",
                default="unknown",
            )
            a.add_argument(
                "--kind", choices=identity.KINDS, required=op == "view", default="photo"
            )
        if op == "photo":
            a.add_argument("image", type=Path)
            a.add_argument("role")
        if op == "alternate":
            a.add_argument("key")
            a.add_argument("label")
        if op == "frame":
            a.add_argument("key")
            a.add_argument("image", type=Path)
    for op in ["doctor", "audit", "export", "add", "mark", "approve"]:
        a = commands.add_parser(op)
        a.add_argument("name")
        if op == "add":
            a.add_argument("reaction")
            a.add_argument("source", type=Path)
            a.add_argument("proof", type=Path)
        if op in ("mark", "approve"):
            a.add_argument("key")
        if op == "mark":
            a.add_argument("record", type=Path)
        if op == "approve":
            a.add_argument("--anchor", action="store_true")
    v = cli.parse_args()
    if v.op == "serve":
        serve(not v.no_open)
    elif v.op == "list":
        for f in sorted(HOME.glob("*/project.json")):
            if f.parent.is_symlink():
                continue
            p = read(f.parent.name)
            print(
                p["name"],
                len(p["selections"]),
                "of",
                len(p["roster"]),
                "approved",
                p["releases"][-1] if p["releases"] else "",
            )
    elif v.op == "demo":
        from engine.demo import load

        load(sys.modules[__name__], v.name)
        print("Pip study ready. Open", v.name, "in Studio or use dashboard.")
    elif v.op == "new":
        create(v.name, v.reactions, v.brief, v.photo.read_bytes())
    else:
        p = read(v.name)
        if v.op == "recommend":
            recommend(p, v.key, v.why)
        if v.op == "dashboard":
            from engine.dashboard import render

            page = render(p, audit(p), file, sources=v.sources)
            with v.out.open("xb") as output:
                output.write(page)
        if v.op == "ballot":
            from engine.ballot import ballot

            ballot(p, v, file)
        if v.op == "resume":
            print(
                c.handoff(p, folder(v.name), slug(v.reaction) if v.reaction else None)
            )
        if v.op == "plan":
            set_plan(p, v.reaction, vars(v))
        if v.op == "photo":
            add_photo(p, v.image.read_bytes(), v.role, v.angle, v.kind)
        if v.op == "view":
            set_view(p, v.index, v.angle, v.kind)
        if v.op == "trait":
            save(p, identity.note(p, v.feature, v.status, v.detail))
        if v.op == "frame":
            add_frame(p, v.key, v.image.read_bytes())
        if v.op == "alternate":
            set_alternate(p, v.key, v.label)
        if v.op == "doctor":
            issues = doctor(p)
            if issues:
                raise SystemExit("\n".join(issues))
        if v.op == "audit":
            print(report(p, audit(p)))
        if v.op == "add":
            print(add(p, v.reaction, v.source.read_bytes(), v.proof.read_bytes()))
        if v.op == "mark":
            edit(p, v.key, json.loads(v.record.read_text(encoding="utf-8")))
        if v.op == "approve":
            approve(p, v.key, v.anchor)
        if v.op == "export":
            print(export(p))
