#!/usr/bin/env python3
"""Nakłada poprawki na scenę bazową, pilnuje kamery i wymiarów, renderuje.

render.py baza.blend poprawki.py wynik.png [--szer 900] [--probki 32]
render.py baza.blend --lista
Kod wyjścia 3: poprawki zmieniły kamerę, wymiary lub układ (nic nie zostało wyrenderowane).
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector

TOL = .03  # m
ap = argparse.ArgumentParser()
ap.add_argument("baza"); ap.add_argument("poprawki", nargs="?"); ap.add_argument("wynik", nargs="?")
ap.add_argument("--szer", type=int, default=900); ap.add_argument("--probki", type=int, default=32)
ap.add_argument("--lista", action="store_true")
a = ap.parse_args()
if not a.lista and not (a.poprawki and a.wynik):
    ap.error("podaj poprawki.py i wynik.png albo --lista")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.baza))


def obrys(obiekty):
    dg = bpy.context.evaluated_depsgraph_get(); p = []
    for o in obiekty:
        e = o.evaluated_get(dg); p += [e.matrix_world @ Vector(c) for c in e.bound_box]
    return [f(v[i] for v in p) for f in (min, max) for i in range(3)]


def rozne(x, y):
    return max(abs(i-j) for i, j in zip(x, y)) > TOL


def kamera(s):
    c = s.camera
    return ([v for r in c.matrix_world for v in r] + [c.data.lens, c.data.sensor_width, c.data.shift_x, c.data.shift_y]
            + [s.render.resolution_x/s.render.resolution_y])


scena = bpy.context.scene
siatki = [o for o in scena.objects if o.type == "MESH"]
if a.lista:
    for o in siatki:
        b = obrys([o]); print(f"{o.name}: {(b[3]-b[0])*100:.0f}×{(b[4]-b[1])*100:.0f}×{(b[5]-b[2])*100:.0f} cm, "
                              f"materiał: {', '.join(m.name for m in o.data.materials if m) or '-'}")
    print("światła:", ", ".join(o.name for o in scena.objects if o.type == "LIGHT")); sys.exit()

baza = {o.name: (obrys([o]), o.hide_render) for o in siatki}; kam = kamera(scena)
with open(a.poprawki, encoding="utf-8") as f:
    exec(compile(f.read(), a.poprawki, "exec"), {"bpy": bpy, "math": math, "scena": scena})
bpy.context.view_layer.update()

bledy = []
if any(abs(x-y) > 1e-4 for x, y in zip(kam, kamera(scena))):
    bledy.append("zmieniona kamera lub kadr")
widoczne = {o.name: o for o in scena.objects if o.type in {"MESH", "CURVE", "SURFACE", "META", "FONT"} and not o.hide_render}
grupy, zastapione = {}, set()
for n, o in widoczne.items():
    if n in baza: continue
    if o.get("zamiast"):
        grupy.setdefault(tuple(sorted(x.strip() for x in o["zamiast"].split(","))), []).append(o)
    elif not o.get("dodatek"):
        bledy.append(f"nowy obiekt „{n}” bez pola zamiast lub dodatek")
for nazwy, nowe in grupy.items():
    obce = [n for n in nazwy if n not in baza]
    if obce:
        bledy.append(f"zamiast: nie ma w bazie „{', '.join(obce)}”"); continue
    if zastapione & set(nazwy):
        bledy.append(f"„{', '.join(nazwy)}”: ta sama bryła zastąpiona dwa razy, użyj jednej listy nazw")
    zastapione |= set(nazwy)
    pary = list(zip(*(baza[n][0] for n in nazwy)))
    if rozne([min(p) for p in pary[:3]] + [max(p) for p in pary[3:]], obrys(nowe)):
        bledy.append(f"„{', '.join(nazwy)}”: nowy mebel ma inny obrys niż bryła")
for n, (b, ukryty) in baza.items():
    if n in widoczne:
        if not ukryty and rozne(b, obrys([widoczne[n]])): bledy.append(f"„{n}”: zmienione wymiary lub położenie")
    elif not ukryty and n not in zastapione:
        bledy.append(f"„{n}”: usunięty lub ukryty bez zastąpienia")
if bledy:
    print("ODMOWA, układ musi zostać jak w rzucie:"); print("\n".join(" - "+b for b in bledy)); sys.exit(3)

r = scena.render; prop = r.resolution_y/r.resolution_x
r.resolution_x, r.resolution_y, r.resolution_percentage = a.szer, round(a.szer*prop), 100
scena.cycles.samples = a.probki; r.image_settings.file_format = "PNG"; r.filepath = os.path.abspath(a.wynik)
bpy.ops.render.render(write_still=True)
print("Układ zgodny z rzutem. Zapisano", a.wynik)
