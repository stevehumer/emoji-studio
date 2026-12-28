"""Render a saved snapshot without portraits, project paths or history."""

import base64
import csv
import io
import json
from pathlib import Path

from .pairs import closest
from .review import digest

ROOT = Path(__file__).parent


def png(data):
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def snapshot(p, rows, file, *, sources=False, live=False):
    groups, peers = [], {}
    reference = p["anchor"] or p.get("study_reference")
    for n in p["roster"]:
        group = {"name": n, "options": [], "reason": ""}
        groups.append(group)
        rec = p.get("recommendations", {}).get(n, {})
        for k, item in p["items"].items():
            if item["name"] != n:
                continue
            row = rows[k]
            data = file(p, k, "proof").read_bytes()
            pick = (
                rec.get("key") == k
                and row["review_status"] == "keep"
                and not row["holds"]
            )
            if pick:
                group["reason"] = rec["reason"]
            option = {
                "id": k,
                "version": item["version"],
                "approved": p["selections"].get(n) == k,
                "anchor": k == reference,
                "pick": pick,
                "image": png(data),
                "pose": item["pose"],
                "box": item.get("review", {}).get("box"),
                "marks": item["marks"],
                "notes": item["notes"],
                "exception": item.get("review", {}).get("exception", ""),
                "row": row,
            }
            if live:
                option["source"] = "source/" + k
            elif sources:
                option["source"] = png(file(p, k, "source").read_bytes())
            group["options"].append(option)
        options = group["options"]
        if options:
            primary = next((v for v in options if v["approved"]), None) or next(
                (v for v in options if v["pick"]), options[-1]
            )
            group["primary"] = primary["id"]
            peers[n] = file(p, primary["id"], "proof").read_bytes()
    pairs = []
    for pair in csv.DictReader(io.StringIO(closest(peers))):
        if (
            sum(
                t["theme"] == pair["theme"] and t["size"] == pair["size"] for t in pairs
            )
            < 3
        ):
            pairs.append(pair)
    key = digest(
        json.dumps(
            [[g["name"], [o["id"] for o in g["options"]]] for g in groups]
        ).encode()
    )
    return {
        "name": p["name"],
        "revision": p["revision"],
        "groups": groups,
        "pairs": pairs,
        "key": key,
        "approved": bool(p["anchor"]),
    }


def render(p, rows, file, **options):
    payload = json.dumps(snapshot(p, rows, file, **options), allow_nan=False).replace(
        "<", r"\u003c"
    )
    page = (ROOT / "dashboard.html").read_text(encoding="utf-8")
    if not options.get("live"):
        code = (ROOT / "dashboard.js").read_text(encoding="utf-8")
        page = page.replace(
            '<script src="/dashboard.js"></script>', f"<script>{code}</script>"
        )
    return page.replace("STUDY_DATA", payload).encode()
