#!/usr/bin/env python3
"""Zeichnet das App-Icon (Balken mit Farbverlauf) und speichert app.ico und icon-64.png."""
import pathlib
from PIL import Image, ImageDraw

here = pathlib.Path(__file__).parent
S = 1024
k = S / 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(img).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(56 * k), fill=(58, 32, 18, 255))

# Farbverlauf von Senfgelb nach Rostrot, nur dort sichtbar, wo die Balken sind
grad = Image.new("RGBA", (S, S))
c1, c2 = (240, 177, 60), (217, 80, 43)
gd = ImageDraw.Draw(grad)
for x in range(S):
    f = min(1, max(0, (x - 40 * k) / (176 * k)))
    gd.line([(x, 0), (x, S)], fill=tuple(round(a + (b - a) * f) for a, b in zip(c1, c2)) + (255,))
mask = Image.new("L", (S, S), 0)
md = ImageDraw.Draw(mask)
for i, v in enumerate([.35, .6, .9, .7, .5, .8, .4]):
    x, h = (44 + i * 25) * k, v * 140 * k
    md.rounded_rectangle([x, 198 * k - h, x + 16 * k, 198 * k], radius=int(8 * k), fill=255)
img.paste(grad, (0, 0), mask)

sizes = [16, 24, 32, 48, 64, 128, 256]
img.resize((256, 256), Image.LANCZOS).save(here / "app.ico", sizes=[(s, s) for s in sizes])
img.resize((64, 64), Image.LANCZOS).save(here / "icon-64.png")
print("app.ico und icon-64.png geschrieben")
