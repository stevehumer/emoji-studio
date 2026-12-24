"""Build the two recipient-safe archives from an explicit artwork allowlist."""

import base64
import csv
import html
import io
import zipfile
from pathlib import Path

from PIL import Image

from .review import digest


def build(p, dest, pack, masters, folder):
    count = len(pack)
    prefix = p["name"]
    title = prefix.title()
    files = {}
    manifest = []
    tiles = []
    for fn, lo in pack.items():
        name = fn[:-4]
        n = name[len(prefix) + 1 :]
        key = p["selections"][n]
        ver = p.get("framed", {}).get(key)
        sizes = {"Slack": lo, "Originals": masters[fn]}
        if ver:
            data = (folder / "frames" / (key + ".png")).read_bytes()
            if digest(data) != ver:
                raise ValueError("Framed preview changed for " + n)
            sizes["Approved-512"] = data
        for role, b in sizes.items():
            im = Image.open(io.BytesIO(b))
            if (
                im.format != "PNG"
                or im.mode != "RGBA"
                or im.width != im.height
                or (role == "Approved-512" and im.width != 512)
            ):
                raise ValueError("Invalid PNG for " + name)
            if any(
                x in im.info for x in ("exif", "xmp", "XML:com.adobe.xmp", "comment")
            ):
                raise ValueError("Check embedded metadata before gifting " + name)
            files[role + "/" + fn] = b
            manifest.append([name, role, im.width, len(b), digest(b)])
        label = n.replace("-", " ").title().replace("Aws Bill", "AWS Bill")
        uri = "data:image/png;base64," + base64.b64encode(lo).decode()
        tiles.append(
            f'<article><figure><img alt="{label}" src="{uri}"></figure><h2>{label}</h2><code>:{name}:</code><div class="tools"><button class="copy" aria-label="Copy {label} shortcode">Copy code</button><a download="{fn}" href="{uri}">Save PNG</a></div></article>'
        )
    page = Path(__file__).with_name("gallery.html").read_text()
    page = (
        page.replace("__TITLE__", html.escape(title))
        .replace("__COUNT__", str(count))
        .replace("__GRID__", "\n".join(tiles))
    )
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["name", "folder", "width", "bytes", "sha256"])
    w.writerows(manifest)
    files["Manifest.csv"] = buf.getvalue().encode()
    files["README.txt"] = (
        title
        + " · Open Index.html offline to browse reactions and save PNGs. Use the files in Slack for upload, with the filename stem as the emoji name. Originals holds the original art. Approved-512 holds available framed previews. See Manifest.csv for dimensions and checksums."
    ).encode()
    files["Index.html"] = page.encode()
    out = dest / "Packages"
    out.mkdir()
    (out / "Index.html").write_bytes(files["Index.html"])
    sums = []
    for role, entries in [
        ("Share", dict(pack, **{"Index.html": files["Index.html"]})),
        ("Complete", files),
    ]:
        path = out / f"{title}-{count}-{role}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for f, b in entries.items():
                z.writestr(f, b)
        with zipfile.ZipFile(path) as z:
            if sorted(z.namelist()) != sorted(entries) or any(
                z.read(f) != b for f, b in entries.items()
            ):
                raise ValueError("Archive verification failed")
        sums.append(digest(path.read_bytes()) + "  " + path.name)
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
