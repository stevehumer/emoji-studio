"""Build the offline download from an explicit list of public files."""

import base64
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ("happy", "coffee", "laugh", "thanks")


def build(output):
    quick = ROOT / "quick-pack"
    page = (quick / "index.html").read_text(encoding="utf-8")
    root = ROOT / "examples" / "pip"
    art = {}
    for name, record in json.loads(
        (root / "study.json").read_text(encoding="utf-8")
    ).items():
        letter = record["pick"]
        if not re.fullmatch("[a-z0-9-]+", name) or letter not in ("A", "B"):
            raise ValueError("Unexpected demo filename")
        data = (root / f"{name}-{letter.lower()}-proof.png").read_bytes()
        if hashlib.sha256(data).hexdigest() != record["versions"][letter]["proof"]:
            raise ValueError("Check the paired proof for " + name)
        art[name] = base64.b64encode(data).decode("ascii")
    page, count = re.subn(
        r'id="samples">\s*\{\}\s*</script>',
        'id="samples">' + json.dumps(art) + "</script>",
        page,
    )
    if count != 1:
        raise ValueError("Check Quick Pack sample placeholder")
    files = {"Quick Pack.html": page.replace("../examples/", "examples/").encode()}
    for name in ("style.css", "pack.js"):
        files[name] = (quick / name).read_bytes()
    for name in SAMPLE:
        fn = f"examples/{name}.png"
        files[fn] = (ROOT / fn).read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    files["README.txt"] = (
        "Unzip the entire folder, then open Quick Pack.html in a browser. "
        "Keep pack.js, style.css and examples together with the HTML. "
        "Choose your own transparent PNGs or try the included fictional red panda illustrations. "
        "The generated pack includes rendered PNGs and an offline gallery. "
        "Keep the originals separately. No install or account is needed."
    ).encode()
    with ZipFile(output, "x", ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    with ZipFile(output) as archive:
        if sorted(files) != sorted(archive.namelist()) or any(
            data != archive.read(name) for name, data in files.items()
        ):
            raise ValueError("Package verification failed")


if __name__ == "__main__":
    build("Quick-Pack.zip")
