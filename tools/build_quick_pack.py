"""Build the offline download from an explicit list of public files."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ("happy", "coffee", "laugh", "thanks")


def build(output):
    quick = ROOT / "quick-pack"
    page = (quick / "index.html").read_text(encoding="utf-8")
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
