#!/usr/bin/env python3
"""Zapisuje zaakceptowany widok ściany jako scenę Blendera, korzystając ze skryptu skilla rzuty.

scena.py --widoki3d SCIEZKA/widoki3d.py projekt.json --pomieszczenie 2 --sciana N --out cook
Wynik: OUT/baza.blend i OUT/baza.png. Skryptu rzuty nie zmienia; brakujące akceptacje odrzuca on sam.
"""
import argparse, json, os, runpy, shutil, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("projekt"); ap.add_argument("--widoki3d", required=True)
ap.add_argument("--pomieszczenie", required=True); ap.add_argument("--sciana", required=True, choices=list("NESW"))
ap.add_argument("--wariant"); ap.add_argument("--out", default="cook")
ap.add_argument("--szer", type=int, default=900); ap.add_argument("--probki", type=int, default=32)
ap.add_argument("--bez-akceptacji", action="store_true", help="tylko roboczy szkic")
a = ap.parse_args()

if not a.bez_akceptacji:
    with open(a.projekt, encoding="utf-8") as f:
        ok = json.load(f).get("sciany_zaakceptowane", {}).get(a.pomieszczenie, [])
    if a.sciana not in ok:
        sys.exit(f"Ściana {a.sciana} w pomieszczeniu {a.pomieszczenie} nie jest zaakceptowana w etapie 2 (rzuty).")

import bpy
os.makedirs(a.out, exist_ok=True)
blend = os.path.abspath(os.path.join(a.out, "baza.blend"))
if os.path.exists(blend):
    sys.exit(f"{blend} już istnieje. Kontynuuj pracę albo wybierz inny folder (--out).")
oryginal = bpy.ops.render.render


class Render:
    """Po zwykłym renderze zapisuje też całą scenę."""
    def __getattr__(self, n):
        return getattr(oryg_ops, n)

    def render(self, *x, **k):
        w = oryginal(*x, **k)
        bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True)
        return w


oryg_ops = bpy.ops.render
bpy.ops.render = Render()
with tempfile.TemporaryDirectory() as t:
    sys.argv = [a.widoki3d, a.projekt, "--tryb", "kolor", "--pomieszczenie", a.pomieszczenie, "--sciany", a.sciana,
                "--szer", str(a.szer), "--probki", str(a.probki), "--out", t]
    if a.wariant: sys.argv += ["--wariant", a.wariant]
    if a.bez_akceptacji: sys.argv.append("--bez-akceptacji")
    sys.path.insert(0, os.path.dirname(os.path.abspath(a.widoki3d)))
    runpy.run_path(a.widoki3d, run_name="__main__")
    png = os.path.join(t, f"{a.pomieszczenie}_{a.sciana}.png")
    if not (os.path.exists(png) and os.path.exists(blend)):
        sys.exit("Nie powstał widok. Sprawdź numer pomieszczenia i wariant.")
    shutil.copy(png, os.path.join(a.out, "baza.png"))
print("Zapisano", blend, "i baza.png")
