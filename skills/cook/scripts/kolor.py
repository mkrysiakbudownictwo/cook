#!/usr/bin/env python3
"""Porównuje nasycenie i jasność: kolor.py wzor.png render.png  (Pillow, NumPy)"""
import sys
import numpy as np
from PIL import Image

if len(sys.argv) != 3:
    sys.exit(__doc__)


def pola(p, n=4):
    h = np.asarray(Image.open(p).convert("RGB").resize((240, 160)).convert("HSV")).astype(float) / 255
    return np.array([[k[..., 1].mean(), k[..., 2].mean()]
                     for r in np.split(h, n) for k in np.split(r, n, axis=1)])


d = pola(sys.argv[2]) - pola(sys.argv[1])
for i, (nazwa, mniej, wiecej) in enumerate((("nasycenie", "bardziej szary", "bardziej nasycony"),
                                            ("jasność", "ciemniejszy", "jaśniejszy"))):
    s, naj = d[:, i].mean(), d[np.abs(d[:, i]).argmax(), i]
    opis = "podobnie" if abs(s) < .03 else f"render {mniej if s < 0 else wiecej} niż wzór"
    print(f"{nazwa}: średnio {s:+.3f} ({opis}), największa różnica pola {naj:+.3f}")
