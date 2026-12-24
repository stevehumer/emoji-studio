"""Rank first-look similarities for a visual review of selected reactions."""

import csv
import io
import itertools

import numpy as np
from PIL import Image


def closest(blobs):
    names = list(blobs)
    text = io.StringIO()
    w = csv.writer(text)
    w.writerow(["size", "theme", "first", "second", "mean_absolute_rgb_difference"])
    if len(names) < 2:
        return text.getvalue()
    for z in [16, 20, 24, 32]:
        arr = np.stack(
            [
                np.asarray(
                    Image.open(io.BytesIO(b))
                    .convert("RGBA")
                    .resize((z, z), Image.Resampling.LANCZOS),
                    float,
                )
                for b in blobs.values()
            ]
        )
        for theme, bg in [("light", [250, 250, 250]), ("dark", [29, 28, 34])]:
            rgb = np.array(bg) + (arr[:, :, :, :3] - bg) * arr[:, :, :, 3:] / 255
            pairs = sorted(
                (round(float(np.abs(rgb[i] - rgb[j]).mean()), 3), names[i], names[j])
                for i, j in itertools.combinations(range(len(names)), 2)
            )
            for diff, a, b in pairs:
                w.writerow([z, theme, a, b, diff])
    return text.getvalue()
