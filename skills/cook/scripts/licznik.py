#!/usr/bin/env python3
"""Twardy limit rund i czasu. Liczy tylko czas pracy w rundach, nie czekanie na użytkownika.

licznik.py start --minuty 60 --rundy 3 | runda | koniec-rundy | stan | dodaj --minuty 30 --rundy 1
Kod wyjścia 2: limit wyczerpany. Kod 1: błędne użycie.
"""
import argparse, json, os, sys, time

MAX_MINUT, MAX_RUND = 180, 8
ap = argparse.ArgumentParser()
ap.add_argument("co", choices=["start", "runda", "koniec-rundy", "stan", "dodaj"])
ap.add_argument("--minuty", type=int); ap.add_argument("--rundy", type=int)
ap.add_argument("--plik", default="cook/stan.json")
a = ap.parse_args()


def blad(t):
    print("BŁĄD:", t); sys.exit(1)


def zapisz(s):
    os.makedirs(os.path.dirname(a.plik) or ".", exist_ok=True)
    with open(a.plik, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=1)


def uzyte(s):
    return s["sekundy"] + (time.time() - s["od"] if s["od"] else 0)


def pokaz(s):
    print(f"Runda {s['runda']} z {s['rundy']}, czas pracy {uzyte(s)/60:.0f} z {s['minuty']} min"
          + (" (runda trwa)" if s["od"] else ""))


if a.co == "start":
    if os.path.exists(a.plik):
        blad(f"{a.plik} już istnieje. Kontynuuj pracę albo wybierz inny folder (--plik).")
    m, r = 60 if a.minuty is None else a.minuty, 3 if a.rundy is None else a.rundy
    if not (1 <= m <= MAX_MINUT and 1 <= r <= MAX_RUND):
        blad(f"zakres: 1-{MAX_MINUT} min i 1-{MAX_RUND} rund")
    s = dict(minuty=m, rundy=r, runda=0, sekundy=0, od=None)
    zapisz(s); pokaz(s); sys.exit()

if not os.path.exists(a.plik):
    blad("brak licznika, najpierw: licznik.py start")
with open(a.plik, encoding="utf-8") as f:
    s = json.load(f)

if a.co == "runda":
    if s["od"]:
        blad("poprzednia runda trwa, zakończ ją: licznik.py koniec-rundy")
    if s["runda"] >= s["rundy"] or uzyte(s) >= s["minuty"] * 60:
        pokaz(s); print("LIMIT WYCZERPANY: nie zaczynaj rundy, zapytaj użytkownika."); sys.exit(2)
    s["runda"] += 1; s["od"] = time.time(); zapisz(s)
elif a.co == "koniec-rundy":
    if not s["od"]:
        blad("żadna runda nie trwa")
    s["sekundy"] = uzyte(s); s["od"] = None; zapisz(s)
elif a.co == "dodaj":
    m, r = a.minuty or 0, a.rundy or 0
    if m < 0 or r < 0 or m + r == 0:
        blad("podaj dodatnie --minuty lub --rundy")
    if s["minuty"] + m > MAX_MINUT or s["rundy"] + r > MAX_RUND:
        blad(f"razem najwyżej {MAX_MINUT} min i {MAX_RUND} rund")
    s["minuty"] += m; s["rundy"] += r; zapisz(s)
pokaz(s)
if uzyte(s) >= s["minuty"] * 60:
    print("LIMIT CZASU WYCZERPANY: dokończ zapis i pokaż wynik."); sys.exit(2)
